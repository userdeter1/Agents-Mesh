import asyncio
import json
import uuid
import logging
import websockets
import re
from websockets.asyncio.client import ClientConnection
from typing import Any
from urllib.parse import urlparse, urlencode
from agentmesh_sdk.transports.ag_ui_client import AgUIFormatter

logger = logging.getLogger(__name__)


class WebSocketClientTransport:
    def __init__(
        self,
        server_url: str,
        agent_id: str,
        name: str,
        heartbeat_interval: int,
        agent: Any | None = None,
        capabilities: list[str] | None = None,
    ):
        self.server_url = server_url
        self.agent_id = agent_id
        self.name = name
        self.heartbeat_interval = heartbeat_interval
        self.agent = agent
        self.capabilities = capabilities or []

        # Remplacement de http/https par ws/wss si besoin
        parsed = urlparse(server_url)
        scheme = "wss" if parsed.scheme == "https" else "ws"

        # Construction de l'URL finale avec query params
        # Use doseq=True to encode list elements as multiple keys (e.g. skills=research&skills=lookup)
        query = urlencode({"name": self.name, "skills": self.capabilities}, doseq=True)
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
        if content and isinstance(content, str):
            # Enlever les balises d'appel d'outils brutes (spécifique à certains modèles comme Groq via Agno)
            content = re.sub(r"<function[^>]*>.*?</function>\s*", "", content, flags=re.DOTALL)
            content = content.strip()

        tools = getattr(response, "tools", getattr(response, "tool_calls", None))
        
        formatted_tools = None
        if tools:
            formatted_tools = []
            for tool in tools:
                if isinstance(tool, dict):
                    tool_dict = {
                        "toolCallId": tool.get("tool_call_id") or tool.get("id") or str(uuid.uuid4()),
                        "toolCallName": tool.get("tool_name") or (tool.get("function") or {}).get("name") or tool.get("name", "unknown_tool"),
                        "content": tool.get("content") or tool.get("result", "")
                    }
                else:
                    # Repli pour format objet (versions futures ou autres frameworks)
                    func_obj = getattr(tool, "function", None)
                    func_name = getattr(func_obj, "name", None) if func_obj else None
                    
                    tool_call_id = getattr(tool, "tool_call_id", getattr(tool, "toolCallId", getattr(tool, "id", None)))
                    if not tool_call_id:
                        tool_call_id = str(uuid.uuid4())
                        
                    tool_call_name = getattr(tool, "tool_name", getattr(tool, "toolCallName", func_name or getattr(tool, "name", "unknown_tool")))
                    tool_content = getattr(tool, "content", getattr(tool, "result", ""))
                    
                    tool_dict = {
                        "toolCallId": tool_call_id,
                        "toolCallName": tool_call_name,
                        "content": tool_content
                    }
                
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
                    elif data.get("type") == "task" and self.agent is not None:
                        task_id = data.get("taskId")
                        task_input = data.get("input", "")
                        try:
                            # _run_agent renvoie (content, tools)
                            response_text, _ = await self._run_agent(task_input)
                            await websocket.send(json.dumps({
                                "type": "task_result",
                                "taskId": task_id,
                                "output": response_text,
                            }))
                        except Exception as e:
                            logger.error(f"Error processing task {task_id}: {e}")
                            await websocket.send(json.dumps({
                                "type": "task_error",
                                "taskId": task_id,
                                "error": str(e),
                            }))
                except json.JSONDecodeError:
                    logger.warning(f"Received non-JSON message: {message}")
        except Exception as e:
            logger.error(f"Receive loop error: {e}")
