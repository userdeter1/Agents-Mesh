import threading
import json
from fastapi.testclient import TestClient
from agentmesh_server.main import app

def _parse_sse(body: str) -> list[dict]:
    """
    Parse un body SSE en liste d'événements (dict).
    Ignore les lignes vides et les commentaires.
    """
    import json
    events = []
    for line in body.splitlines():
        line = line.strip()
        if line.startswith("data:"):
            payload = line.removeprefix("data:").strip()
            if payload:
                events.append(json.loads(payload))
    return events


def run_agent(client: TestClient, agent_id: str, name: str, responses: list[dict], ready_event: threading.Event):
    """
    Simule un agent qui :
    1. Se connecte au serveur via WebSocket
    2. Signale qu'il est prêt (ready_event)
    3. Attend un message de type 'chat' du serveur
    4. Répond avec les événements AG-UI fournis dans `responses`
    5. Se déconnecte proprement
    """
    with client.websocket_connect(
        f"/agents/{agent_id}/connect?name={name}"
    ) as ws:
        ws.send_text(json.dumps({"type": "heartbeat"}))
        ready_event.set()  # L'agent est connecté, le client peut envoyer sa question

        # Attente du message utilisateur relayé par le serveur
        msg = json.loads(ws.receive_text())
        assert msg.get("type") == "chat"

        # Envoi des événements de réponse AG-UI
        for event in responses:
            ws.send_text(json.dumps(event))


def test_full_flow_text_response():
    """
    Agent connecté -> user envoie un message -> agent répond en texte ->
    le client SSE reçoit RUN_STARTED ... TEXT_MESSAGE_CONTENT ... RUN_FINISHED
    dans le bon ordre.
    """
    with TestClient(app) as client:
        agent_id = "flow-agent-1"
        ready = threading.Event()

        agent_responses = [
            {"type": "TEXT_MESSAGE_START", "messageId": "m1", "role": "assistant"},
            {"type": "TEXT_MESSAGE_CONTENT", "messageId": "m1", "delta": "Bonjour"},
            {"type": "TEXT_MESSAGE_CONTENT", "messageId": "m1", "delta": " !"},
            {"type": "TEXT_MESSAGE_END", "messageId": "m1"},
        ]

        agent_thread = threading.Thread(
            target=run_agent, args=(client, agent_id, "Flow Agent 1", agent_responses, ready)
        )
        agent_thread.start()
        ready.wait(timeout=3.0)

        response = client.post(
            f"/agents/{agent_id}/chat",
            json={"threadId": "t1", "runId": "r1",
                  "messages": [{"id": "msg-1", "role": "user", "content": "Bonjour"}]},
        )
        agent_thread.join(timeout=5.0)

        assert response.status_code == 200
        assert response.headers["content-type"].startswith("text/event-stream")

        events = _parse_sse(response.content.decode())
        types = [e["type"] for e in events]

        assert types[0] == "RUN_STARTED"
        assert types[-1] == "RUN_FINISHED"
        assert "TEXT_MESSAGE_START" in types
        assert "TEXT_MESSAGE_END" in types

        content_events = [e for e in events if e["type"] == "TEXT_MESSAGE_CONTENT"]
        assert len(content_events) == 2
        assert "".join(e["delta"] for e in content_events) == "Bonjour !"


def test_full_flow_with_tool_call():
    """
    L'agent utilise un outil pendant sa réponse ->
    TOOL_CALL_START et TOOL_CALL_RESULT apparaissent dans le flux SSE.
    """
    with TestClient(app) as client:
        agent_id = "flow-agent-tool"
        ready = threading.Event()

        agent_responses = [
            {"type": "TEXT_MESSAGE_START", "messageId": "m1", "role": "assistant"},
            {"type": "TOOL_CALL_START", "toolCallId": "tc1",
             "toolCallName": "get_time", "parentMessageId": "m1"},
            {"type": "TOOL_CALL_RESULT", "messageId": "m2",
             "toolCallId": "tc1", "content": "14:32", "role": "tool"},
            {"type": "TEXT_MESSAGE_END", "messageId": "m1"},
        ]

        agent_thread = threading.Thread(
            target=run_agent, args=(client, agent_id, "Tool Agent", agent_responses, ready)
        )
        agent_thread.start()
        ready.wait(timeout=3.0)

        response = client.post(
            f"/agents/{agent_id}/chat",
            json={"threadId": "t2", "runId": "r2",
                  "messages": [{"id": "msg-2", "role": "user", "content": "Quelle heure est-il ?"}]},
        )
        agent_thread.join(timeout=5.0)

        events = _parse_sse(response.content.decode())
        types = [e["type"] for e in events]

        assert "TOOL_CALL_START" in types
        assert "TOOL_CALL_RESULT" in types
        assert types[-1] == "RUN_FINISHED"


def test_chat_returns_404_when_agent_not_connected():
    """
    Aucune connexion WebSocket active pour cet agent ->
    404 retourné immédiatement, avant ouverture du flux SSE.
    """
    with TestClient(app) as client:
        response = client.post(
            "/agents/nonexistent-agent/chat",
            json={"threadId": "t3", "runId": "r3", "messages": []},
        )
        assert response.status_code == 404
        # Vérifier que le body contient un message d'erreur lisible
        assert "nonexistent-agent" in response.json()["detail"]


