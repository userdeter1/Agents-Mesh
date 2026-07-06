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


def test_update_agent_status_valid():
    with client.websocket_connect("/agents/test-agent/connect"):
        pass

    response = client.put(
        "/agents/test-agent/status",
        json={"status": "sleep"}
    )
    assert response.status_code == 200
    assert response.json()["status"] == "sleep"


def test_update_agent_status_invalid_value():
    response = client.put(
        "/agents/test-agent/status",
        json={"status": "invalid_status"}
    )
    assert response.status_code == 422


def test_update_agent_status_unknown_agent():
    response = client.put(
        "/agents/unknown-agent/status",
        json={"status": "sleep"}
    )
    assert response.status_code == 404
