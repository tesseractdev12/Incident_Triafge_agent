"""
propose_actions  — called by the agent to surface actions for human approval.
execute_action   — called by resume_agent after operator approval.
Both return JSON-serialisable dicts.
"""
from __future__ import annotations


async def propose_actions(
    root_cause: str,
    confidence: float,
    actions: list[dict],
    **_,
) -> dict:
    """Captures the agent's proposed plan. Actual persistence is in orchestrator.py."""
    return {
        "root_cause": root_cause,
        "confidence": confidence,
        "actions": actions,
        "status": "awaiting_approval",
    }


async def execute_action(
    action_type: str,
    target: str,
    parameters: dict | None = None,
    **_,
) -> dict:
    """
    Execute a remediation action.
    In production this would call Kubernetes API, deploy pipeline, etc.
    Here we simulate success with a short delay.
    """
    import asyncio
    await asyncio.sleep(0.5)  # simulate work

    handlers = {
        "restart": _restart,
        "rollback": _rollback,
        "scale": _scale,
        "config_change": _config_change,
        "manual": _manual,
    }
    handler = handlers.get(action_type, _manual)
    return await handler(target, parameters or {})


async def _restart(target: str, params: dict) -> dict:
    return {"action": "restart", "target": target, "status": "success", "message": f"Service {target} restarted successfully. New pod is healthy."}


async def _rollback(target: str, params: dict) -> dict:
    version = params.get("version", "previous")
    return {"action": "rollback", "target": target, "version": version, "status": "success", "message": f"Rolled back {target} to {version}. Deployment healthy."}


async def _scale(target: str, params: dict) -> dict:
    replicas = params.get("replicas", 3)
    return {"action": "scale", "target": target, "replicas": replicas, "status": "success", "message": f"Scaled {target} to {replicas} replicas."}


async def _config_change(target: str, params: dict) -> dict:
    return {"action": "config_change", "target": target, "params": params, "status": "success", "message": "Config updated and applied."}


async def _manual(target: str, params: dict) -> dict:
    return {"action": "manual", "target": target, "status": "acknowledged", "message": "Manual action logged for operator follow-up."}
