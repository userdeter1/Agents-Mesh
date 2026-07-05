from typing import Any

from agentmesh_sdk.adapters.base import AgentAdapter, AgentRunResult

class CrewAIAdapter(AgentAdapter):
    """Adaptateur pour CrewAI.
    
    ATTENTION : La méthode kickoff() de CrewAI ne remonte pas nativement une 
    liste structurée des appels d'outils. L'adaptateur retournera donc toujours 
    tools=None. Le dashboard n'affichera que le texte brut pour ce framework.
    """
    
    def __init__(self, agent: Any, input_key: str = "input"):
        """
        :param agent: L'objet Crew
        :param input_key: La clé du dictionnaire attendue par les tâches de la Crew.
        """
        self.agent = agent
        self.input_key = input_key

    async def run(self, message: str) -> AgentRunResult:
        # kickoff_async est disponible nativement sur l'objet Crew
        result = await self.agent.kickoff_async(inputs={self.input_key: message})
        
        # Le résultat est un objet contenant généralement un attribut .raw
        content = getattr(result, "raw", str(result))
        
        # CrewAI ne fournit pas d'accès direct et standardisé aux appels d'outils
        return AgentRunResult(content=content, tools=None)
