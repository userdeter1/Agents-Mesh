import asyncio
import logging
from agentmesh_sdk.transports.websocket_client import WebSocketClientTransport

logger = logging.getLogger("agentmesh.sdk")

class MeshNode:
    def __init__(self, server_url: str, agent_id: str, name: str, heartbeat_interval: int = 10):
        self.server_url = server_url
        self.agent_id = agent_id
        self.name = name
        self.heartbeat_interval = heartbeat_interval
        
        # Le transport se charge de la reconnexion et de la boucle de heartbeat
        self.transport = WebSocketClientTransport(
            server_url=server_url,
            agent_id=agent_id,
            name=name,
            heartbeat_interval=heartbeat_interval
        )

    async def connect(self) -> None:
        """Ouvre la connexion WebSocket vers le agentmesh-server et démarre la boucle de heartbeat."""
        await self.transport.connect()
