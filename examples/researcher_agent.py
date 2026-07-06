import os
import asyncio
from agno.agent import Agent
from agno.models.groq import Groq
from agentmesh_sdk import MeshNode
from dotenv import load_dotenv

async def main():
    load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))
    
    if not os.environ.get("GROQ_API_KEY"):
        print("ATTENTION: La variable d'environnement GROQ_API_KEY n'est pas définie.")
        print("Veuillez définir cette variable avant d'exécuter.")

    # Model configuration can fall back to standard env vars like GROQ_API_KEY
    agent = Agent(
        model=Groq(id="llama-3.3-70b-versatile"),
        instructions="Tu es un assistant qui répond à des questions factuelles de manière brève et précise.",
    )
    node = MeshNode(
        agent_id="agent-researcher-1",
        name="Agent Chercheur",
        agent=agent,
        capabilities=["research", "fact_lookup"],
        status="shared",
    )
    print("Démarrage de l'Agent Chercheur. En attente de tâches...")
    await node.connect()

if __name__ == "__main__":
    asyncio.run(main())
