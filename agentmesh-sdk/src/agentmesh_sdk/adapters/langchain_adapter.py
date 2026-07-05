import asyncio
import uuid
from typing import Any

from agentmesh_sdk.adapters.base import AgentAdapter, AgentRunResult, ToolCallInfo

class LangChainAdapter(AgentAdapter):
    """Adaptateur pour le legacy AgentExecutor de LangChain."""
    
    def __init__(self, agent: Any):
        self.agent = agent

    async def run(self, message: str) -> AgentRunResult:
        def run_sync():
            return self.agent.invoke({"input": message})
            
        result = await asyncio.to_thread(run_sync)
        
        content = result.get("output", "")
        formatted_tools = None
        
        # Tool calls sont disponibles uniquement si return_intermediate_steps=True
        if hasattr(self.agent, "return_intermediate_steps") and self.agent.return_intermediate_steps:
            intermediate_steps = result.get("intermediate_steps", [])
            if intermediate_steps:
                formatted_tools = []
                for action, observation in intermediate_steps:
                    formatted_tools.append(ToolCallInfo(
                        tool_call_id=str(uuid.uuid4()), # AgentAction n'a pas toujours un ID unique garanti
                        tool_call_name=getattr(action, "tool", "unknown_tool"),
                        content=str(observation)
                    ))
                    
        return AgentRunResult(content=content, tools=formatted_tools)
