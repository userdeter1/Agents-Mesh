from fastapi.testclient import TestClient
from agentmesh_server.main import app

client = TestClient(app)

def test_get_agent_card_success(monkeypatch):
    class MockAgent:
        id = "agent-researcher-1"
        name = "Agent Chercheur"
        description = "Répond à des questions factuelles simples"
        skills = "research,fact_lookup"
        status = "shared"
        is_online = True

    class MockRegistry:
        def __init__(self, db):
            self.db = db
            
        def get_agent(self, agent_id):
            if agent_id == "agent-researcher-1":
                return MockAgent()
            return None

    monkeypatch.setattr("agentmesh_server.api.a2a.AgentRegistry", MockRegistry)

    response = client.get("/agents/agent-researcher-1/card")
    assert response.status_code == 200
    assert response.json() == {
        "id": "agent-researcher-1",
        "name": "Agent Chercheur",
        "description": "Répond à des questions factuelles simples",
        "skills": ["research", "fact_lookup"],
        "url": "/agents/agent-researcher-1"
    }

def test_get_agent_card_empty_skills(monkeypatch):
    class MockAgent:
        id = "agent-empty-skills"
        name = "Agent No Skills"
        description = "Has no skills"
        skills = ""
        status = "shared"
        is_online = True

    class MockRegistry:
        def __init__(self, db):
            pass
            
        def get_agent(self, agent_id):
            return MockAgent()

    monkeypatch.setattr("agentmesh_server.api.a2a.AgentRegistry", MockRegistry)

    response = client.get("/agents/agent-empty-skills/card")
    assert response.status_code == 200
    assert response.json() == {
        "id": "agent-empty-skills",
        "name": "Agent No Skills",
        "description": "Has no skills",
        "skills": [],
        "url": "/agents/agent-empty-skills"
    }

def test_get_agent_card_not_found(monkeypatch):
    class MockRegistry:
        def __init__(self, db):
            pass
            
        def get_agent(self, agent_id):
            return None

    monkeypatch.setattr("agentmesh_server.api.a2a.AgentRegistry", MockRegistry)

    response = client.get("/agents/unknown/card")
    assert response.status_code == 404
    assert response.json()["detail"] == "Agent not found"

def test_get_agent_card_offline(monkeypatch):
    class MockAgent:
        id = "agent-offline"
        name = "Agent Offline"
        description = ""
        skills = ""
        status = "shared"
        is_online = False

    class MockRegistry:
        def __init__(self, db):
            pass
            
        def get_agent(self, agent_id):
            return MockAgent()

    monkeypatch.setattr("agentmesh_server.api.a2a.AgentRegistry", MockRegistry)

    response = client.get("/agents/agent-offline/card")
    assert response.status_code == 404
    assert response.json()["detail"] == "Agent disconnected"

def test_create_and_get_task_success(monkeypatch):
    class MockAgent:
        id = "agent-target"
        name = "Target"
        description = ""
        skills = ""
        status = "shared"
        is_online = True

    class MockRegistry:
        def __init__(self, db):
            self.db = db
            
        def get_agent(self, agent_id):
            if agent_id == "agent-target":
                return MockAgent()
            return None

    monkeypatch.setattr("agentmesh_server.api.a2a.AgentRegistry", MockRegistry)

    from unittest.mock import AsyncMock
    mock_ws_transport = AsyncMock()
    app.state.transports = {"agent-target": mock_ws_transport}

    # 1. Create task
    response = client.post(
        "/agents/agent-target/tasks",
        json={"fromAgentId": "agent-source", "input": "Hello"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "taskId" in data
    assert data["status"] == "working"
    task_id = data["taskId"]
    
    mock_ws_transport.send_raw_message.assert_called_once_with(
        "agent-target", 
        {"type": "task", "taskId": task_id, "input": "Hello"}
    )

    # 2. Get task
    response2 = client.get(f"/agents/agent-target/tasks/{task_id}")
    assert response2.status_code == 200
    data2 = response2.json()
    assert data2["taskId"] == task_id
    assert data2["status"] == "working"
    assert data2["output"] is None
    assert data2["error"] is None

def test_create_task_agent_not_found(monkeypatch):
    class MockRegistry:
        def __init__(self, db): pass
        def get_agent(self, agent_id): return None
    monkeypatch.setattr("agentmesh_server.api.a2a.AgentRegistry", MockRegistry)

    response = client.post(
        "/agents/unknown/tasks",
        json={"fromAgentId": "agent-source", "input": "Hello"}
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "Agent not found"

def test_create_task_agent_offline(monkeypatch):
    class MockAgent:
        id = "agent-offline"
        status = "shared"
        is_online = False
    class MockRegistry:
        def __init__(self, db): pass
        def get_agent(self, agent_id): return MockAgent()
    monkeypatch.setattr("agentmesh_server.api.a2a.AgentRegistry", MockRegistry)

    response = client.post(
        "/agents/agent-offline/tasks",
        json={"fromAgentId": "agent-source", "input": "Hello"}
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "Agent disconnected"

def test_create_task_agent_no_ws_transport(monkeypatch):
    class MockAgent:
        id = "agent-no-ws"
        status = "shared"
        is_online = True
    class MockRegistry:
        def __init__(self, db): pass
        def get_agent(self, agent_id): return MockAgent()
    monkeypatch.setattr("agentmesh_server.api.a2a.AgentRegistry", MockRegistry)
    
    app.state.transports = {}

    response = client.post(
        "/agents/agent-no-ws/tasks",
        json={"fromAgentId": "agent-source", "input": "Hello"}
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "Agent disconnected"

def test_get_task_not_found():
    response = client.get("/agents/agent-1/tasks/non-existent-task-id")
    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"

def test_get_agent_card_private(monkeypatch):
    class MockAgent:
        id = "agent-private"
        name = "Private Agent"
        description = ""
        skills = ""
        status = "private"
        is_online = True

    class MockRegistry:
        def __init__(self, db): pass
        def get_agent(self, agent_id): return MockAgent()

    monkeypatch.setattr("agentmesh_server.api.a2a.AgentRegistry", MockRegistry)

    response = client.get("/agents/agent-private/card")
    assert response.status_code == 404
    assert response.json()["detail"] == "Agent not found"

def test_create_task_private_agent(monkeypatch):
    class MockAgent:
        id = "agent-private"
        status = "private"
        is_online = True
    class MockRegistry:
        def __init__(self, db): pass
        def get_agent(self, agent_id): return MockAgent()
    monkeypatch.setattr("agentmesh_server.api.a2a.AgentRegistry", MockRegistry)

    response = client.post(
        "/agents/agent-private/tasks",
        json={"fromAgentId": "agent-source", "input": "Hello"}
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "Agent not found"
