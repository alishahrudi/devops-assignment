import os
import time
import logging
from flask import Flask, jsonify
import psycopg2
from psycopg2.extras import RealDictCursor
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

# Logging to stdout (picked up by docker and shipped to Logstash via gelf driver)
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Prometheus metrics
REQUEST_COUNT = Counter('app_http_requests_total', 'Total HTTP requests', ['endpoint', 'method', 'status'])
DB_QUERY_TIME = Histogram('app_db_query_seconds', 'Time spent on DB query')

DB_HOST = os.getenv('POSTGRES_HOST', 'postgres')
DB_PORT = int(os.getenv('POSTGRES_PORT', '5432'))
DB_NAME = os.getenv('POSTGRES_DB', 'appdb')
DB_USER = os.getenv('POSTGRES_USER', 'appuser')
DB_PASSWORD = os.getenv('POSTGRES_PASSWORD', 'apppassword')


def get_conn():
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
    )


@app.route('/health')
def health():
    start = time.time()
    status = 200
    try:
        with get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute('SELECT 1;')
    except Exception as e:
        logger.exception("Health check DB error: %s", e)
        status = 500
    finally:
        REQUEST_COUNT.labels(endpoint='/health', method='GET', status=str(status)).inc()
    return jsonify({'status': 'ok' if status == 200 else 'error'}), status


@app.route('/data')
def data():
    status = 200
    rows = []
    try:
        with get_conn() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute('''
                    CREATE TABLE IF NOT EXISTS items (
                        id SERIAL PRIMARY KEY,
                        name TEXT NOT NULL,
                        created_at TIMESTAMP DEFAULT NOW()
                    );
                ''')
                with DB_QUERY_TIME.time():
                    cur.execute("INSERT INTO items(name) VALUES(%s) RETURNING id, name, created_at;", ("item",))
                    inserted = cur.fetchone()
                cur.execute('SELECT * FROM items ORDER BY id DESC LIMIT 10;')
                rows = cur.fetchall()
        logger.info("Inserted item: %s", inserted)
    except Exception as e:
        logger.exception("/data error: %s", e)
        status = 500
    finally:
        REQUEST_COUNT.labels(endpoint='/data', method='GET', status=str(status)).inc()
    return jsonify({'items': rows}), status


@app.route('/metrics')
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000)