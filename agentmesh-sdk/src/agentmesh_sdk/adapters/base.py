from dataclasses import dataclass
from typing import Protocol

@dataclass
class ToolCallInfo:
    tool_call_id: str
    tool_call_name: str
    content: str

@dataclass
class AgentRunResult:
    content: str
    tools: list[ToolCallInfo] | None

class AgentAdapter(Protocol):
    async def run(self, message: str) -> AgentRunResult:
        """Exécute l'agent sous-jacent et renvoie un résultat normalisé.
        Chaque implémentation gère elle-même si l'appel sous-jacent est
        sync (via asyncio.to_thread) ou déjà async (await direct)."""
        ...
