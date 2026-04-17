"""
Fake time-series metrics generator.
Returns plausible-looking anomaly data so the agent can find something worth acting on.
"""
import math
import random
from datetime import datetime, timedelta

from backend.config import settings

_rng = random.Random(settings.mock_seed)

_METRIC_META = {
    "cpu":          {"unit": "%",   "normal": (20, 40),  "spike": (85, 98)},
    "memory":       {"unit": "%",   "normal": (40, 60),  "spike": (78, 95)},
    "latency_p99":  {"unit": "ms",  "normal": (80, 200), "spike": (800, 3000)},
    "error_rate":   {"unit": "%",   "normal": (0.1, 0.5),"spike": (10, 40)},
    "request_rate": {"unit": "rps", "normal": (100, 500),"spike": (800, 2000)},
}


def _generate_series(metric: str, minutes: int, anomaly: bool = True) -> list[dict]:
    meta = _METRIC_META.get(metric, _METRIC_META["cpu"])
    lo, hi = meta["normal"]
    s_lo, s_hi = meta["spike"]
    now = datetime.utcnow()
    points = []
    spike_start = int(minutes * 0.7)  # anomaly begins 70% into the window
    for i in range(minutes):
        ts = now - timedelta(minutes=minutes - i)
        if anomaly and i >= spike_start:
            val = round(_rng.uniform(s_lo, s_hi), 2)
        else:
            val = round(_rng.uniform(lo, hi) + math.sin(i * 0.3) * 5, 2)
        points.append({"timestamp": ts.isoformat(), "value": val})
    return points


class MockMonitoringService:
    def get_metric(self, service: str, metric: str, minutes: int = 30) -> dict:
        meta = _METRIC_META.get(metric, _METRIC_META["cpu"])
        series = _generate_series(metric, minutes, anomaly=True)
        values = [p["value"] for p in series]
        return {
            "unit": meta["unit"],
            "current": values[-1],
            "average": round(sum(values) / len(values), 2),
            "peak": max(values),
            "datapoints": series,
            "anomaly_detected": values[-1] > meta["spike"][0],
        }
