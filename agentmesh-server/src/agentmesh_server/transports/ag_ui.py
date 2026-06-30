import json
from typing import AsyncGenerator, Callable, Any
from pydantic import BaseModel
from agentmesh_server.transports.base import AgentTransport

class Message(BaseModel):
    id: str
    role: str
    content: str

class RunAgentInput(BaseModel):
    threadId: str
    runId: str
    messages: list[Message]

class AGUITransport(AgentTransport):
    """
    Transport AG-UI : orchestre l'émission d'un sous-ensemble d'événements
    AG-UI (RUN_STARTED, TEXT_MESSAGE_*, TOOL_CALL_START/RESULT, RUN_FINISHED/RUN_ERROR)
    pour une exécution donnée, au format SSE.

    Ne gère pas STATE_SNAPSHOT/STATE_DELTA/CUSTOM (hors périmètre de cette étape),
    ni TOOL_CALL_ARGS (le résultat de l'outil est affiché directement).
    """

    def __init__(self, execute_run: Callable[[str, RunAgentInput], AsyncGenerator[dict, None]]):
        """
        Initialise le transport.
        
        Args:
            execute_run: Un callable (ex: méthode du WebSocketTransport ou mock) 
                         qui retourne un générateur asynchrone d'événements AG-UI bruts 
                         (dict) provenant de l'agent.
        """
        self.execute_run = execute_run

    async def handle_connection(self, agent_id: str, connection: Any) -> None:
        """
        Implémentation requise par AgentTransport.
        Dans ce contexte (SSE HTTP), la connexion est gérée au niveau de la route.
        Ce transport est utilisé uniquement pour relayer les messages via handle_run.
        """
        pass

    def _format_sse(self, event: dict) -> str:
        return f"data: {json.dumps(event)}\n\n"

    async def handle_run(
        self, agent_id: str, run_input: RunAgentInput
    ) -> AsyncGenerator[str, None]:
        """
        Émet la séquence d'événements pour une exécution, déjà formatés en
        lignes SSE ("data: {...}\\n\\n"), prêtes à être streamées par une
        StreamingResponse FastAPI.

        Ordre garanti :
        RUN_STARTED -> TEXT_MESSAGE_START -> TEXT_MESSAGE_CONTENT (1..n)
        [-> TOOL_CALL_START -> TOOL_CALL_RESULT]* -> TEXT_MESSAGE_END
        -> RUN_FINISHED (ou RUN_ERROR à la place, si exception)
        
        Réponses aux questions d'architecture sur `execute_run` :
        1. L'implémentation concrète de `execute_run` sera codée lors de la création
           de la route `POST /agents/{agent_id}/chat` (issue dédiée à l'API Chat).
        2. Cette implémentation vivra idéalement dans un nouveau module d'orchestration
           (ex: `services/chat.py`) ou directement comme closure dans `api/chat.py`,
           pour lier la requête HTTP à la connexion WebSocket active.
        3. La signature `Callable[[str, RunAgentInput], AsyncGenerator[dict, None]]`
           reste suffisante : elle découple parfaitement le cycle de vie AG-UI du
           transport WebSocket sous-jacent.
        """
        open_message_id = None
        try:
            # Toujours commencer par RUN_STARTED
            yield self._format_sse({
                "type": "RUN_STARTED",
                "threadId": run_input.threadId,
                "runId": run_input.runId
            })

            # Récupération et relais des événements générés par l'agent via le transport sous-jacent
            async for event in self.execute_run(agent_id, run_input):
                event_type = event.get("type")
                if event_type == "TEXT_MESSAGE_START":
                    open_message_id = event.get("messageId")
                elif event_type == "TEXT_MESSAGE_END":
                    open_message_id = None

                yield self._format_sse(event)

            if open_message_id is not None:
                raise RuntimeError("L'agent s'est déconnecté en laissant un message inachevé.")

            # Fin normale de l'exécution
            yield self._format_sse({
                "type": "RUN_FINISHED",
                "threadId": run_input.threadId,
                "runId": run_input.runId
            })

        except Exception as e:
            # Clôturer un message texte éventuellement resté ouvert
            if open_message_id is not None:
                yield self._format_sse({
                    "type": "TEXT_MESSAGE_END",
                    "messageId": open_message_id
                })
            
            # En cas d'erreur, intercepter et émettre RUN_ERROR (remplace RUN_FINISHED)
            yield self._format_sse({
                "type": "RUN_ERROR",
                "threadId": run_input.threadId,
                "runId": run_input.runId,
                "message": str(e)
            })
