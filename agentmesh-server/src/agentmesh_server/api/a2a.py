from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy.orm import Session
from agentmesh_server.db.session import get_db
from agentmesh_server.registry.service import AgentRegistry
from agentmesh_server.a2a.task_store import TaskStore

router = APIRouter()

class TaskCreateRequest(BaseModel):
    fromAgentId: str
    input: str

def get_task_store(request: Request) -> TaskStore:
    if not hasattr(request.app.state, "task_store"):
        request.app.state.task_store = TaskStore()
    return request.app.state.task_store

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

@router.post("/agents/{agent_id}/tasks")
def create_task(agent_id: str, req: TaskCreateRequest, db: Session = Depends(get_db), store: TaskStore = Depends(get_task_store)):
    registry = AgentRegistry(db)
    agent = registry.get_agent(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    if not agent.is_online:
        raise HTTPException(status_code=404, detail="Agent disconnected")
        
    task = store.create(from_agent_id=req.fromAgentId, to_agent_id=agent_id, input=req.input)
    return {"taskId": task.id, "status": task.status}

@router.get("/agents/{agent_id}/tasks/{task_id}")
def get_task(agent_id: str, task_id: str, store: TaskStore = Depends(get_task_store)):
    task = store.get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return {
        "taskId": task.id,
        "status": task.status,
        "output": task.output,
        "error": task.error
    }
