"""
Agent control endpoints.

POST /api/incidents/{id}/approve  → approve or reject proposed actions
POST /api/incidents/{id}/pause    → pause a running agent
POST /api/incidents/{id}/resume   → resume a paused agent
GET  /api/incidents/{id}/steps    → list all agent steps
GET  /api/incidents/{id}/actions  → list proposed actions
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database import get_db
from backend.models.incident import AgentStep, Incident, IncidentState, ProposedAction
from backend.schemas.agent import AgentStepOut, ApprovalRequest, ProposedActionOut

router = APIRouter()


@router.get("/{incident_id}/steps", response_model=list[AgentStepOut])
async def get_steps(incident_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(AgentStep)
        .where(AgentStep.incident_id == incident_id)
        .order_by(AgentStep.step_number)
    )
    return result.scalars().all()


@router.get("/{incident_id}/actions", response_model=list[ProposedActionOut])
async def get_actions(incident_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(ProposedAction).where(ProposedAction.incident_id == incident_id)
    )
    return result.scalars().all()


@router.post("/{incident_id}/approve", response_model=list[ProposedActionOut])
async def approve_actions(
    incident_id: int, body: ApprovalRequest, db: AsyncSession = Depends(get_db)
):
    incident = await db.get(Incident, incident_id)
    if not incident:
        raise HTTPException(404, "Incident not found")
    if incident.state != IncidentState.AWAITING_APPROVAL:
        raise HTTPException(400, f"Incident is not awaiting approval (state={incident.state})")

    result = await db.execute(
        select(ProposedAction).where(
            ProposedAction.incident_id == incident_id,
            ProposedAction.id.in_(body.action_ids),
        )
    )
    actions = result.scalars().all()

    for action in actions:
        action.approved = body.approved
        action.rejection_reason = body.rejection_reason

    if body.approved:
        incident.state = IncidentState.EXECUTING
        from backend.agent.orchestrator import resume_agent  # avoid circular
        import asyncio
        asyncio.create_task(resume_agent(incident_id))
    else:
        incident.state = IncidentState.ESCALATED

    await db.commit()
    return actions


@router.post("/{incident_id}/pause")
async def pause_agent(incident_id: int, db: AsyncSession = Depends(get_db)):
    incident = await db.get(Incident, incident_id)
    if not incident:
        raise HTTPException(404, "Incident not found")
    if incident.state != IncidentState.INVESTIGATING:
        raise HTTPException(400, "Agent is not currently investigating")
    # Signal via a shared flag — orchestrator checks this between steps
    from backend.agent.state import agent_flags
    agent_flags[incident_id] = "pause"
    return {"status": "pause signal sent"}


@router.post("/{incident_id}/resume")
async def resume_incident(incident_id: int, db: AsyncSession = Depends(get_db)):
    incident = await db.get(Incident, incident_id)
    if not incident:
        raise HTTPException(404, "Incident not found")
    from backend.agent.orchestrator import resume_agent
    import asyncio
    asyncio.create_task(resume_agent(incident_id))
    return {"status": "resumed"}
