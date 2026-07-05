import asyncio
import re
import uuid
from typing import Any

from agentmesh_sdk.adapters.base import AgentAdapter, AgentRunResult, ToolCallInfo

class AgnoAdapter(AgentAdapter):
    def __init__(self, agent: Any):
        self.agent = agent

    async def run(self, message: str) -> AgentRunResult:
        def run_sync():
            return self.agent.run(message)
            
        response = await asyncio.to_thread(run_sync)
        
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
                    tool_call_id = tool.get("tool_call_id") or tool.get("id") or str(uuid.uuid4())
                    tool_call_name = tool.get("tool_name") or (tool.get("function") or {}).get("name") or tool.get("name", "unknown_tool")
                    tool_content = tool.get("content") or tool.get("result", "")
                else:
                    func_obj = getattr(tool, "function", None)
                    func_name = getattr(func_obj, "name", None) if func_obj else None
                    
                    tool_call_id = getattr(tool, "tool_call_id", getattr(tool, "toolCallId", getattr(tool, "id", None)))
                    if not tool_call_id:
                        tool_call_id = str(uuid.uuid4())
                        
                    tool_call_name = getattr(tool, "tool_name", getattr(tool, "toolCallName", func_name or getattr(tool, "name", "unknown_tool")))
                    tool_content = getattr(tool, "content", getattr(tool, "result", ""))
                    
                formatted_tools.append(ToolCallInfo(
                    tool_call_id=tool_call_id,
                    tool_call_name=tool_call_name,
                    content=tool_content
                ))
                
        return AgentRunResult(content=content, tools=formatted_tools)
