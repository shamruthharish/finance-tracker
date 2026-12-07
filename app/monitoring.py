
import time

from flask import Response, g, request
from prometheus_client import (
    Counter,
    Histogram,
    CONTENT_TYPE_LATEST,
    generate_latest,
)

REQUEST_COUNT = Counter(
    "finance_tracker_http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"],
)

REQUEST_LATENCY = Histogram(
    "finance_tracker_http_request_duration_seconds",
    "HTTP request duration in seconds",
    ["method", "endpoint"],
)


def register_metrics(app):
    @app.before_request
    def start_request_timer():
        g.request_start_time = time.perf_counter()

    @app.after_request
    def record_request_metrics(response):
        # Do not count the metrics endpoint itself.
        if request.endpoint != "metrics":
            endpoint = request.endpoint or "unknown"

            REQUEST_COUNT.labels(
                method=request.method,
                endpoint=endpoint,
                status=str(response.status_code),
            ).inc()

            start_time = getattr(g, "request_start_time", None)

            if start_time is not None:
                duration = time.perf_counter() - start_time

                REQUEST_LATENCY.labels(
                    method=request.method,
                    endpoint=endpoint,
                ).observe(duration)

        return response

    @app.route("/metrics", methods=["GET"])
    def metrics():
        return Response(
            generate_latest(),
            content_type=CONTENT_TYPE_LATEST,
        )
