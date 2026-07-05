from typing import Any

from agentmesh_sdk.adapters.base import AgentAdapter, AgentRunResult, ToolCallInfo

class AutoGenAdapter(AgentAdapter):
    """Adaptateur pour le package autogen-agentchat (AutoGen moderne)."""
    
    def __init__(self, agent: Any):
        self.agent = agent

    async def run(self, message: str) -> AgentRunResult:
        # L'API autogen-agentchat est asynchrone par défaut
        result = await self.agent.run(task=message)
        
        messages = getattr(result, "messages", [])
        content = ""
        formatted_tools = None
        
        if messages:
            last_message = messages[-1]
            content = getattr(last_message, "content", str(last_message))
            
            # AutoGen-AgentChat: On cherche les ToolCallRequestEvent
            # Chaque requête contient une liste de FunctionCall
            tool_requests_map = {}
            for msg in messages:
                # Identification simple par classe ou attributs
                class_name = msg.__class__.__name__
                
                if class_name == "ToolCallRequestEvent":
                    # Il peut y avoir plusieurs appels dans le même événement
                    for fc in msg.content:
                        tool_requests_map[fc.id] = fc
                        
                elif class_name == "ToolCallExecutionEvent":
                    if formatted_tools is None:
                        formatted_tools = []
                        
                    for fe in msg.content:
                        # fe.call_id est l'ID de l'appel d'outil
                        fc = tool_requests_map.get(fe.call_id)
                        name = fc.name if fc else "unknown_tool"
                        
                        formatted_tools.append(ToolCallInfo(
                            tool_call_id=fe.call_id,
                            tool_call_name=name,
                            content=fe.content
                        ))

        return AgentRunResult(content=content, tools=formatted_tools)
