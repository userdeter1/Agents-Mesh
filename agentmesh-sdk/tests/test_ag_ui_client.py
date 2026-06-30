import pytest
import json
from unittest.mock import AsyncMock, MagicMock
from agentmesh_sdk.transports.ag_ui_client import AgUIFormatter
from agentmesh_sdk.node import MeshNode
from agentmesh_sdk.config import settings

# --- Groupe 1 — AgUIFormatter : formatage des événements ---

def test_format_text_response_produces_correct_sequence():
    """
    Une réponse texte complète produit exactement :
    TEXT_MESSAGE_START → TEXT_MESSAGE_CONTENT → TEXT_MESSAGE_END
    """
    events = AgUIFormatter.format_response("Bonjour !")

    types = [e["type"] for e in events]
    assert types == ["TEXT_MESSAGE_START", "TEXT_MESSAGE_CONTENT", "TEXT_MESSAGE_END"]

    message_ids = {e["messageId"] for e in events}
    assert len(message_ids) == 1

    start = next(e for e in events if e["type"] == "TEXT_MESSAGE_START")
    assert start["role"] == "assistant"

    content = next(e for e in events if e["type"] == "TEXT_MESSAGE_CONTENT")
    assert content["delta"] == "Bonjour !"

def test_format_text_chunks_produces_multiple_content_events():
    """
    Une réponse découpée en chunks produit autant de TEXT_MESSAGE_CONTENT
    que de chunks (simulé via chunk_size).
    """
    # "Bonjour !" = 9 caractères. Avec chunk_size=3, on aura 3 chunks ("Bon", "jou", "r !").
    events = AgUIFormatter.format_response("Bonjour !", chunk_size=3)

    types = [e["type"] for e in events]
    assert types[0] == "TEXT_MESSAGE_START"
    assert types[-1] == "TEXT_MESSAGE_END"

    content_events = [e for e in events if e["type"] == "TEXT_MESSAGE_CONTENT"]
    assert len(content_events) == 3

    assert "".join(e["delta"] for e in content_events) == "Bonjour !"

    all_message_ids = {e["messageId"] for e in events}
    assert len(all_message_ids) == 1

def test_format_tool_call_produces_tool_events():
    """
    Un appel d'outil produit TOOL_CALL_START suivi de TOOL_CALL_RESULT.
    """
    events = AgUIFormatter.format_response(
        "", 
        tools_used=[{"toolCallName": "get_time", "toolCallId": "tc-1", "content": "14:32"}]
    )

    types = [e["type"] for e in events]
    assert "TOOL_CALL_START" in types
    assert "TOOL_CALL_RESULT" in types
    assert types.index("TOOL_CALL_START") < types.index("TOOL_CALL_RESULT")

    start = next(e for e in events if e["type"] == "TOOL_CALL_START")
    assert start["toolCallId"] == "tc-1"
    assert start["toolCallName"] == "get_time"
    # parentMessageId correspond au message_id de la réponse (généré par format_response)
    parent_msg_id = next(e for e in events if e["type"] == "TEXT_MESSAGE_START")["messageId"]
    assert start["parentMessageId"] == parent_msg_id

    result = next(e for e in events if e["type"] == "TOOL_CALL_RESULT")
    assert result["toolCallId"] == "tc-1"
    assert result["content"] == "14:32"
    assert result["role"] == "tool"

def test_format_text_response_generates_unique_message_ids():
    """
    Deux appels successifs génèrent des messageId différents.
    """
    events_1 = AgUIFormatter.format_response("Premier")
    events_2 = AgUIFormatter.format_response("Deuxième")

    id_1 = events_1[0]["messageId"]
    id_2 = events_2[0]["messageId"]
    assert id_1 != id_2

# --- Groupe 2 — MeshNode : non-régression sans agent ---

