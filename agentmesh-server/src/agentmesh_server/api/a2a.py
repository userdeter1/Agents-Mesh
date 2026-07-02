from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from agentmesh_server.db.session import get_db
from agentmesh_server.registry.service import AgentRegistry

router = APIRouter()

@router.get("/agents/{agent_id}/card")
def get_agent_card(agent_id: str, db: Session = Depends(get_db)):
    registry = AgentRegistry(db)
    agent = registry.get_agent(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    if not agent.is_online:
        raise HTTPException(status_code=404, detail="Agent disconnected")

    skills_list = [s.strip() for s in agent.skills.split(",")] if agent.skills else []

    return {
        "id": agent.id,
        "name": agent.name,
        "description": agent.description,
        "skills": skills_list,
        "url": f"/agents/{agent.id}"
    }