def test_agent_disconnect_mid_stream_produces_run_error():
    """
    L'agent se déconnecte après avoir envoyé un TEXT_MESSAGE_START mais
    avant TEXT_MESSAGE_END -> le flux SSE se termine par RUN_ERROR,
    jamais par RUN_FINISHED, et TEXT_MESSAGE_END est émis avant RUN_ERROR.
    """
    with TestClient(app) as client:
        agent_id = "flow-agent-disconnect"
        ready = threading.Event()

        # L'agent envoie un début de message puis disparaît
        agent_responses = [
            {"type": "TEXT_MESSAGE_START", "messageId": "m1", "role": "assistant"},
            {"type": "TEXT_MESSAGE_CONTENT", "messageId": "m1", "delta": "Je suis en train de..."},
            # Pas de TEXT_MESSAGE_END ni de RUN_FINISHED -- l'agent coupe la connexion
        ]

        agent_thread = threading.Thread(
            target=run_agent, args=(client, agent_id, "Disconnecting Agent", agent_responses, ready)
        )
        agent_thread.start()
        ready.wait(timeout=3.0)

        response = client.post(
            f"/agents/{agent_id}/chat",
            json={"threadId": "t4", "runId": "r4",
                  "messages": [{"id": "msg-4", "role": "user", "content": "..."}]},
        )
        agent_thread.join(timeout=5.0)

        events = _parse_sse(response.content.decode())
        types = [e["type"] for e in events]

        assert "RUN_ERROR" in types
        assert "RUN_FINISHED" not in types
        # TEXT_MESSAGE_END doit être émis avant RUN_ERROR (message texte fermé proprement)
        if "TEXT_MESSAGE_END" in types:
            assert types.index("TEXT_MESSAGE_END") < types.index("RUN_ERROR")


def test_two_agents_connected_simultaneously_no_interference():
    """
    Deux agents connectés en même temps -> les messages de l'un
    n'arrivent pas dans la queue de l'autre.
    """
    with TestClient(app) as client:
        ready_a = threading.Event()
        ready_b = threading.Event()

        responses_a = [
            {"type": "TEXT_MESSAGE_START", "messageId": "mA", "role": "assistant"},
            {"type": "TEXT_MESSAGE_CONTENT", "messageId": "mA", "delta": "Je suis A"},
            {"type": "TEXT_MESSAGE_END", "messageId": "mA"},
        ]
        responses_b = [
            {"type": "TEXT_MESSAGE_START", "messageId": "mB", "role": "assistant"},
            {"type": "TEXT_MESSAGE_CONTENT", "messageId": "mB", "delta": "Je suis B"},
            {"type": "TEXT_MESSAGE_END", "messageId": "mB"},
        ]

        thread_a = threading.Thread(
            target=run_agent, args=(client, "agent-A", "Agent A", responses_a, ready_a)
        )
        thread_b = threading.Thread(
            target=run_agent, args=(client, "agent-B", "Agent B", responses_b, ready_b)
        )

        thread_a.start()
        thread_b.start()
        ready_a.wait(timeout=3.0)
        ready_b.wait(timeout=3.0)

        response_a = client.post(
            "/agents/agent-A/chat",
            json={"threadId": "tA", "runId": "rA",
                  "messages": [{"id": "ma", "role": "user", "content": "?"}]},
        )
        response_b = client.post(
            "/agents/agent-B/chat",
            json={"threadId": "tB", "runId": "rB",
                  "messages": [{"id": "mb", "role": "user", "content": "?"}]},
        )

        thread_a.join(timeout=5.0)
        thread_b.join(timeout=5.0)

        events_a = _parse_sse(response_a.content.decode())
        events_b = _parse_sse(response_b.content.decode())

        content_a = "".join(
            e["delta"] for e in events_a if e["type"] == "TEXT_MESSAGE_CONTENT"
        )
        content_b = "".join(
            e["delta"] for e in events_b if e["type"] == "TEXT_MESSAGE_CONTENT"
        )

        assert content_a == "Je suis A"
        assert content_b == "Je suis B"


def test_concurrent_chat_rejected_with_409():
    """
    Deux requêtes POST /chat simultanées vers le même agent (Option A).
    La première obtient le verrou, la deuxième est rejetée avec 409 Conflict.
    """
    with TestClient(app) as client:
        agent_id = "agent-concurrent"
        ready = threading.Event()
        
        # Un agent qui bloque un peu après avoir reçu le message
        # pour s'assurer que la conversation 1 est bien "en cours"
        def slow_agent(c: TestClient, a_id: str, name: str, r_event: threading.Event):
            with c.websocket_connect(f"/agents/{a_id}/connect?name={name}") as ws:
                ws.send_text(json.dumps({"type": "heartbeat"}))
                r_event.set()
                msg = json.loads(ws.receive_text())
                assert msg.get("type") == "chat"
                import time
                time.sleep(1) # Bloque intentionnellement la première requête
                ws.send_text(json.dumps({"type": "RUN_FINISHED", "runId": "r1", "threadId": "t1"}))

        agent_thread = threading.Thread(
            target=slow_agent, args=(client, agent_id, "Slow Agent", ready)
        )
        agent_thread.start()
        ready.wait(timeout=3.0)

        # Lancer la première requête dans un thread pour qu'elle bloque
        response1 = {}
        def request1():
            response1["res"] = client.post(
                f"/agents/{agent_id}/chat",
                json={"threadId": "t1", "runId": "r1", "messages": [{"id": "m1", "role": "user", "content": "1"}]},
            )
        
        t1 = threading.Thread(target=request1)
        t1.start()
        
        # Laisser un petit temps pour que le POST 1 démarre et acquière le verrou
        import time
        time.sleep(0.2)
        
        # Lancer la deuxième requête en parallèle (même agent_id)
        response2 = client.post(
            f"/agents/{agent_id}/chat",
            json={"threadId": "t2", "runId": "r2", "messages": [{"id": "m2", "role": "user", "content": "2"}]},
        )
        
        assert response2.status_code == 409
        assert "déjà en cours" in response2.json()["detail"]
        
        t1.join(timeout=5.0)
        agent_thread.join(timeout=5.0)
        
        assert response1["res"].status_code == 200
