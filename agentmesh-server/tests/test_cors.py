from fastapi.testclient import TestClient
from agentmesh_server.main import app

client = TestClient(app)


def test_preflight_options_chat_route():
    """
    Simule le preflight OPTIONS qu'un navigateur envoie avant un POST fetch.
    Vérifie que les headers CORS de la réponse autorisent bien la requête réelle.
    """
    response = client.options(
        "/agents/test-agent/chat",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "Content-Type",
        },
    )
    assert response.status_code in (200, 204)
    assert "access-control-allow-origin" in response.headers
    assert "POST" in response.headers.get("access-control-allow-methods", "")
    assert "content-type" in response.headers.get("access-control-allow-headers", "").lower()


def test_preflight_options_agents_route():
    """
    Même vérification pour GET /agents (utilisé par AgentList via polling).
    """
    response = client.options(
        "/agents",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "Content-Type",
        },
    )
    assert response.status_code in (200, 204)
    assert "access-control-allow-origin" in response.headers


def test_health_returns_200():
    """
    GET /health retourne 200 — utilisé par le dashboard pour l'indicateur de connexion.
    """
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
