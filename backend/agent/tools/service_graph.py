from backend.services.mock_cmdb import MockCMDB

_cmdb = MockCMDB()


async def check_service_graph(service: str, **_) -> dict:
    graph = _cmdb.get_service_graph(service)
    return {
        "service": service,
        "upstreams": graph["upstreams"],
        "downstreams": graph["downstreams"],
        "health_status": graph["health_status"],
        "recent_deployments": graph["recent_deployments"],
    }
