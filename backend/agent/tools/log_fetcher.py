from backend.services.mock_logging import MockLoggingService

_svc = MockLoggingService()


async def fetch_logs(
    service: str,
    minutes: int = 30,
    level: str = "error",
    **_,
) -> dict:
    logs = _svc.get_logs(service=service, minutes=minutes, level=level)
    return {
        "service": service,
        "minutes": minutes,
        "level": level,
        "total_lines": len(logs),
        "logs": logs[:50],  # cap to avoid blowing context
    }
