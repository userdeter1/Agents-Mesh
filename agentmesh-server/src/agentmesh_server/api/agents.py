from typing import List
from datetime import datetime
import re
from fastapi import APIRouter, Depends, WebSocket, Query
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from agentmesh_server.db.session import get_db
from agentmesh_server.registry.service import AgentRegistry
from agentmesh_server.transports.websocket import WebSocketTransport

router = APIRouter()


class AgentResponse(BaseModel):
    id: str
    name: str
    status: str
    connected_at: datetime
    last_heartbeat_at: datetime
    is_online: bool

    model_config = ConfigDict(from_attributes=True)


@router.get("/agents", response_model=List[AgentResponse])
def list_agents(db: Session = Depends(get_db)):
    """Retourne la liste de tous les agents enregistrés."""
    registry = AgentRegistry(db)
    return registry.list_agents()


@router.websocket("/agents/{agent_id}/connect")
async def websocket_endpoint(
    websocket: WebSocket,
    agent_id: str,
    name: str = Query("Unknown Agent"),
    description: str = Query(""),
    skills: List[str] = Query(default=[]),
    db: Session = Depends(get_db),
):
    """
    Endpoint WebSocket où un agent se connecte.
    """
    # Validation de l'agent_id
    if not agent_id or not re.match(r"^[a-zA-Z0-9_-]+$", agent_id):
        await websocket.close(code=1008, reason="Invalid agent_id format")
        return

    # Validation du nom de l'agent (Bug 4)
    if not name or len(name) > 100:
        name = "Unknown Agent"

    registry = AgentRegistry(db)
    # Enregistrement initial de l'agent
    registry.register(agent_id=agent_id, name=name, description=description, skills=skills)

    # Délégation au transport WebSocket
    transport = WebSocketTransport(registry)
    
    # Mécanisme d'accès partagé (Issue #10)
    # Expose l'instance active pour que api/chat.py puisse appeler send_message
    if not hasattr(websocket.app.state, "transports"):
        websocket.app.state.transports = {}
    websocket.app.state.transports[agent_id] = transport
    
    try:
        await transport.handle_connection(agent_id, websocket)
    finally:
        if agent_id in websocket.app.state.transports:
            del websocket.app.state.transports[agent_id]
