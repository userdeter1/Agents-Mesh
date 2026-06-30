import json
import pytest
from agentmesh_server.transports.ag_ui import AGUITransport, RunAgentInput, Message

@pytest.mark.asyncio
async def test_run_emits_events_in_correct_order():
    async def mock_execute(agent_id, run_input):
        yield {"type": "TEXT_MESSAGE_START", "messageId": "msg-1", "role": "assistant"}
        yield {"type": "TEXT_MESSAGE_CONTENT", "messageId": "msg-1", "delta": "Quelle heure est-il ?"}
        yield {"type": "TEXT_MESSAGE_END", "messageId": "msg-1"}

    transport = AGUITransport(execute_run=mock_execute)
    run_input = RunAgentInput(
        threadId="thread-1", runId="run-1",
        messages=[Message(id="msg-1", role="user", content="Quelle heure est-il ?")],
    )

    events = [json.loads(line.removeprefix("data: ").strip())
              async for line in transport.handle_run("agent-1", run_input)]

    types = [e["type"] for e in events]
    assert types[0] == "RUN_STARTED"
    assert types[-1] in ("RUN_FINISHED", "RUN_ERROR")
    assert "TEXT_MESSAGE_START" in types
    assert "TEXT_MESSAGE_END" in types
    assert types == [
        "RUN_STARTED",
        "TEXT_MESSAGE_START",
        "TEXT_MESSAGE_CONTENT",
        "TEXT_MESSAGE_END",
        "RUN_FINISHED"
    ]

@pytest.mark.asyncio
async def test_run_error_replaces_run_finished_on_exception():
    async def mock_execute_error(agent_id, run_input):
        if False:
            yield {}
        raise ValueError("Simulated error")

    transport = AGUITransport(execute_run=mock_execute_error)
    run_input = RunAgentInput(threadId="t", runId="r", messages=[])

    events = [json.loads(line.removeprefix("data: ").strip())
              async for line in transport.handle_run("agent-1", run_input)]

    types = [e["type"] for e in events]
    assert "RUN_ERROR" in types
    assert "RUN_FINISHED" not in types
    assert events[-1]["message"] == "Simulated error"

@pytest.mark.asyncio
async def test_run_error_closes_open_text_message():
    async def mock_execute_late_error(agent_id, run_input):
        yield {"type": "TEXT_MESSAGE_START", "messageId": "msg-1", "role": "assistant"}
        yield {"type": "TEXT_MESSAGE_CONTENT", "messageId": "msg-1", "delta": "Bonj"}
        raise RuntimeError("Connexion agent perdue en plein milieu")

    transport = AGUITransport(execute_run=mock_execute_late_error)
    run_input = RunAgentInput(threadId="t", runId="r", messages=[])

    events = [json.loads(line.removeprefix("data: ").strip())
              async for line in transport.handle_run("agent-1", run_input)]

    types = [e["type"] for e in events]
    assert "RUN_ERROR" in types
    assert "RUN_FINISHED" not in types
    assert "TEXT_MESSAGE_END" in types
    # Ensure TEXT_MESSAGE_END appears exactly before RUN_ERROR
    assert types[-2] == "TEXT_MESSAGE_END"
    assert types[-1] == "RUN_ERROR"

@pytest.mark.asyncio
async def test_tool_call_events_omitted_when_no_tool_used():
    async def mock_execute_text(agent_id, run_input):
        yield {"type": "TEXT_MESSAGE_START", "messageId": "msg-1", "role": "assistant"}
        yield {"type": "TEXT_MESSAGE_CONTENT", "messageId": "msg-1", "delta": "bonjour"}
        yield {"type": "TEXT_MESSAGE_END", "messageId": "msg-1"}

    transport = AGUITransport(execute_run=mock_execute_text)
    run_input = RunAgentInput(threadId="t", runId="r",
                               messages=[Message(id="m", role="user", content="bonjour")])

    events = [json.loads(line.removeprefix("data: ").strip())
              async for line in transport.handle_run("agent-1", run_input)]

    types = [e["type"] for e in events]
    assert "TOOL_CALL_START" not in types
    assert "TOOL_CALL_RESULT" not in types

@pytest.mark.asyncio
async def test_tool_call_events_included():
    async def mock_execute_tool(agent_id, run_input):
        yield {"type": "TEXT_MESSAGE_START", "messageId": "msg-1", "role": "assistant"}
        yield {"type": "TOOL_CALL_START", "toolCallId": "call-1", "toolCallName": "get_time", "parentMessageId": "msg-1"}
        yield {"type": "TOOL_CALL_RESULT", "messageId": "msg-2", "toolCallId": "call-1", "content": "12:00", "role": "tool"}
        yield {"type": "TEXT_MESSAGE_END", "messageId": "msg-1"}

    transport = AGUITransport(execute_run=mock_execute_tool)
    run_input = RunAgentInput(threadId="t", runId="r",
                               messages=[Message(id="m", role="user", content="heure?")])

    events = [json.loads(line.removeprefix("data: ").strip())
              async for line in transport.handle_run("agent-1", run_input)]

    types = [e["type"] for e in events]
    assert "TOOL_CALL_START" in types
    assert "TOOL_CALL_RESULT" in types
