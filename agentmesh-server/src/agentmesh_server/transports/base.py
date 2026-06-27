from abc import ABC, abstractmethod

class AgentTransport(ABC):
    """
    Interface de base pour les transports d'agents.
    
    Cette interface sera implémentée par d'autres transports dans des étapes futures
    (par exemple AG-UI, A2A). Toute nouvelle implémentation de transport doit 
    respecter cette même signature pour rester interchangeable.
    """
    
    @abstractmethod
    async def handle_connection(self, agent_id: str, connection: any) -> None:
        """
        Gère la connexion entrante d'un agent.
        
        Args:
            agent_id: L'identifiant unique de l'agent.
            connection: L'objet de connexion spécifique au transport (ex: WebSocket).
        """
        pass
