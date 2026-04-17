import pytest
from unittest.mock import patch


@pytest.mark.asyncio
async def test_create_incident(client):
    with patch("backend.agent.orchestrator.run_agent"):  # don't start real agent
        r = await client.post("/api/incidents", json={
            "title": "payment-service 500s",
            "service": "payment-service",
            "severity": "p1",
            "description": "Error rate spiked to 40% at 14:32 UTC",
        })
    assert r.status_code == 201
    data = r.json()
    assert data["title"] == "payment-service 500s"
    assert data["state"] == "pending"


@pytest.mark.asyncio
async def test_list_incidents(client):
    with patch("backend.agent.orchestrator.run_agent"):
        await client.post("/api/incidents", json={
            "title": "Test incident",
            "service": "order-service",
            "severity": "p2",
            "description": "Test",
        })
    r = await client.get("/api/incidents")
    assert r.status_code == 200
    assert len(r.json()) == 1


@pytest.mark.asyncio
async def test_get_incident_not_found(client):
    r = await client.get("/api/incidents/9999")
    assert r.status_code == 404
