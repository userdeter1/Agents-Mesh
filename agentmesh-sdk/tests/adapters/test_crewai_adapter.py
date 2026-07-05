import pytest
from unittest.mock import Mock, AsyncMock
from agentmesh_sdk.adapters.crewai_adapter import CrewAIAdapter

@pytest.mark.asyncio
async def test_crewai_adapter_simple_response():
    agent_mock = AsyncMock()
    
    result_mock = Mock()
    result_mock.raw = "Hello from CrewAI"
    
    agent_mock.kickoff_async.return_value = result_mock
    
    adapter = CrewAIAdapter(agent_mock, input_key="topic")
    result = await adapter.run("Hi")
    
    assert result.content == "Hello from CrewAI"
    assert result.tools is None
    agent_mock.kickoff_async.assert_called_once_with(inputs={"topic": "Hi"})
