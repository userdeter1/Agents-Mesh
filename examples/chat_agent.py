import asyncio
import os
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agentmesh_sdk import MeshNode

def get_current_time() -> str:
    """Retourne l'heure actuelle."""
    from datetime import datetime
    return datetime.now().strftime("%H:%M:%S")

async def main():
    # INFO: Définir OPENAI_API_KEY dans l'environnement pour que ce test fonctionne avec un vrai modèle
    if not os.environ.get("OPENAI_API_KEY"):
        print("ATTENTION: La variable d'environnement OPENAI_API_KEY n'est pas définie.")
        print("Veuillez définir cette variable (export OPENAI_API_KEY=sk-...) avant d'exécuter.")

    agent = Agent(
        model=OpenAIChat(id="gpt-4o-mini"),
        tools=[get_current_time],
        instructions="Tu es un assistant simple et concis. Si on te demande l'heure, utilise ton outil.",
    )
    node = MeshNode(agent_id="chat-agent-1", name="Agent de chat AG-UI", agent=agent)
    print("Démarrage de l'agent de chat. En attente de messages...")
    await node.connect()

if __name__ == "__main__":
    asyncio.run(main())
