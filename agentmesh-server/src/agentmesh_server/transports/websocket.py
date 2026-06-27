import json
import logging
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

    async def handle_connection(self, agent_id: str, connection: WebSocket) -> None:
        await connection.accept()
        self.active_connections[agent_id] = connection

        try:
            while True:
                data = await connection.receive_text()
                try:
                    message = json.loads(data)
                    msg_type = message.get("type")

                    if msg_type == "heartbeat":
                        self.registry.heartbeat(agent_id)
                    else:
                        logger.warning(
                            f"Unknown message type '{msg_type}' from agent {agent_id}"
                        )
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

    async def send_message(self, agent_id: str, content: str) -> None:
        """
        Envoie un message à l'agent connecté.
        (Prêt à être branché à une route API dans une étape suivante)
        """
        if agent_id in self.active_connections:
            websocket = self.active_connections[agent_id]
            message = {"type": "chat", "content": content}
            await websocket.send_text(json.dumps(message))
        else:
            raise ValueError(f"Agent {agent_id} is not connected via WebSocket")
