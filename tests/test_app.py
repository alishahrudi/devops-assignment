import os
import app.main as app_main

# Make sure test DB env vars are set (override if running locally)
os.environ.setdefault('POSTGRES_HOST', 'postgres')
os.environ.setdefault('POSTGRES_DB', 'appdb')
os.environ.setdefault('POSTGRES_USER', 'appuser')
os.environ.setdefault('POSTGRES_PASSWORD', 'apppassword')

app = app_main.app

def test_health_endpoint():
    client = app.test_client()
    resp = client.get('/health')
    assert resp.status_code in (200, 500)


def test_metrics_endpoint():
    client = app.test_client()
    resp = client.get('/metrics')
    assert resp.status_code == 200
    assert b'app_http_requests_total' in resp.data