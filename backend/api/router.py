from fastapi import APIRouter

from backend.api import agent, incidents, ws

api_router = APIRouter()
api_router.include_router(incidents.router, prefix="/incidents", tags=["incidents"])
api_router.include_router(agent.router, prefix="/incidents", tags=["agent"])
api_router.include_router(ws.router, tags=["websocket"])
