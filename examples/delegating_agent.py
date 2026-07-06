import os
import asyncio
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.groq import Groq
from agentmesh_sdk import MeshNode
from agentmesh_sdk.a2a import delegate_task

# On charge les variables d'environnement (ex: GROQ_API_KEY)
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

# Définition de l'ID de notre agent et du serveur
MY_AGENT_ID = "agent-manager-1"
SERVER_URL = "http://localhost:8000"

async def ask_researcher(question: str) -> str:
    """
    Outil utilisé par le Manager pour déléguer une question complexe à l'Agent Chercheur.
    
    Args:
        question (str): La question ou la recherche à déléguer.
        
    Returns:
        str: La réponse de l'Agent Chercheur.
    """
    print(f"\n[Manager] Delegation en cours vers 'agent-researcher-1' : '{question}'...")
    try:
        # On utilise la fonction A2A du SDK
        result = await delegate_task(
            server_url=SERVER_URL,
            from_agent_id=MY_AGENT_ID,
            to_agent_id="agent-researcher-1",
            input_text=question,
            timeout=120.0  # On laisse 2 minutes au chercheur pour répondre
        )
        print("[Manager] Reponse recue du Chercheur.")
        return result
    except Exception as e:
        print(f"[Manager] Echec de la delegation : {e}")
        return f"Désolé, je n'ai pas pu contacter le chercheur. Erreur: {e}"

# Encapsulation synchrone de l'outil pour Agno (qui attend souvent des fonctions synchrones par défaut)
def ask_researcher_sync(question: str) -> str:
    """
    Outil utilisé par le Manager pour déléguer une question complexe à l'Agent Chercheur.
    
    Args:
        question (str): La question ou la recherche à déléguer.
        
    Returns:
        str: La réponse de l'Agent Chercheur.
    """
    return asyncio.run(ask_researcher(question))

async def main():
    if not os.environ.get("GROQ_API_KEY"):
        print("ATTENTION: La variable d'environnement GROQ_API_KEY n'est pas définie.")

    # 1. Configuration de l'agent Manager
    # Il a accès à l'outil `ask_researcher_sync` pour contacter l'autre agent.
    agent = Agent(
        model=Groq(id="llama-3.3-70b-versatile"),
        instructions=(
            "Tu es un agent Manager de haut niveau. "
            "Tu réponds aux questions générales toi-même. "
            "Cependant, si on te pose une question complexe nécessitant une recherche précise "
            "ou des données factuelles, tu DOIS utiliser l'outil `ask_researcher_sync` "
            "pour déléguer la recherche à l'Agent Chercheur."
        ),
        tools=[ask_researcher_sync],
    )

    # 2. Création du MeshNode
    node = MeshNode(
        agent_id=MY_AGENT_ID,
        name="Agent Manager (A2A)",
        agent=agent,
        capabilities=["management", "delegation"],
        status="shared",  # Peut être contacté par d'autres
    )

    print(f"Démarrage de l'{node.name} ({node.agent_id}).")
    print("Vous pouvez lui parler via le Dashboard AgentMesh.")
    print("Essayez de lui demander : 'Demande au chercheur quelle est la plus longue route en Algérie.'")
    
    # 3. Connexion au serveur
    await node.connect()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Arrêt de l'agent.")
