"""
Incident CRUD + agent trigger.

POST /api/incidents          → create incident, immediately starts agent in background
GET  /api/incidents          → list all incidents (newest first)
GET  /api/incidents/{id}     → full incident with steps and proposed actions
"""
import asyncio

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from backend.database import get_db
from backend.models.incident import Incident
from backend.schemas.incident import IncidentCreate, IncidentDetail, IncidentSummary

router = APIRouter()


@router.get("", response_model=list[IncidentSummary])
async def list_incidents(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Incident).order_by(Incident.created_at.desc())
    )
    return result.scalars().all()


@router.post("", response_model=IncidentDetail, status_code=201)
async def create_incident(
    body: IncidentCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    incident = Incident(**body.model_dump())
    db.add(incident)
    await db.commit()
    await db.refresh(incident)

    # Kick off the agent asynchronously so the HTTP response returns immediately
    from backend.agent.orchestrator import run_agent  # avoid circular import
    background_tasks.add_task(run_agent, incident.id)

    return incident


@router.get("/{incident_id}", response_model=IncidentDetail)
async def get_incident(incident_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Incident)
        .where(Incident.id == incident_id)
        .options(
            selectinload(Incident.steps),
            selectinload(Incident.proposed_actions),
        )
    )
    incident = result.scalar_one_or_none()
    if not incident:
        raise HTTPException(404, "Incident not found")
    return incident
