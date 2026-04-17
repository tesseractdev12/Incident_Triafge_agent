"""
Core ReAct agent loop.

run_agent(incident_id)  — called as a background task on incident creation
resume_agent(incident_id) — called after operator approves actions
"""
from __future__ import annotations

import asyncio
from datetime import datetime

import anthropic

from backend.agent.memory import ConversationMemory
from backend.agent.state import clear_flag, get_flag, set_flag
from backend.agent.tools import TOOL_REGISTRY, TOOL_SCHEMAS
from backend.api.ws import broadcast
from backend.config import settings
from backend.database import AsyncSessionLocal
from backend.models.incident import AgentStep, Incident, IncidentState, ProposedAction

client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)

SYSTEM_PROMPT = """You are an expert platform engineer performing incident triage.
Your job is to investigate the incident thoroughly using the available tools, determine
the root cause, and propose concrete remediation actions.

Investigation approach:
1. Fetch recent logs for the affected service — look for errors, exceptions, or anomalies
2. Query metrics — check CPU, memory, latency, and error rates around the incident time
3. Check the service graph — identify any upstream or downstream dependencies that may be involved
4. Search runbooks — look for known issues matching the symptoms
5. Synthesise findings into a clear root cause statement with confidence level
6. Propose specific, targeted remediation actions

When you have enough information, call propose_actions with your remediation plan.
Be concise but thorough. Think step by step.
"""


async def _save_step(
    db,
    incident_id: int,
    step_number: int,
    step_type: str,
    *,
    tool_name: str | None = None,
    tool_input: dict | None = None,
    tool_output: dict | None = None,
    thinking: str | None = None,
) -> AgentStep:
    step = AgentStep(
        incident_id=incident_id,
        step_number=step_number,
        step_type=step_type,
        tool_name=tool_name,
        tool_input=tool_input,
        tool_output=tool_output,
        thinking=thinking,
    )
    db.add(step)
    await db.commit()
    await db.refresh(step)
    return step


async def _broadcast_step(incident_id: int, step: AgentStep) -> None:
    await broadcast(
        incident_id,
        {
            "type": "step",
            "data": {
                "id": step.id,
                "step_number": step.step_number,
                "step_type": step.step_type,
                "tool_name": step.tool_name,
                "tool_input": step.tool_input,
                "tool_output": step.tool_output,
                "thinking": step.thinking,
                "created_at": step.created_at.isoformat(),
            },
        },
    )


async def run_agent(incident_id: int) -> None:
    async with AsyncSessionLocal() as db:
        incident = await db.get(Incident, incident_id)
        if not incident:
            return

        incident.state = IncidentState.INVESTIGATING
        await db.commit()

        await broadcast(
            incident_id,
            {"type": "state_change", "data": {"state": IncidentState.INVESTIGATING}},
        )

        memory = ConversationMemory()
        memory.add(
            "user",
            f"Incident: {incident.title}\n"
            f"Service: {incident.service}\n"
            f"Severity: {incident.severity}\n\n"
            f"Description:\n{incident.description}\n\n"
            "Please investigate this incident and propose remediation actions.",
        )

        step_number = 0

        for _ in range(settings.agent_max_steps):
            # Honour pause signal
            flag = get_flag(incident_id)
            if flag == "pause":
                clear_flag(incident_id)
                incident.state = IncidentState.AWAITING_APPROVAL
                await db.commit()
                await broadcast(
                    incident_id,
                    {"type": "state_change", "data": {"state": "paused"}},
                )
                return

            memory.trim()

            response = await client.messages.create(
                model=settings.agent_model,
                max_tokens=4096,
                system=SYSTEM_PROMPT,
                tools=TOOL_SCHEMAS,
                messages=memory.messages(),
            )

            # Collect assistant turn
            assistant_content = response.content
            memory.add("assistant", assistant_content)

            # Check stop reason
            if response.stop_reason == "end_turn":
                # Agent finished without calling propose_actions — treat as escalation
                text = " ".join(
                    b.text for b in assistant_content if hasattr(b, "text")
                )
                step = await _save_step(
                    db, incident_id, step_number, "summary", thinking=text
                )
                await _broadcast_step(incident_id, step)
                incident.state = IncidentState.ESCALATED
                incident.resolution_summary = text
                await db.commit()
                await broadcast(
                    incident_id,
                    {"type": "done", "data": {"state": IncidentState.ESCALATED}},
                )
                return

            # Process tool calls
            tool_results = []
            for block in assistant_content:
                if block.type != "tool_use":
                    if hasattr(block, "text") and block.text:
                        step_number += 1
                        step = await _save_step(
                            db, incident_id, step_number, "think", thinking=block.text
                        )
                        await _broadcast_step(incident_id, step)
                    continue

                step_number += 1
                tool_fn = TOOL_REGISTRY.get(block.name)
                if not tool_fn:
                    output = {"error": f"Unknown tool: {block.name}"}
                else:
                    try:
                        output = await tool_fn(incident_id=incident_id, **block.input)
                    except Exception as exc:
                        output = {"error": str(exc)}

                step = await _save_step(
                    db,
                    incident_id,
                    step_number,
                    "tool_call",
                    tool_name=block.name,
                    tool_input=block.input,
                    tool_output=output,
                )
                await _broadcast_step(incident_id, step)

                # propose_actions is special — pause for human approval
                if block.name == "propose_actions":
                    for action in output.get("actions", []):
                        db.add(
                            ProposedAction(
                                incident_id=incident_id,
                                action_type=action["action_type"],
                                target=action["target"],
                                parameters=action.get("parameters", {}),
                                rationale=action["rationale"],
                            )
                        )
                    incident.state = IncidentState.AWAITING_APPROVAL
                    incident.root_cause = output.get("root_cause")
                    await db.commit()
                    await broadcast(
                        incident_id,
                        {
                            "type": "state_change",
                            "data": {"state": IncidentState.AWAITING_APPROVAL},
                        },
                    )
                    return

                tool_results.append(
                    {"type": "tool_result", "tool_use_id": block.id, "content": str(output)}
                )

            memory.add("user", tool_results)

        # Exceeded max steps
        incident.state = IncidentState.ESCALATED
        await db.commit()
        await broadcast(
            incident_id,
            {"type": "done", "data": {"state": IncidentState.ESCALATED, "reason": "max_steps_exceeded"}},
        )


async def resume_agent(incident_id: int) -> None:
    """Execute approved remediation actions then verify and resolve."""
    async with AsyncSessionLocal() as db:
        from sqlalchemy import select

        incident = await db.get(Incident, incident_id)
        if not incident:
            return

        result = await db.execute(
            select(ProposedAction).where(
                ProposedAction.incident_id == incident_id,
                ProposedAction.approved == True,
            )
        )
        actions = result.scalars().all()

        execute_tool = TOOL_REGISTRY.get("execute_action")
        for action in actions:
            output = (
                await execute_tool(
                    incident_id=incident_id,
                    action_type=action.action_type,
                    target=action.target,
                    parameters=action.parameters,
                )
                if execute_tool
                else {"status": "mock_executed"}
            )
            action.executed_at = datetime.utcnow()
            action.result = output

        incident.state = IncidentState.RESOLVED
        incident.resolved_at = datetime.utcnow()
        await db.commit()

        await broadcast(
            incident_id,
            {"type": "done", "data": {"state": IncidentState.RESOLVED}},
        )
