import pytest
from unittest.mock import Mock
from agentmesh_sdk.adapters.langgraph_adapter import LangGraphAdapter

@pytest.mark.asyncio
async def test_langgraph_adapter_simple_response():
    agent_mock = Mock()
    message_mock = Mock()
    message_mock.content = "Hello from LangGraph"
    message_mock.tool_calls = None
    
    agent_mock.invoke.return_value = {"messages": [message_mock]}
    
    adapter = LangGraphAdapter(agent_mock)
    result = await adapter.run("Hi")
    
    assert result.content == "Hello from LangGraph"
    assert result.tools is None
    agent_mock.invoke.assert_called_once_with({"messages": [{"role": "user", "content": "Hi"}]})

@pytest.mark.asyncio
async def test_langgraph_adapter_with_tools():
    agent_mock = Mock()
    
    ai_msg = Mock()
    ai_msg.content = "Let me think"
    ai_msg.tool_calls = [{"id": "call_1", "name": "calculator"}]
    
    tool_msg = Mock()
    tool_msg.tool_call_id = "call_1"
    tool_msg.content = "42"
    tool_msg.tool_calls = None
    
    agent_mock.invoke.return_value = {"messages": [ai_msg, tool_msg]}
    
    adapter = LangGraphAdapter(agent_mock)
    result = await adapter.run("Calculate 2+2")
    
    assert result.content == "42" # Le dernier message de la liste
    assert result.tools is not None
    assert len(result.tools) == 1
    assert result.tools[0].tool_call_id == "call_1"
    assert result.tools[0].tool_call_name == "calculator"
    assert result.tools[0].content == "42"
