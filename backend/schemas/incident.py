from datetime import datetime

from pydantic import BaseModel

from backend.models.incident import IncidentState, Severity


class IncidentCreate(BaseModel):
    title: str
    description: str
    service: str
    severity: Severity = Severity.P2


class IncidentSummary(BaseModel):
    id: int
    title: str
    service: str
    severity: Severity
    state: IncidentState
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class IncidentDetail(IncidentSummary):
    description: str
    root_cause: str | None
    resolution_summary: str | None
    resolved_at: datetime | None
