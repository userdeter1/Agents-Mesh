import pytest
import logging
import json
from unittest.mock import MagicMock, AsyncMock
from agentmesh_sdk.node import MeshNode

@pytest.fixture
def mock_websocket():
    ws = AsyncMock()
    # On simule un seul message entrant et on termine l'itération
    ws.__aiter__.return_value = [json.dumps({"type": "chat", "content": "Hello"})]
    return ws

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

@pytest.mark.asyncio
async def test_node_agent_dict_tools(mock_websocket):
    # Agent mocké qui retourne une liste de dict pour les outils (comme Agno)
    mock_agent = MagicMock()
    mock_response = MagicMock()
    mock_response.content = "Je vais utiliser un outil"
    mock_response.tools = [
        {
            "id": "call_123",
            "type": "function",
            "function": {
                "name": "get_current_time",
                "arguments": "{}"
            }
        },
        {
            "tool_name": "another_tool",
            "tool_args": {"foo": "bar"},
            "content": "tool_result"
        }
    ]
    mock_agent.run.return_value = mock_response
    
    node = MeshNode(agent_id="test_tools", name="Test Tools", agent=mock_agent)
    
    await node.transport._receive_loop(mock_websocket)
    
    mock_agent.run.assert_called_once_with("Hello")
    
    # Vérification des messages envoyés
    sent_messages = [json.loads(call.args[0]) for call in mock_websocket.send.call_args_list]
    
    # On doit trouver un TOOL_CALL_START et TOOL_CALL_RESULT
    tool_starts = [msg for msg in sent_messages if msg["type"] == "TOOL_CALL_START"]
    tool_results = [msg for msg in sent_messages if msg["type"] == "TOOL_CALL_RESULT"]
    
    assert len(tool_starts) == 2
    assert len(tool_results) == 2
    
    # Vérifie les valeurs extraites du premier outil
    assert tool_starts[0]["toolCallId"] == "call_123"
    assert tool_starts[0]["toolCallName"] == "get_current_time"
    assert tool_results[0]["content"] == ""  # Pas de content
    
    assert "toolCallId" in tool_starts[1]
    assert tool_starts[1]["toolCallName"] == "another_tool"
    assert tool_results[1]["content"] == "tool_result"

@pytest.fixture
def mock_websocket_task():
    ws = AsyncMock()
    ws.__aiter__.return_value = [json.dumps({"type": "task", "taskId": "t123", "input": "Fais cette tâche"})]
    return ws

@pytest.mark.asyncio
async def test_node_receives_task(mock_websocket_task):
    mock_agent = MagicMock()
    mock_response = MagicMock()
    mock_response.content = "Tâche terminée"
    mock_response.tools = None
    mock_agent.run.return_value = mock_response
    
    node = MeshNode(agent_id="test_task", name="Test Task", agent=mock_agent)
    
    await node.transport._receive_loop(mock_websocket_task)
    
    mock_agent.run.assert_called_once_with("Fais cette tâche")
    
    mock_websocket_task.send.assert_called_once()
    sent_msg = json.loads(mock_websocket_task.send.call_args[0][0])
    assert sent_msg["type"] == "task_result"
    assert sent_msg["taskId"] == "t123"
    assert sent_msg["output"] == "Tâche terminée"

@pytest.mark.asyncio
async def test_node_receives_task_agent_error(mock_websocket_task, caplog):
    mock_agent = MagicMock()
    mock_agent.run.side_effect = Exception("Erreur pendant la tâche")
    
    node = MeshNode(agent_id="test_task_err", name="Test Task Err", agent=mock_agent)
    
    await node.transport._receive_loop(mock_websocket_task)
    
    mock_agent.run.assert_called_once_with("Fais cette tâche")
    
    mock_websocket_task.send.assert_called_once()
    sent_msg = json.loads(mock_websocket_task.send.call_args[0][0])
    assert sent_msg["type"] == "task_error"
    assert sent_msg["taskId"] == "t123"
    assert sent_msg["error"] == "Erreur pendant la tâche"
    assert "Error processing task t123" in caplog.text

@pytest.mark.asyncio
async def test_node_receives_task_without_agent(mock_websocket_task, caplog):
    caplog.set_level(logging.INFO)
    node = MeshNode(agent_id="test_no_agent", name="Test No Agent")
    
    await node.transport._receive_loop(mock_websocket_task)
    
    mock_websocket_task.send.assert_not_called()
    # It might just silently ignore or log debug, here we just verify it doesn't crash or send anything
