"""
Deterministic fake log generator.
Produces realistic-looking log lines for any service name.
"""
import random
from datetime import datetime, timedelta

from backend.config import settings

_rng = random.Random(settings.mock_seed)

_ERROR_TEMPLATES = [
    "ERROR [db-pool] Failed to acquire connection after 30s: pool exhausted (size=10)",
    "ERROR [http] Upstream {upstream} returned 503 after 3 retries",
    "ERROR [handler] Unhandled exception in request handler: NullPointerException at line 247",
    "ERROR [cache] Redis connection refused: connect ECONNREFUSED 127.0.0.1:6379",
    "FATAL [health] Liveness probe failed 3 consecutive times — container will be restarted",
    "ERROR [auth] JWT validation failed: token expired",
    "ERROR [queue] Message processing backlog exceeded threshold: 12,400 messages pending",
]

_WARN_TEMPLATES = [
    "WARN  [db-pool] Connection pool at 85% capacity (17/20 connections in use)",
    "WARN  [memory] Heap usage at 78% of limit — consider increasing pod memory",
    "WARN  [latency] P99 latency spiked to 2,340ms (threshold: 500ms)",
    "WARN  [retry] Retrying request to {upstream} (attempt 2/3)",
    "WARN  [rate-limit] Downstream {downstream} is rate-limiting requests: 429 received",
]

_INFO_TEMPLATES = [
    "INFO  [deploy] Deployment {service}:v{version} started",
    "INFO  [health] Health check passed",
    "INFO  [startup] Service initialised in 1.2s",
    "INFO  [request] POST /api/orders 200 45ms",
]

_SERVICES = ["payment-service", "order-service", "user-service", "inventory-service", "notification-service"]


def _make_log(template: str, service: str, ts: datetime) -> dict:
    upstream = _rng.choice([s for s in _SERVICES if s != service])
    downstream = _rng.choice([s for s in _SERVICES if s != service])
    version = f"{_rng.randint(1,3)}.{_rng.randint(0,9)}.{_rng.randint(0,20)}"
    message = template.format(service=service, upstream=upstream, downstream=downstream, version=version)
    level = message.split()[0].strip()
    return {"timestamp": ts.isoformat(), "level": level, "service": service, "message": message}


class MockLoggingService:
    def get_logs(self, service: str, minutes: int = 30, level: str = "error") -> list[dict]:
        now = datetime.utcnow()
        logs: list[dict] = []

        templates = []
        if level in ("error", "all"):
            templates.extend(_ERROR_TEMPLATES)
        if level in ("warn", "all"):
            templates.extend(_WARN_TEMPLATES)
        if level == "all":
            templates.extend(_INFO_TEMPLATES)

        # More errors towards the end of the window (simulates escalating incident)
        for i in range(30):
            offset = timedelta(minutes=_rng.uniform(0, minutes))
            ts = now - offset
            template = _rng.choice(templates)
            logs.append(_make_log(template, service, ts))

        return sorted(logs, key=lambda x: x["timestamp"], reverse=True)
