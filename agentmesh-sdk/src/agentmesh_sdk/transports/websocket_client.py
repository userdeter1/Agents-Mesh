import asyncio
import json
import logging
import websockets
from urllib.parse import urlparse, urlencode

logger = logging.getLogger(__name__)

class WebSocketClientTransport:
    def __init__(self, server_url: str, agent_id: str, name: str, heartbeat_interval: int):
        self.server_url = server_url
        self.agent_id = agent_id
        self.name = name
        self.heartbeat_interval = heartbeat_interval
        
        # Remplacement de http/https par ws/wss si besoin
        parsed = urlparse(server_url)
        scheme = "wss" if parsed.scheme == "https" else "ws"
        
        # Construction de l'URL finale avec query params
        query = urlencode({"name": self.name})
        base_ws_url = f"{scheme}://{parsed.netloc}{parsed.path}"
        self.ws_url = f"{base_ws_url.rstrip('/')}/agents/{self.agent_id}/connect?{query}"

    async def connect(self) -> None:
        """Boucle de reconnexion automatique infinie."""
        while True:
            try:
                logger.info(f"Attempting to connect to {self.ws_url}")
                async with websockets.connect(self.ws_url) as websocket:
                    logger.info("Connected to AgentMesh server")
                    
                    # Lance les tâches de lecture et de heartbeat
                    heartbeat_task = asyncio.create_task(self._heartbeat_loop(websocket))
                    receive_task = asyncio.create_task(self._receive_loop(websocket))
                    
                    # Attend qu'une des tâches se termine (ce qui arrive en cas d'erreur/déconnexion)
                    done, pending = await asyncio.wait(
                        [heartbeat_task, receive_task],
                        return_when=asyncio.FIRST_COMPLETED
                    )
                    
                    # Annule l'autre tâche
                    for task in pending:
                        task.cancel()
                        
            except websockets.exceptions.ConnectionClosed:
                logger.warning("Connection closed by server")
            except Exception as e:
                logger.error(f"Connection error: {e}")
                
            logger.info("Reconnecting in 5 seconds...")
            await asyncio.sleep(5)

    async def _heartbeat_loop(self, websocket: websockets.WebSocketClientProtocol) -> None:
        """Envoie un heartbeat régulier au serveur."""
        while True:
            try:
                await websocket.send(json.dumps({"type": "heartbeat"}))
                logger.debug("Heartbeat sent")
                await asyncio.sleep(self.heartbeat_interval)
            except Exception as e:
                logger.error(f"Heartbeat loop error: {e}")
                break

    async def _receive_loop(self, websocket: websockets.WebSocketClientProtocol) -> None:
        """Écoute les messages entrants (ex: chat depuis le serveur)."""
        try:
            async for message in websocket:
                try:
                    data = json.loads(message)
                    if data.get("type") == "chat":
                        logger.info(f"Received chat message: {data.get('content')}")
                except json.JSONDecodeError:
                    logger.warning(f"Received non-JSON message: {message}")
        except Exception as e:
            logger.error(f"Receive loop error: {e}")
