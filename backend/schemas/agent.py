from datetime import datetime

from pydantic import BaseModel


class AgentStepOut(BaseModel):
    id: int
    incident_id: int
    step_number: int
    step_type: str
    tool_name: str | None
    tool_input: dict | None
    tool_output: dict | None
    thinking: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class ProposedActionOut(BaseModel):
    id: int
    incident_id: int
    action_type: str
    target: str
    parameters: dict
    rationale: str
    approved: bool | None
    rejection_reason: str | None
    executed_at: datetime | None
    result: dict | None

    model_config = {"from_attributes": True}


class ApprovalRequest(BaseModel):
    action_ids: list[int]
    approved: bool
    rejection_reason: str | None = None
