import pytest
from unittest.mock import patch, MagicMock
from agentmesh_sdk.node import MeshNode
from agentmesh_sdk.config import settings


def test_node_initialization():
    node = MeshNode(
        server_url="ws://localhost:8000", agent_id="test-agent", name="Test Agent"
    )
    assert node.server_url == "ws://localhost:8000"
    assert node.agent_id == "test-agent"
    assert node.name == "Test Agent"


def test_websocket_url_construction():
    node = MeshNode(
        server_url="http://localhost:8000", agent_id="test-agent", name="Test Agent"
    )
    # Vérifie que le transport a bien converti http en ws
    url = node.transport.ws_url
    assert url.startswith("ws://localhost:8000/agents/test-agent/connect")
    assert "name=Test+Agent" in url


def test_websocket_url_with_capabilities():
    node = MeshNode(
        server_url="http://localhost:8000",
        agent_id="test-agent",
        name="Test Agent",
        capabilities=["research", "fact_lookup"],
    )
    url = node.transport.ws_url
    assert url.startswith("ws://localhost:8000/agents/test-agent/connect")
    assert "name=Test+Agent" in url
    assert "skills=research" in url
    assert "skills=fact_lookup" in url

@pytest.mark.asyncio
async def test_connect_calls_transport():
    node = MeshNode(
        server_url="ws://localhost:8000", agent_id="test-agent", name="Test Agent"
    )

    with patch.object(
        node.transport, "connect", new_callable=MagicMock
    ) as mock_connect:
        # Fait en sorte que connect soit une coroutine
        async def async_mock():
            pass

        mock_connect.return_value = async_mock()

        await node.connect()
        mock_connect.assert_called_once()


def test_node_uses_default_settings_when_not_provided():
    node = MeshNode(agent_id="test-agent", name="Test Agent")
    assert node.server_url == settings.default_server_url
    assert node.heartbeat_interval == settings.default_heartbeat_interval
