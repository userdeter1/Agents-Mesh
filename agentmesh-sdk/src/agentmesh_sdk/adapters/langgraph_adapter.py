import asyncio
from typing import Any

from agentmesh_sdk.adapters.base import AgentAdapter, AgentRunResult, ToolCallInfo

class LangGraphAdapter(AgentAdapter):
    """Adaptateur pour LangGraph (create_react_agent) et la nouvelle API LangChain (create_agent)."""
    
    def __init__(self, agent: Any):
        self.agent = agent

    async def run(self, message: str) -> AgentRunResult:
        def run_sync():
            return self.agent.invoke({"messages": [{"role": "user", "content": message}]})
            
        result = await asyncio.to_thread(run_sync)
        
        messages = result.get("messages", [])
        content = ""
        formatted_tools = None
        
        if messages:
            last_message = messages[-1]
            content = getattr(last_message, "content", str(last_message))
            
            # Recherche des appels d'outils et de leurs résultats
            tool_calls_map = {}
            for msg in messages:
                # Si le message contient des appels d'outils
                if getattr(msg, "tool_calls", None):
                    for tc in msg.tool_calls:
                        tool_calls_map[tc["id"]] = tc
                        
                # Si le message est un résultat d'outil (ToolMessage)
                if getattr(msg, "tool_call_id", None) and msg.tool_call_id in tool_calls_map:
                    if formatted_tools is None:
                        formatted_tools = []
                        
                    tc = tool_calls_map[msg.tool_call_id]
                    formatted_tools.append(ToolCallInfo(
                        tool_call_id=tc["id"],
                        tool_call_name=tc.get("name", "unknown_tool"),
                        content=getattr(msg, "content", str(msg))
                    ))

        return AgentRunResult(content=content, tools=formatted_tools)
