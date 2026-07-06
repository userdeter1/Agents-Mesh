import asyncio
import pytest
from unittest.mock import AsyncMock, MagicMock
from agentmesh_server.transports.websocket import WebSocketTransport


@pytest.fixture
def mock_registry():
    registry = MagicMock()
    registry.heartbeat = MagicMock()
    return registry


def test_get_connection_raises_when_not_connected(mock_registry):
    transport = WebSocketTransport(mock_registry)
    with pytest.raises(ValueError, match="agent-1"):
        transport.get_connection("agent-1")


def test_get_response_queue_raises_when_not_connected(mock_registry):
    transport = WebSocketTransport(mock_registry)
    with pytest.raises(ValueError, match="agent-1"):
        transport.get_response_queue("agent-1")


@pytest.mark.asyncio
async def test_non_heartbeat_message_goes_to_queue(mock_registry):
    transport = WebSocketTransport(mock_registry)

    # Simule une connexion WebSocket qui envoie un message puis se déconnecte

    call_count = 0
    async def fake_receive_text():
        nonlocal call_count
        call_count += 1
        if call_count == 1:
            return '{"type": "chat_response", "delta": "bonjour"}'
        # Block indefinitely to keep the connection alive
        await asyncio.sleep(999)

    mock_ws = AsyncMock()
    mock_ws.receive_text = fake_receive_text
    mock_ws.accept = AsyncMock()

    # Lance handle_connection en arrière-plan
    task = asyncio.create_task(transport.handle_connection("agent-1", mock_ws))

    # Attend un peu que la queue soit alimentée
    await asyncio.sleep(0.05)

    queue = transport._response_queues.get("agent-1")
    assert queue is not None

    msg = await asyncio.wait_for(queue.get(), timeout=1.0)
    assert msg == {"type": "chat_response", "delta": "bonjour"}

    task.cancel()


@pytest.mark.asyncio
async def test_sentinel_put_on_disconnect(mock_registry):
    transport = WebSocketTransport(mock_registry)

    from fastapi.websockets import WebSocketDisconnect

    async def fake_receive_text():
        raise WebSocketDisconnect()

    mock_ws = AsyncMock()
    mock_ws.receive_text = fake_receive_text
    mock_ws.accept = AsyncMock()

    await transport.handle_connection("agent-1", mock_ws)

    # La queue ne doit plus exister après déconnexion
    assert "agent-1" not in transport._response_queues

@pytest.mark.asyncio
async def test_task_result_updates_task_store(mock_registry):
    transport = WebSocketTransport(mock_registry)
    mock_store = MagicMock()

    call_count = 0
    async def fake_receive_text():
        nonlocal call_count
        call_count += 1
        if call_count == 1:
            return '{"type": "task_result", "taskId": "task-123", "output": "Paris"}'
        await asyncio.sleep(999)

    mock_ws = AsyncMock()
    mock_ws.receive_text = fake_receive_text
    mock_ws.accept = AsyncMock()
    
    # Inject app.state.task_store into the mocked websocket
    mock_app = MagicMock()
    mock_app.state.task_store = mock_store
    mock_ws.app = mock_app

    task = asyncio.create_task(transport.handle_connection("agent-1", mock_ws))
    await asyncio.sleep(0.05)
    
    mock_store.update_status.assert_called_with("task-123", status="completed", output="Paris")
    task.cancel()

@pytest.mark.asyncio
async def test_task_error_updates_task_store(mock_registry):
    transport = WebSocketTransport(mock_registry)
    mock_store = MagicMock()

    call_count = 0
    async def fake_receive_text():
        nonlocal call_count
        call_count += 1
        if call_count == 1:
            return '{"type": "task_error", "taskId": "task-456", "error": "Timeout"}'
        await asyncio.sleep(999)

    mock_ws = AsyncMock()
    mock_ws.receive_text = fake_receive_text
    mock_ws.accept = AsyncMock()
    
    mock_app = MagicMock()
    mock_app.state.task_store = mock_store
    mock_ws.app = mock_app

    task = asyncio.create_task(transport.handle_connection("agent-1", mock_ws))
    await asyncio.sleep(0.05)
    
    mock_store.update_status.assert_called_with("task-456", status="failed", error="Timeout")
    mock_registry.record_activity.assert_called_with("agent-1")
    task.cancel()
