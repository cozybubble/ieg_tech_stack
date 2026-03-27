# Observability Lab

Minimal local lab for metrics, dashboards, traces, and alert rules.

## Stack

- App: FastAPI + Prometheus metrics + OpenTelemetry
- Metrics: Prometheus
- Dashboard: Grafana
- Tracing: OpenTelemetry (app direct export) + Jaeger

## Run

```bash
docker compose up -d --build
```

## URLs

- App: <http://localhost:8000/ok>
- Metrics: <http://localhost:8000/metrics>
- Prometheus: <http://localhost:9090>
- Grafana: <http://localhost:3000> (admin/admin)
- Jaeger: <http://localhost:16686>

## Quick test

Generate traffic from host machine:

```bash
python app/loadtest.py
```

Then check:

- Grafana dashboard `App Overview`
- Jaeger service `todo-api`

## Stop

```bash
docker compose down
```
