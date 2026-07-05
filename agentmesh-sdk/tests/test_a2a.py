import pytest
import httpx
from unittest.mock import patch, AsyncMock, MagicMock
from agentmesh_sdk.a2a import delegate_task

@pytest.mark.asyncio
async def test_delegate_task_success():
    mock_post_response = MagicMock()
    mock_post_response.raise_for_status = MagicMock()
    mock_post_response.json.return_value = {"taskId": "task-123"}

    mock_get_response1 = MagicMock()
    mock_get_response1.raise_for_status = MagicMock()
    mock_get_response1.json.return_value = {"status": "working"}

    mock_get_response2 = MagicMock()
    mock_get_response2.raise_for_status = MagicMock()
    mock_get_response2.json.return_value = {"status": "completed", "output": "Le résultat attendu"}

    mock_post = AsyncMock(return_value=mock_post_response)
    mock_get = AsyncMock(side_effect=[mock_get_response1, mock_get_response2])

    with patch("httpx.AsyncClient.post", new=mock_post):
        with patch("httpx.AsyncClient.get", new=mock_get):
            result = await delegate_task(
                server_url="http://localhost:8000",
                from_agent_id="agent-A",
                to_agent_id="agent-B",
                input_text="Fais ceci",
                poll_interval=0.01,
                timeout=1.0
            )
            
            assert result == "Le résultat attendu"
            mock_post.assert_called_once_with(
                "http://localhost:8000/agents/agent-B/tasks",
                json={"fromAgentId": "agent-A", "input": "Fais ceci"}
            )
            assert mock_get.call_count == 2
            mock_get.assert_called_with("http://localhost:8000/agents/agent-B/tasks/task-123")

@pytest.mark.asyncio
async def test_delegate_task_failure():
    mock_post_response = MagicMock()
    mock_post_response.raise_for_status = MagicMock()
    mock_post_response.json.return_value = {"taskId": "task-456"}

    mock_get_response = MagicMock()
    mock_get_response.raise_for_status = MagicMock()
    mock_get_response.json.return_value = {"status": "failed", "error": "Crash interne"}

    mock_post = AsyncMock(return_value=mock_post_response)
    mock_get = AsyncMock(return_value=mock_get_response)

    with patch("httpx.AsyncClient.post", new=mock_post):
        with patch("httpx.AsyncClient.get", new=mock_get):
            with pytest.raises(RuntimeError, match="Task failed: Crash interne"):
                await delegate_task(
                    server_url="http://localhost:8000",
                    from_agent_id="agent-A",
                    to_agent_id="agent-B",
                    input_text="Fais cela",
                    poll_interval=0.01
                )

@pytest.mark.asyncio
async def test_delegate_task_timeout():
    mock_post_response = MagicMock()
    mock_post_response.raise_for_status = MagicMock()
    mock_post_response.json.return_value = {"taskId": "task-789"}

    mock_get_response = MagicMock()
    mock_get_response.raise_for_status = MagicMock()
    mock_get_response.json.return_value = {"status": "working"}

    mock_post = AsyncMock(return_value=mock_post_response)
    mock_get = AsyncMock(return_value=mock_get_response)

    with patch("httpx.AsyncClient.post", new=mock_post):
        with patch("httpx.AsyncClient.get", new=mock_get):
            with pytest.raises(TimeoutError, match="Task task-789 did not complete"):
                await delegate_task(
                    server_url="http://localhost:8000",
                    from_agent_id="agent-A",
                    to_agent_id="agent-B",
                    input_text="Fais cela",
                    poll_interval=0.1,
                    timeout=0.25
                )
