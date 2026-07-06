import json
import logging
import asyncio
from typing import Dict
from fastapi import WebSocket, WebSocketDisconnect
from agentmesh_server.transports.base import AgentTransport
from agentmesh_server.registry.service import AgentRegistry

logger = logging.getLogger(__name__)


class WebSocketTransport(AgentTransport):
    def __init__(self, registry: AgentRegistry):
        self.registry = registry
        # Stocke les connexions actives par agent_id pour pouvoir leur envoyer des messages
        self.active_connections: Dict[str, WebSocket] = {}
        # Queues de réponses pour relayer les messages aux flux SSE
        self._response_queues: Dict[str, asyncio.Queue] = {}
        # Verrous rudimentaires (booléen) pour rejeter les conversations simultanées vers le même agent
        # Option A retenue : plus simple et suffisant pour le MVP.
        self.active_runs: set[str] = set()

    def acquire_run(self, agent_id: str) -> bool:
        """
        Tente d'acquérir le verrou pour démarrer une conversation avec cet agent.
        Retourne True si succès, False si une conversation est déjà en cours.
        """
        if agent_id in self.active_runs:
            return False
        self.active_runs.add(agent_id)
        return True

    def release_run(self, agent_id: str) -> None:
        """Libère le verrou de conversation de l'agent."""
        self.active_runs.discard(agent_id)

    def get_connection(self, agent_id: str) -> WebSocket:
        """
        Retourne la connexion WebSocket active d'un agent.

        Raises:
            ValueError: Si l'agent n'a pas de connexion active.
        """
        if agent_id not in self.active_connections:
            raise ValueError(f"Agent '{agent_id}' n'a pas de connexion WebSocket active.")
        return self.active_connections[agent_id]

    def get_response_queue(self, agent_id: str) -> asyncio.Queue:
        """
        Retourne la queue de réponses d'un agent.

        Raises:
            ValueError: Si l'agent n'a pas de queue active (non connecté).
        """
        if agent_id not in self._response_queues:
            raise ValueError(f"Aucune queue de réponse pour l'agent '{agent_id}'.")
        return self._response_queues[agent_id]

    async def handle_connection(self, agent_id: str, connection: WebSocket) -> None:
        await connection.accept()
        self.active_connections[agent_id] = connection
        self._response_queues[agent_id] = asyncio.Queue()

        try:
            while True:
                data = await connection.receive_text()
                try:
                    message = json.loads(data)
                    msg_type = message.get("type")

                    if msg_type == "heartbeat":
                        self.registry.heartbeat(agent_id)
                    elif msg_type in ("task_result", "task_error"):
                        task_id = message.get("taskId")
                        task_store = getattr(connection.app.state, "task_store", None)
                        if task_store and task_id:
                            if msg_type == "task_result":
                                task_store.update_status(task_id, status="completed", output=message.get("output"))
                            elif msg_type == "task_error":
                                task_store.update_status(task_id, status="failed", error=message.get("error"))
                        self.registry.record_activity(agent_id)
                    else:
                        # Contrat attendu : les messages non-heartbeat doivent
                        # être des événements AG-UI bruts (dict JSON).
                        await self._response_queues[agent_id].put(message)
                        self.registry.record_activity(agent_id)
                except json.JSONDecodeError:
                    logger.warning(
                        f"Invalid JSON received from agent {agent_id}: {data}"
                    )
                except ValueError as e:
                    # Gère le cas où l'agent n'est pas/plus enregistré
                    logger.error(f"Error processing message from agent {agent_id}: {e}")

        except WebSocketDisconnect:
            logger.info(f"Agent {agent_id} disconnected from WebSocket")
        except Exception as e:
            logger.error(f"WebSocket error for agent {agent_id}: {e}")
        finally:
            if agent_id in self.active_connections:
                del self.active_connections[agent_id]
            # Signal de fin de stream pour le consommateur de la queue
            if agent_id in self._response_queues:
                await self._response_queues[agent_id].put(None)
                del self._response_queues[agent_id]

    async def send_message(self, agent_id: str, content: str) -> None:
        """
        Envoie un message à l'agent connecté.
        (Prêt à être branché à une route API dans une étape suivante)
        """
        message = {"type": "chat", "content": content}
        await self.send_raw_message(agent_id, message)

    async def send_raw_message(self, agent_id: str, message: dict) -> None:
        """
        Envoie un message brut (dictionnaire JSON) à l'agent connecté.
        """
        if agent_id in self.active_connections:
            websocket = self.get_connection(agent_id)
            await websocket.send_text(json.dumps(message))
            self.registry.record_activity(agent_id)
        else:
            raise ValueError(f"Agent {agent_id} is not connected via WebSocket")
