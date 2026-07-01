from fastapi.testclient import TestClient
from typing import AsyncGenerator

from agentmesh_server.main import app

client = TestClient(app)

def test_chat_returns_404_when_agent_not_connected():
    response = client.post(
        "/agents/unknown-agent/chat",
        json={"threadId": "t1", "runId": "r1", "messages": []},
    )
    assert response.status_code == 404

def test_chat_streams_sse_events_for_connected_agent(monkeypatch):
    class MockTransport:
        def acquire_run(self, agent_id): return True
        def release_run(self, agent_id): pass
        async def send_message(self, agent_id, content):
            pass
            
    # Injection du mock dans l'accès partagé (state de l'app)
    app.state.transports = {"agent-1": MockTransport()}
    
    # Mock de AGUITransport.handle_run pour court-circuiter l'écoute WebSocket
    async def mock_handle_run(self, agent_id, run_input) -> AsyncGenerator[str, None]:
        yield "data: {\"type\": \"RUN_STARTED\"}\n\n"
        yield "data: {\"type\": \"TEXT_MESSAGE_START\"}\n\n"
        yield "data: {\"type\": \"RUN_FINISHED\"}\n\n"
        
    monkeypatch.setattr("agentmesh_server.api.chat.AGUITransport.handle_run", mock_handle_run)
    
    response = client.post(
        "/agents/agent-1/chat",
        json={"threadId": "t1", "runId": "r1",
              "messages": [{"id": "m1", "role": "user", "content": "salut"}]},
    )
    
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    
    # Consommation de la réponse (qui exécute le générateur et déclenche l'envoi + l'écoute)
    content = response.content.decode()
    assert "RUN_STARTED" in content
    assert "TEXT_MESSAGE_START" in content
    assert "RUN_FINISHED" in content

def test_chat_sends_user_message_via_websocket(monkeypatch):
    sent_messages = []
    
    class MockTransport:
        def acquire_run(self, agent_id): return True
        def release_run(self, agent_id): pass
        async def send_message(self, agent_id, content):
            sent_messages.append((agent_id, content))
            
    app.state.transports = {"agent-1": MockTransport()}
    
    async def mock_handle_run(self, agent_id, run_input) -> AsyncGenerator[str, None]:
        yield "data: {\"type\": \"RUN_STARTED\"}\n\n"
        
    monkeypatch.setattr("agentmesh_server.api.chat.AGUITransport.handle_run", mock_handle_run)
    
    response = client.post(
        "/agents/agent-1/chat",
        json={"threadId": "t1", "runId": "r1",
              "messages": [{"id": "m1", "role": "user", "content": "salut"}]},
    )
    
    # Exécute le générateur pour déclencher l'envoi du message
    list(response.iter_lines())
    
    assert len(sent_messages) == 1
    assert sent_messages[0][0] == "agent-1"
    assert sent_messages[0][1] == "salut"
