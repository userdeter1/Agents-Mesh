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


def test_cors_preflight_chat_route():
    headers = {
        "Origin": "http://localhost:5500",
        "Access-Control-Request-Method": "POST",
        "Access-Control-Request-Headers": "Content-Type",
    }
    response = client.options("/agents/test-agent/chat", headers=headers)
    assert response.status_code == 200
    # On autorise toutes les origines pour le MVP
    assert response.headers.get("access-control-allow-origin") == "*"
    # On vérifie que POST est autorisé
    allow_methods = response.headers.get("access-control-allow-methods", "")
    assert "POST" in allow_methods or "*" in allow_methods
    # On vérifie que Content-Type est autorisé
    allow_headers = response.headers.get("access-control-allow-headers", "")
    assert "content-type" in allow_headers.lower() or "*" in allow_headers
