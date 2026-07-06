from typing import List, Optional, Literal
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from agentmesh_server.db.models import Agent


class AgentRegistry:
    def __init__(self, db: Session):
        self.db = db

    def register(self, agent_id: str, name: str, description: str = "", skills: Optional[List[str]] = None, status: Literal["private", "shared", "sleep"] = "private") -> Agent:
        agent = self.db.query(Agent).filter(Agent.id == agent_id).first()
        now = datetime.now(timezone.utc)
        skills_str = ",".join(skills) if skills else ""
        if agent:
            agent.name = name
            agent.description = description
            agent.skills = skills_str
            agent.status = status
            agent.last_heartbeat_at = now
            agent.last_activity_at = now
        else:
            agent = Agent(
                id=agent_id, name=name, description=description, skills=skills_str, status=status, connected_at=now, last_heartbeat_at=now, last_activity_at=now
            )
            self.db.add(agent)

        self.db.commit()
        self.db.refresh(agent)
        return agent

    def heartbeat(self, agent_id: str) -> None:
        agent = self.db.query(Agent).filter(Agent.id == agent_id).first()
        if not agent:
            raise ValueError(
                f"Agent with id {agent_id} not found. Must register first."
            )

        agent.last_heartbeat_at = datetime.now(timezone.utc)
        self.db.commit()

    def list_agents(self) -> List[Agent]:
        return self.db.query(Agent).all()

    def get_agent(self, agent_id: str) -> Optional[Agent]:
        return self.db.query(Agent).filter(Agent.id == agent_id).first()

    def update_status(self, agent_id: str, status: Literal["private", "shared", "sleep"]) -> Optional[Agent]:
        agent = self.get_agent(agent_id)
        if agent:
            agent.status = status
            self.db.commit()
            self.db.refresh(agent)
        return agent

    def record_activity(self, agent_id: str) -> None:
        agent = self.get_agent(agent_id)
        if agent:
            agent.last_activity_at = datetime.now(timezone.utc)
            # Si l'agent était en sleep, on le réveille (on repasse en private)
            if agent.status == "sleep":
                agent.status = "private"
            self.db.commit()
