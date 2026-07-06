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
    if agent.status == "private":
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
async def create_task(agent_id: str, req: TaskCreateRequest, request: Request, db: Session = Depends(get_db), store: TaskStore = Depends(get_task_store)):
    registry = AgentRegistry(db)
    agent = registry.get_agent(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    if agent.status == "private":
        raise HTTPException(status_code=404, detail="Agent not found")
        
    transports = getattr(request.app.state, "transports", {})
    ws_transport = transports.get(agent_id)
    
    if not agent.is_online or not ws_transport:
        raise HTTPException(status_code=404, detail="Agent disconnected")
        
    task = store.create(from_agent_id=req.fromAgentId, to_agent_id=agent_id, input=req.input)
    
    msg = {"type": "task", "taskId": task.id, "input": req.input}
    await ws_transport.send_raw_message(agent_id, msg)
    
    # Pour ce MVP, si l'agent cible ne répond jamais (ni task_result, ni task_error), 
    # la Task restera dans le statut 'working' indéfiniment. 
    # L'implémentation d'un timeout n'est pas incluse pour limiter la complexité.
    store.update_status(task.id, status="working")
    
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
