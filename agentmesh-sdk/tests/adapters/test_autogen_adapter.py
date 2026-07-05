import pytest
from unittest.mock import Mock, AsyncMock
from agentmesh_sdk.adapters.autogen_adapter import AutoGenAdapter

@pytest.mark.asyncio
async def test_autogen_adapter_simple_response():
    agent_mock = AsyncMock()
    
    last_msg = Mock()
    last_msg.content = "Hello from AutoGen"
    
    result_mock = Mock()
    result_mock.messages = [last_msg]
    
    agent_mock.run.return_value = result_mock
    
    adapter = AutoGenAdapter(agent_mock)
    result = await adapter.run("Hi")
    
    assert result.content == "Hello from AutoGen"
    assert result.tools is None
    agent_mock.run.assert_called_once_with(task="Hi")

@pytest.mark.asyncio
async def test_autogen_adapter_with_tools():
    agent_mock = AsyncMock()
    
    # ToolCallRequestEvent
    req_event = Mock()
    req_event.__class__.__name__ = "ToolCallRequestEvent"
    fc = Mock()
    fc.id = "call_xyz"
    fc.name = "get_weather"
    req_event.content = [fc]
    
    # ToolCallExecutionEvent
    exec_event = Mock()
    exec_event.__class__.__name__ = "ToolCallExecutionEvent"
    fe = Mock()
    fe.call_id = "call_xyz"
    fe.content = "cloudy"
    exec_event.content = [fe]
    
    # Text message
    last_msg = Mock()
    last_msg.content = "It is cloudy"
    
    result_mock = Mock()
    result_mock.messages = [req_event, exec_event, last_msg]
    
    agent_mock.run.return_value = result_mock
    
    adapter = AutoGenAdapter(agent_mock)
    result = await adapter.run("Weather?")
    
    assert result.content == "It is cloudy"
    assert result.tools is not None
    assert len(result.tools) == 1
    assert result.tools[0].tool_call_id == "call_xyz"
    assert result.tools[0].tool_call_name == "get_weather"
    assert result.tools[0].content == "cloudy"
