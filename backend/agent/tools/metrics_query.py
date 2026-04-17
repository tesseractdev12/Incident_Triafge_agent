from backend.services.mock_monitoring import MockMonitoringService

_svc = MockMonitoringService()


async def query_metrics(
    service: str,
    metric: str,
    minutes: int = 30,
    **_,
) -> dict:
    series = _svc.get_metric(service=service, metric=metric, minutes=minutes)
    return {
        "service": service,
        "metric": metric,
        "minutes": minutes,
        "unit": series["unit"],
        "current": series["current"],
        "average": series["average"],
        "peak": series["peak"],
        "datapoints": series["datapoints"][-20:],  # last 20 points
        "anomaly_detected": series.get("anomaly_detected", False),
    }
