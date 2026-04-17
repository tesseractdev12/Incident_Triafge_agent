import pytest

from backend.agent.tools.log_fetcher import fetch_logs
from backend.agent.tools.metrics_query import query_metrics
from backend.agent.tools.runbook_search import search_runbooks
from backend.agent.tools.service_graph import check_service_graph


@pytest.mark.asyncio
async def test_fetch_logs_returns_logs():
    result = await fetch_logs(service="payment-service", minutes=10, level="error")
    assert result["service"] == "payment-service"
    assert isinstance(result["logs"], list)
    assert len(result["logs"]) > 0


@pytest.mark.asyncio
async def test_query_metrics_returns_series():
    result = await query_metrics(service="order-service", metric="cpu", minutes=15)
    assert result["metric"] == "cpu"
    assert "current" in result
    assert isinstance(result["datapoints"], list)


@pytest.mark.asyncio
async def test_check_service_graph():
    result = await check_service_graph(service="payment-service")
    assert "upstreams" in result
    assert "downstreams" in result
    assert isinstance(result["recent_deployments"], list)


@pytest.mark.asyncio
async def test_runbook_search_finds_match():
    result = await search_runbooks(query="database connection pool")
    assert result["matches"]
    assert any("db" in m["id"] or "connection" in m["title"].lower() for m in result["matches"])


@pytest.mark.asyncio
async def test_runbook_search_no_match():
    result = await search_runbooks(query="xyzzy_nonexistent_symptom_12345")
    assert result["matches"] == []
