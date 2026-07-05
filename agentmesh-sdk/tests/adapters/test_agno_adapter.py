import pytest
from unittest.mock import Mock
from agentmesh_sdk.adapters.agno_adapter import AgnoAdapter

@pytest.mark.asyncio
async def test_agno_adapter_simple_response():
    # Mock de l'agent Agno
    agent_mock = Mock()
    response_mock = Mock()
    response_mock.content = "Hello from Agno"
    response_mock.tools = None
    response_mock.tool_calls = None
    
    agent_mock.run.return_value = response_mock
    
    adapter = AgnoAdapter(agent_mock)
    result = await adapter.run("Hi")
    
    assert result.content == "Hello from Agno"
    assert result.tools is None
    agent_mock.run.assert_called_once_with("Hi")

@pytest.mark.asyncio
async def test_agno_adapter_with_tools():
    # Mock de l'agent Agno
    agent_mock = Mock()
    response_mock = Mock()
    response_mock.content = "Let me check that <function>some_raw_tag</function>"
    response_mock.tools = [
        {"tool_call_id": "123", "tool_name": "get_weather", "content": "sunny"}
    ]
    
    agent_mock.run.return_value = response_mock
    
    adapter = AgnoAdapter(agent_mock)
    result = await adapter.run("Weather?")
    
    assert result.content == "Let me check that"  # Le regex de nettoyage s'est appliqué
    assert result.tools is not None
    assert len(result.tools) == 1
    assert result.tools[0].tool_call_id == "123"
    assert result.tools[0].tool_call_name == "get_weather"
    assert result.tools[0].content == "sunny"
