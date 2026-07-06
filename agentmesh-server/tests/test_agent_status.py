import pytest
import asyncio
from datetime import datetime, timezone, timedelta
from agentmesh_server.db.models import Base
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from agentmesh_server.registry.service import AgentRegistry
from agentmesh_server.registry.heartbeat import heartbeat_checker_task
from unittest.mock import patch

@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()

@pytest.mark.asyncio
async def test_heartbeat_checker_task_sleeps_inactive_agent(db_session):
    registry = AgentRegistry(db_session)
    agent = registry.register("agent-1", "Test Agent")
    assert agent.status == "private"
    assert agent.is_online

    # Simuler une inactivité de plus de 60 secondes en reculant la date de dernière activité
    past_time = datetime.now(timezone.utc) - timedelta(seconds=65)
    agent.last_activity_at = past_time
    agent.last_heartbeat_at = datetime.now(timezone.utc)
    db_session.commit()

    # Mocker db_session.SessionLocal pour qu'il retourne notre session in-memory
    class MockSessionLocal:
        def __enter__(self):
            return db_session
        def __exit__(self, exc_type, exc_val, exc_tb):
            pass

    with patch("agentmesh_server.registry.heartbeat.db_session.SessionLocal", return_value=MockSessionLocal()):
        task = asyncio.create_task(heartbeat_checker_task())
        await asyncio.sleep(10.1) # Attend un peu plus que le sleep(10) initial
        task.cancel()

    db_session.refresh(agent)
    assert agent.status == "sleep"
