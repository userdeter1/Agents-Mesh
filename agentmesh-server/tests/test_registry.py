import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from agentmesh_server.db.models import Base
from agentmesh_server.registry.service import AgentRegistry

@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()

def test_register_new_agent(db_session):
    registry = AgentRegistry(db_session)
    agent = registry.register("agent-1", "Test Agent")
    
    assert agent.id == "agent-1"
    assert agent.name == "Test Agent"
    assert agent.status == "private"
    assert agent.is_online is True

def test_heartbeat_updates_last_heartbeat(db_session):
    registry = AgentRegistry(db_session)
    agent = registry.register("agent-1", "Test Agent")
    initial_heartbeat = agent.last_heartbeat_at
    
    registry.heartbeat("agent-1")
    
    db_session.refresh(agent)
    assert agent.last_heartbeat_at > initial_heartbeat

def test_heartbeat_unknown_agent_raises_error(db_session):
    registry = AgentRegistry(db_session)
    with pytest.raises(ValueError):
        registry.heartbeat("unknown-agent")

def test_list_agents(db_session):
    registry = AgentRegistry(db_session)
    registry.register("agent-1", "Test Agent 1")
    registry.register("agent-2", "Test Agent 2")
    
    agents = registry.list_agents()
    assert len(agents) == 2
    assert {a.id for a in agents} == {"agent-1", "agent-2"}
