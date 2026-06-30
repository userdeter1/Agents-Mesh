from agentmesh_sdk.transports.ag_ui_client import AgUIFormatter

def test_format_response_text_only():
    text = "Bonjour le monde"
    events = AgUIFormatter.format_response(text, chunk_size=5)
    
    assert len(events) >= 3 # START, at least one CONTENT, END
    
    # 1. TEXT_MESSAGE_START
    start_event = events[0]
    assert start_event["type"] == "TEXT_MESSAGE_START"
    assert "messageId" in start_event
    assert start_event["role"] == "assistant"
    
    message_id = start_event["messageId"]
    
    # 2. TEXT_MESSAGE_CONTENT
    content_events = [e for e in events if e["type"] == "TEXT_MESSAGE_CONTENT"]
    assert len(content_events) == 4 # "Bonjo", "ur le", " mond", "e"
    for e in content_events:
        assert e["messageId"] == message_id
        assert "delta" in e
        
    assert "".join([e["delta"] for e in content_events]) == text
    
    # 3. TEXT_MESSAGE_END
    end_event = events[-1]
    assert end_event["type"] == "TEXT_MESSAGE_END"
    assert end_event["messageId"] == message_id
    
def test_format_response_with_tools():
    text = "Je vais utiliser un outil."
    tools = [
        {"toolCallId": "call_123", "toolCallName": "get_weather", "content": "Il fait beau"}
    ]
    
    events = AgUIFormatter.format_response(text, tools_used=tools, chunk_size=100)
    
    # START, CONTENT, END, TOOL_CALL_START, TOOL_CALL_RESULT
    assert len(events) == 5
    
    message_id = events[0]["messageId"]
    
    # Check tool start
    tool_start = events[3]
    assert tool_start["type"] == "TOOL_CALL_START"
    assert tool_start["toolCallId"] == "call_123"
    assert tool_start["toolCallName"] == "get_weather"
    assert tool_start["parentMessageId"] == message_id
    
    # Check tool result
    tool_result = events[4]
    assert tool_result["type"] == "TOOL_CALL_RESULT"
    assert "messageId" in tool_result
    assert tool_result["messageId"] != message_id # New message for the tool result
    assert tool_result["toolCallId"] == "call_123"
    assert tool_result["content"] == "Il fait beau"
    assert tool_result["role"] == "tool"

def test_format_empty_text():
    events = AgUIFormatter.format_response("", chunk_size=5)
    
    assert len(events) == 3
    assert events[0]["type"] == "TEXT_MESSAGE_START"
    assert events[1]["type"] == "TEXT_MESSAGE_CONTENT"
    assert events[1]["delta"] == ""
    assert events[2]["type"] == "TEXT_MESSAGE_END"
    
    message_id = events[0]["messageId"]
    assert events[1]["messageId"] == message_id
    assert events[2]["messageId"] == message_id
