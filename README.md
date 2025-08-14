# My DevOps Project

## Overview

This project is a production-like DevOps pipeline integrating:

* **Flask** REST API (Python)
* **PostgreSQL** database
* **Docker** and **Docker Compose** for container orchestration
* **Prometheus** and **Grafana** for monitoring
* **ELK Stack** (Elasticsearch, Logstash, Kibana) for centralized logging
* **CI/CD pipeline** using GitLab CI

## Architecture

The stack includes:

* **app**: Flask application exposing `/health`, `/data`, `/metrics`
* **postgres**: PostgreSQL database for persistent storage
* **postgres-exporter**: Prometheus exporter for Postgres metrics
* **prometheus**: Metrics scraping and storage
* **grafana**: Visual dashboards
* **elasticsearch**: Search and log storage
* **logstash**: Log processing and forwarding
* **kibana**: Log visualization UI

## Prerequisites

* Docker 24+
* Docker Compose v2+
* (Optional) GitLab Runner for CI/CD

## Quick Start

1. Clone the repository:

```bash
git clone https://github.com/alishahrudi/devops-assignment.git my-devops-project
cd my-devops-project
```

2. Create environment file:

```bash
cp .env.example .env
# Edit .env to set IMAGE_NAME, passwords, and ports
```

3. Build and run:

```bash
docker compose --env-file ./.env up -d --build
```

## Accessing Services

| Service     | URL                                                                            |
| ----------- | ------------------------------------------------------------------------------ |
| Flask App   | [http://localhost:\${APP\_PORT}/health](http://localhost:${APP_PORT}/health)   |
| App Metrics | [http://localhost:\${APP\_PORT}/metrics](http://localhost:${APP_PORT}/metrics) |
| Prometheus  | [http://localhost:\${PROMETHEUS\_PORT}](http://localhost:${PROMETHEUS_PORT})   |
| Grafana     | [http://localhost:\${GRAFANA\_PORT}](http://localhost:${GRAFANA_PORT})         |
| Kibana      | [http://localhost:\${KIBANA\_PORT}](http://localhost:${KIBANA_PORT})           |

## Monitoring

* Prometheus scrapes app and DB exporter metrics every 15s.
* Grafana autoprovisions Prometheus datasource and dashboards.

## Logging

* App logs shipped via Docker’s GELF driver to Logstash.
* Logstash indexes logs into Elasticsearch.
* Kibana used to query and visualize logs.

## CI/CD Workflow

* **test**: Run unit tests with Pytest
* **build**: Build Docker image
* **push**: Push image to Docker Hub
* **deploy**: SSH into server and deploy using Docker Compose

Set CI variables:

* `DOCKERHUB_USERNAME`
* `DOCKERHUB_PASSWORD`
* `DEPLOY_SSH_USER`
* `DEPLOY_SSH_HOST`
* `DEPLOY_SSH_KEY`

## Troubleshooting

* **GELF connection error**: Start ELK services before the app, or point `gelf-address` to `udp://127.0.0.1:12201`.
* **Postgres exporter config warning**: Harmless, defaults will work.

## Security Practices

* No secrets in repository; `.env` and CI variables are used.
* Minimal base images with multi-stage builds.

## Screenshots

*(Add Grafana and Kibana screenshots here)*

## License

MIT License
