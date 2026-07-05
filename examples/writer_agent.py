import os
import asyncio
from agno.agent import Agent
from agno.models.groq import Groq
from agentmesh_sdk import MeshNode
from agentmesh_sdk.a2a import delegate_task
from dotenv import load_dotenv

SERVER_URL = "http://localhost:8000"

def ask_researcher(question: str) -> str:
    """Pose une question factuelle à l'agent chercheur et retourne sa réponse."""
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        loop = None
        
    if loop and loop.is_running():
        # Fallback thread si on est dejà dans une event loop
        import concurrent.futures
        with concurrent.futures.ThreadPoolExecutor() as pool:
            future = pool.submit(
                asyncio.run,
                delegate_task(
                    server_url=SERVER_URL,
                    from_agent_id="agent-writer-1",
                    to_agent_id="agent-researcher-1",
                    input_text=question,
                )
            )
            return future.result()
    else:
        return asyncio.run(delegate_task(
            server_url=SERVER_URL,
            from_agent_id="agent-writer-1",
            to_agent_id="agent-researcher-1",
            input_text=question,
        ))

async def main():
    load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))
    
    if not os.environ.get("GROQ_API_KEY"):
        print("ATTENTION: La variable d'environnement GROQ_API_KEY n'est pas définie.")
        print("Veuillez définir cette variable avant d'exécuter.")

    agent = Agent(
        model=Groq(id="llama-3.3-70b-versatile"),
        tools=[ask_researcher],
        instructions=(
            "Tu es un rédacteur. Si tu as besoin d'une information factuelle "
            "que tu ne connais pas avec certitude, utilise l'outil ask_researcher "
            "plutôt que de deviner."
        ),
    )
    node = MeshNode(
        agent_id="agent-writer-1",
        name="Agent Rédacteur",
        agent=agent,
        capabilities=["writing"],
    )
    print("Démarrage de l'Agent Rédacteur. En attente de questions...")
    await node.connect()

if __name__ == "__main__":
    asyncio.run(main())
