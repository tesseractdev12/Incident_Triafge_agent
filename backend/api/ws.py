"""
WebSocket endpoint — streams agent steps to connected clients in real time.

Each message is a JSON object:
  { "type": "step", "data": <AgentStepOut> }
  { "type": "state_change", "data": { "state": "awaiting_approval" } }
  { "type": "done", "data": { "state": "resolved" } }
"""
import json
from collections import defaultdict

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

router = APIRouter()

# incident_id → list of active WebSocket connections
_connections: dict[int, list[WebSocket]] = defaultdict(list)


@router.websocket("/ws/incidents/{incident_id}")
async def incident_ws(incident_id: int, websocket: WebSocket):
    await websocket.accept()
    _connections[incident_id].append(websocket)
    try:
        while True:
            # Keep connection alive; client can send pings
            await websocket.receive_text()
    except WebSocketDisconnect:
        _connections[incident_id].remove(websocket)


async def broadcast(incident_id: int, event: dict) -> None:
    dead = []
    for ws in _connections[incident_id]:
        try:
            await ws.send_text(json.dumps(event))
        except Exception:
            dead.append(ws)
    for ws in dead:
        _connections[incident_id].remove(ws)
