import math
import random
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Response
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, Histogram, generate_latest


REQUESTS_TOTAL = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "path", "status"],
)
REQUEST_DURATION = Histogram(
    "http_request_duration_seconds",
    "HTTP request duration in seconds",
    ["method", "path", "status"],
    buckets=(0.05, 0.1, 0.25, 0.5, 0.8, 1.0, 2.0, 5.0),
)
REQUESTS_IN_FLIGHT = Gauge(
    "http_requests_in_flight",
    "In-flight HTTP requests",
)


def setup_tracing() -> None:
    resource = Resource.create({"service.name": "todo-api"})
    provider = TracerProvider(resource=resource)
    exporter = OTLPSpanExporter()
    provider.add_span_processor(BatchSpanProcessor(exporter))
    trace.set_tracer_provider(provider)


@asynccontextmanager
async def lifespan(_: FastAPI):
    setup_tracing()
    yield


app = FastAPI(title="Observability Lab App", lifespan=lifespan)
FastAPIInstrumentor.instrument_app(app)


def observe(path: str, status: str, started_at: float) -> None:
    REQUESTS_TOTAL.labels(method="GET", path=path, status=status).inc()
    REQUEST_DURATION.labels(method="GET", path=path, status=status).observe(
        time.perf_counter() - started_at
    )


@app.get("/ok")
def ok():
    started_at = time.perf_counter()
    REQUESTS_IN_FLIGHT.inc()
    try:
        observe("/ok", "200", started_at)
        return {"message": "ok"}
    finally:
        REQUESTS_IN_FLIGHT.dec()


@app.get("/slow")
def slow():
    started_at = time.perf_counter()
    REQUESTS_IN_FLIGHT.inc()
    try:
        time.sleep(random.uniform(1.0, 2.0))
        observe("/slow", "200", started_at)
        return {"message": "slow response"}
    finally:
        REQUESTS_IN_FLIGHT.dec()


@app.get("/error")
def error():
    started_at = time.perf_counter()
    REQUESTS_IN_FLIGHT.inc()
    try:
        observe("/error", "500", started_at)
        return Response(
            content='{"message":"error"}',
            media_type="application/json",
            status_code=500,
        )
    finally:
        REQUESTS_IN_FLIGHT.dec()


@app.get("/work")
def work(size: int = 50000):
    started_at = time.perf_counter()
    REQUESTS_IN_FLIGHT.inc()
    try:
        result = 0.0
        for i in range(1, size):
            result += math.sqrt(i) * math.sin(i / 100.0)
        observe("/work", "200", started_at)
        return {"result": round(result, 2), "size": size}
    finally:
        REQUESTS_IN_FLIGHT.dec()


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