def test_meshnode_without_agent_has_same_signature_as_step1():
    """
    MeshNode instancié sans paramètre `agent` fonctionne exactement
    comme à l'étape 1 : agent=None, heartbeat-only (pas d'erreur).
    """
    node = MeshNode(agent_id="node-no-agent", name="No Agent Node")

    assert node.agent_id == "node-no-agent"
    assert node.name == "No Agent Node"
    assert node.server_url == settings.default_server_url
    assert node.heartbeat_interval == settings.default_heartbeat_interval
    assert node.agent is None

@pytest.mark.asyncio
async def test_meshnode_without_agent_does_not_route_chat_messages():
    """
    Sans agent fourni, MeshNode ne tente pas de router les messages de type "chat".
    """
    node = MeshNode(agent_id="node-no-agent", name="No Agent Node")
    chat_message = json.dumps({"type": "chat", "content": "Bonjour", "messageId": "m1"})
    
    mock_websocket = AsyncMock()
    mock_websocket.__aiter__.return_value = [chat_message]
    
    # Ne doit pas crasher
    await node.transport._receive_loop(mock_websocket)
    
    # Sans agent, le transport ne devrait renvoyer aucun message (pas de send appelé)
    mock_websocket.send.assert_not_called()

# --- Groupe 3 — MeshNode : routage vers l'agent ---

@pytest.mark.asyncio
async def test_meshnode_with_agent_routes_chat_message_to_agent():
    """
    Un message "chat" est transmis à l'agent Agno via le transport.
    """
    mock_agent = MagicMock()
    mock_response = MagicMock()
    mock_response.content = "Bonjour, je suis l'agent !"
    mock_response.tools = None
    mock_agent.run.return_value = mock_response

    node = MeshNode(agent_id="chat-node", name="Chat Node", agent=mock_agent)

    chat_message = json.dumps({
        "type": "chat",
        "content": "Quelle heure est-il ?",
        "messageId": "msg-1",
    })

    mock_websocket = AsyncMock()
    mock_websocket.__aiter__.return_value = [chat_message]

    await node.transport._receive_loop(mock_websocket)

    # L'agent doit avoir été appelé
    mock_agent.run.assert_called_once_with("Quelle heure est-il ?")
    
    # Le websocket doit avoir été utilisé pour répondre
    assert mock_websocket.send.call_count > 0

@pytest.mark.asyncio
async def test_meshnode_with_agent_sends_agui_events_back():
    """
    La réponse de l'agent est formatée en événements AG-UI (TEXT_MESSAGE_*) et renvoyée.
    """
    mock_agent = MagicMock()
    mock_response = MagicMock()
    mock_response.content = "Bonjour !"
    mock_response.tools = None
    mock_agent.run.return_value = mock_response

    node = MeshNode(agent_id="chat-node-2", name="Chat Node 2", agent=mock_agent)

    chat_message = json.dumps({
        "type": "chat",
        "content": "Salut",
        "messageId": "msg-2",
    })

    mock_websocket = AsyncMock()
    mock_websocket.__aiter__.return_value = [chat_message]

    await node.transport._receive_loop(mock_websocket)

    # Vérification des envois
    sent_messages = [json.loads(call.args[0]) for call in mock_websocket.send.call_args_list]
    types = [m["type"] for m in sent_messages if isinstance(m, dict)]
    
    assert "TEXT_MESSAGE_START" in types
    assert "TEXT_MESSAGE_END" in types
    assert "chat_finished" in types

@pytest.mark.asyncio
async def test_meshnode_ignores_heartbeat_messages_with_agent():
    """
    Les messages "heartbeat" (ou tout ce qui n'est pas "chat")
    ne sont pas routés vers l'agent.
    """
    mock_agent = MagicMock()

    node = MeshNode(agent_id="hb-node", name="HB Node", agent=mock_agent)

    heartbeat_message = json.dumps({"type": "heartbeat"})
    
    mock_websocket = AsyncMock()
    mock_websocket.__aiter__.return_value = [heartbeat_message]

    await node.transport._receive_loop(mock_websocket)

    mock_agent.run.assert_not_called()
