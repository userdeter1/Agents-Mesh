import asyncio
import os
from agno.agent import Agent
from agno.models.groq import Groq
from agentmesh_sdk import MeshNode
from dotenv import load_dotenv

def get_current_time() -> str:
    """Retourne l'heure actuelle."""
    from datetime import datetime
    return datetime.now().strftime("%H:%M:%S")

async def main():
    # Load environment variables from .env file
    load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))
    
    if not os.environ.get("GROQ_API_KEY"):
        print("ATTENTION: La variable d'environnement GROQ_API_KEY n'est pas définie.")
        print("Veuillez définir cette variable avant d'exécuter.")

    agent = Agent(
        model=Groq(id="llama-3.3-70b-versatile"),
        tools=[get_current_time],
        instructions="Tu es un assistant utile et concis. Utilise ton outil UNIQUEMENT si l'utilisateur te demande explicitement l'heure. S'il te pose une autre question, réponds naturellement sans utiliser d'outil.",
    )
    node = MeshNode(agent_id="chat-agent-1", name="Agent de chat AG-UI", agent=agent)
    print("Démarrage de l'agent de chat. En attente de messages...")
    await node.connect()

if __name__ == "__main__":
    asyncio.run(main())
