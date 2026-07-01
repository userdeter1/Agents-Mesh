import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from agentmesh_server.main import app

client = TestClient(app)


def test_invalid_agent_id_rejected():
    with pytest.raises(WebSocketDisconnect) as exc_info:
        with client.websocket_connect("/agents/invalid id!/connect"):
            pass
    assert exc_info.value.code == 1008


def test_empty_agent_id_rejected():
    # En FastAPI, une route avec un paramètre de chemin vide peut retourner un 404
    response = client.get("/agents//connect")
    assert response.status_code == 404
