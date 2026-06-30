import pytest
import json
import asyncio
from unittest.mock import MagicMock, patch, AsyncMock
from agentmesh_sdk.node import MeshNode
from agentmesh_sdk.transports.websocket_client import WebSocketClientTransport

@pytest.fixture
def mock_websocket():
    ws = AsyncMock()
    # On simule un seul message entrant et on termine l'itération
    ws.__aiter__.return_value = [json.dumps({"type": "chat", "content": "Hello"})]
    return ws

import logging

@pytest.mark.asyncio
async def test_node_without_agent(mock_websocket, caplog):
    caplog.set_level(logging.INFO)
    # Test de non-régression
    node = MeshNode(agent_id="test", name="Test")
    
    # Exécute la boucle de réception (devrait se terminer après 1 message)
    await node.transport._receive_loop(mock_websocket)
    
    # Vérifie que le websocket n'a pas été appelé pour renvoyer des messages
    mock_websocket.send.assert_not_called()
    assert "Received chat message: Hello" in caplog.text

@pytest.mark.asyncio
async def test_node_with_mocked_agent(mock_websocket):
    # Agent mocké
    mock_agent = MagicMock()
    mock_response = MagicMock()
    mock_response.content = "Salut depuis l'agent"
    mock_response.tools = None
    mock_agent.run.return_value = mock_response
    
    node = MeshNode(agent_id="test", name="Test", agent=mock_agent)
    
    await node.transport._receive_loop(mock_websocket)
    
    mock_agent.run.assert_called_once_with("Hello")
    
    # Vérifie qu'on a bien envoyé la réponse via le websocket
    assert mock_websocket.send.call_count >= 3 # Au moins START, CONTENT, END
    
    # Vérification des messages envoyés
    sent_messages = [json.loads(call.args[0]) for call in mock_websocket.send.call_args_list]
    
    assert sent_messages[0]["type"] == "TEXT_MESSAGE_START"
    assert sent_messages[-2]["type"] == "TEXT_MESSAGE_END"
    assert sent_messages[-1]["type"] == "chat_finished"
    
    contents = [msg["delta"] for msg in sent_messages if msg["type"] == "TEXT_MESSAGE_CONTENT"]
    assert "".join(contents) == "Salut depuis l'agent"

@pytest.mark.asyncio
async def test_node_agent_error_handling(mock_websocket, caplog):
    # Agent mocké qui lève une exception
    mock_agent = MagicMock()
    mock_agent.run.side_effect = Exception("Erreur interne simulée")
    
    node = MeshNode(agent_id="test", name="Test", agent=mock_agent)
    
    await node.transport._receive_loop(mock_websocket)
    
    mock_agent.run.assert_called_once_with("Hello")
    
    # Le websocket ne doit rien envoyer (on laisse le serveur faire le timeout)
    mock_websocket.send.assert_not_called()
    
    # Vérifie que l'erreur est bien loggée
    assert "Agent error: Erreur interne simulée" in caplog.text
