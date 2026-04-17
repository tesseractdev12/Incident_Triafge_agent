"""
Fake Configuration Management Database.
Returns service dependency graphs and recent deployment history.
"""
import random
from datetime import datetime, timedelta

from backend.config import settings

_rng = random.Random(settings.mock_seed)

_GRAPH = {
    "payment-service": {
        "upstreams": ["api-gateway", "checkout-service"],
        "downstreams": ["postgres-payments", "stripe-adapter", "notification-service"],
    },
    "order-service": {
        "upstreams": ["api-gateway", "checkout-service"],
        "downstreams": ["postgres-orders", "inventory-service", "payment-service"],
    },
    "user-service": {
        "upstreams": ["api-gateway"],
        "downstreams": ["postgres-users", "redis-sessions"],
    },
    "inventory-service": {
        "upstreams": ["order-service"],
        "downstreams": ["postgres-inventory", "warehouse-api"],
    },
    "notification-service": {
        "upstreams": ["payment-service", "order-service"],
        "downstreams": ["sendgrid-adapter", "twilio-adapter"],
    },
}

_DEFAULT_GRAPH = {
    "upstreams": ["api-gateway"],
    "downstreams": ["postgres-default"],
}


class MockCMDB:
    def get_service_graph(self, service: str) -> dict:
        graph = _GRAPH.get(service, _DEFAULT_GRAPH)
        health = {dep: _rng.choice(["healthy", "healthy", "healthy", "degraded"]) for dep in graph["downstreams"]}
        now = datetime.utcnow()
        deployments = [
            {
                "version": f"v{_rng.randint(1,3)}.{_rng.randint(0,9)}.{_rng.randint(0,20)}",
                "deployed_at": (now - timedelta(hours=_rng.randint(1, 72))).isoformat(),
                "deployed_by": _rng.choice(["ci-bot", "alice", "bob", "carlos"]),
                "status": _rng.choice(["succeeded", "succeeded", "succeeded", "failed"]),
            }
            for _ in range(3)
        ]
        return {
            "upstreams": graph["upstreams"],
            "downstreams": graph["downstreams"],
            "health_status": health,
            "recent_deployments": sorted(deployments, key=lambda d: d["deployed_at"], reverse=True),
        }
