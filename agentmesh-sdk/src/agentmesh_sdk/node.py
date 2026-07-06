import logging
from typing import Any
from agentmesh_sdk.transports.websocket_client import WebSocketClientTransport
from agentmesh_sdk.config import settings
from agentmesh_sdk.adapters.base import AgentAdapter
from agentmesh_sdk.adapters.agno_adapter import AgnoAdapter

logger = logging.getLogger("agentmesh.sdk")


class MeshNode:
    def __init__(
        self,
        agent_id: str,
        name: str,
        server_url: str | None = None,
        heartbeat_interval: int | None = None,
        agent: "Any | None" = None,
        capabilities: list[str] | None = None,
        adapter: AgentAdapter | None = None,
        status: str = "private",
    ):
        self.agent_id = agent_id
        self.name = name
        self.server_url = server_url or settings.default_server_url
        self.heartbeat_interval = heartbeat_interval or settings.default_heartbeat_interval
        self.agent = agent
        self.capabilities = capabilities or []
        self.status = status
        
        # Résolution de l'adaptateur
        self.adapter = adapter
        if self.adapter is None and self.agent is not None:
            # Fallback rétrocompatible vers Agno si non fourni
            self.adapter = AgnoAdapter(self.agent)

        # Le transport se charge de la reconnexion et de la boucle de heartbeat
        self.transport = WebSocketClientTransport(
            server_url=self.server_url,
            agent_id=self.agent_id,
            name=self.name,
            heartbeat_interval=self.heartbeat_interval,
            adapter=self.adapter,
            capabilities=self.capabilities,
            status=self.status,
        )

    async def connect(self) -> None:
        """Ouvre la connexion WebSocket vers le agentmesh-server et démarre la boucle de heartbeat."""
        await self.transport.connect()
