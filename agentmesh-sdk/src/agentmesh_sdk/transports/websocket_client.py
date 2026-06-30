import asyncio
import json
import uuid
import logging
import websockets
from websockets.asyncio.client import ClientConnection
from typing import Any
from urllib.parse import urlparse, urlencode
from agentmesh_sdk.transports.ag_ui_client import AgUIFormatter

logger = logging.getLogger(__name__)


class WebSocketClientTransport:
    def __init__(
        self, server_url: str, agent_id: str, name: str, heartbeat_interval: int, agent: Any | None = None
    ):
        self.server_url = server_url
        self.agent_id = agent_id
        self.name = name
        self.name = name
        self.heartbeat_interval = heartbeat_interval
        self.agent = agent

        # Remplacement de http/https par ws/wss si besoin
        parsed = urlparse(server_url)
        scheme = "wss" if parsed.scheme == "https" else "ws"

        # Construction de l'URL finale avec query params
        query = urlencode({"name": self.name})
        base_ws_url = f"{scheme}://{parsed.netloc}{parsed.path}"
        self.ws_url = (
            f"{base_ws_url.rstrip('/')}/agents/{self.agent_id}/connect?{query}"
        )

    async def connect(self) -> None:
        """Boucle de reconnexion automatique infinie."""
        while True:
            try:
                logger.info(f"Attempting to connect to {self.ws_url}")
                async with websockets.connect(self.ws_url) as websocket:
                    logger.info("Connected to AgentMesh server")

                    # Lance les tâches de lecture et de heartbeat
                    heartbeat_task = asyncio.create_task(
                        self._heartbeat_loop(websocket)
                    )
                    receive_task = asyncio.create_task(self._receive_loop(websocket))

                    # Attend qu'une des tâches se termine (ce qui arrive en cas d'erreur/déconnexion)
                    done, pending = await asyncio.wait(
                        [heartbeat_task, receive_task],
                        return_when=asyncio.FIRST_COMPLETED,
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

    async def _heartbeat_loop(self, websocket: ClientConnection) -> None:
        """Envoie un heartbeat régulier au serveur."""
        while True:
            try:
                await websocket.send(json.dumps({"type": "heartbeat"}))
                logger.debug("Heartbeat sent")
                await asyncio.sleep(self.heartbeat_interval)
            except Exception as e:
                logger.error(f"Heartbeat loop error: {e}")
                break

    async def _run_agent(self, message: str) -> tuple[str, list | None]:
        """Exécute l'agent (ex: Agno) dans un thread séparé s'il est synchrone."""
        def run_sync():
            # Support basique pour l'API Agno : agent.run(message)
            return self.agent.run(message)
            
        # Exécution dans un thread pour ne pas bloquer la boucle asynchrone
        response = await asyncio.to_thread(run_sync)
        
        # L'objet de réponse Agno contient généralement .content et potentiellement .tools ou .tool_calls
        content = getattr(response, "content", str(response))
        tools = getattr(response, "tools", getattr(response, "tool_calls", None))
        
        formatted_tools = None
        if tools:
            formatted_tools = []
            for tool in tools:
                tool_dict = {}
                
                if isinstance(tool, dict):
                    tool_dict["toolCallId"] = tool.get("tool_call_id") or tool.get("id", str(uuid.uuid4()))
                    
                    if "tool_name" in tool:
                        tool_dict["toolCallName"] = tool["tool_name"]
                    elif "function" in tool and isinstance(tool["function"], dict):
                        tool_dict["toolCallName"] = tool["function"].get("name", "unknown_tool")
                    else:
                        tool_dict["toolCallName"] = tool.get("name", "unknown_tool")
                        
                    tool_dict["content"] = tool.get("content") or tool.get("result", "")
                else:
                    # Repli pour format objet (versions futures ou autres frameworks)
                    if hasattr(tool, "toolCallId"): 
                        tool_dict["toolCallId"] = tool.toolCallId
                    elif hasattr(tool, "id"): 
                        tool_dict["toolCallId"] = tool.id
                    else:
                        tool_dict["toolCallId"] = str(uuid.uuid4())
                    
                    if hasattr(tool, "toolCallName"): 
                        tool_dict["toolCallName"] = tool.toolCallName
                    elif hasattr(tool, "function") and hasattr(tool.function, "name"): 
                        tool_dict["toolCallName"] = tool.function.name
                    elif hasattr(tool, "name"): 
                        tool_dict["toolCallName"] = tool.name
                    else:
                        tool_dict["toolCallName"] = "unknown_tool"
                    
                    if hasattr(tool, "content"): 
                        tool_dict["content"] = tool.content
                    elif hasattr(tool, "result"): 
                        tool_dict["content"] = tool.result
                    else:
                        tool_dict["content"] = ""
                
                formatted_tools.append(tool_dict)
                
        return content, formatted_tools

    async def _receive_loop(self, websocket: ClientConnection) -> None:
        """Écoute les messages entrants (ex: chat depuis le serveur)."""
        try:
            async for message in websocket:
                try:
                    data = json.loads(message)
                    if data.get("type") == "chat":
                        content = data.get("content", "")
                        logger.info(f"Received chat message: {content}")
                        if self.agent is not None:
                            try:
                                response_text, tools_used = await self._run_agent(content)
                                events = AgUIFormatter.format_response(text=response_text, tools_used=tools_used)
                                for event in events:
                                    await websocket.send(json.dumps(event))
                                # Signal de fin de génération au serveur pour éviter le timeout
                                await websocket.send(json.dumps({"type": "chat_finished"}))
                            except Exception as e:
                                logger.error(f"Agent error: {e}")
                                # Option : envoyer un message d'erreur formaté au serveur
                                # events = AgUIFormatter.format_response(text=f"Une erreur est survenue : {str(e)}")
                                # for event in events:
                                #     await websocket.send(json.dumps(event))
                                # Conformément aux consignes, on laisse le serveur timer-out
                                # ou déclencher un RUN_ERROR si on choisit de ne rien envoyer, 
                                # ou bien on choisit explicitement de ne rien envoyer ici.
                except json.JSONDecodeError:
                    logger.warning(f"Received non-JSON message: {message}")
        except Exception as e:
            logger.error(f"Receive loop error: {e}")
