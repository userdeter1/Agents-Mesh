"""
Ce script est destiné à tourner en parallèle de simple_agent.py pour
démontrer que le serveur agentmesh-server peut gérer plusieurs
connexions d'agents simultanément sans interférence.
"""

import asyncio
import logging
from agentmesh_sdk import MeshNode

logging.basicConfig(level=logging.INFO)

async def main():
    node = MeshNode(
        agent_id="agent-demo-2",
        name="Second agent de démonstration",
        # server_url et heartbeat_interval omis volontairement :
        # ils utilisent les valeurs par défaut de agentmesh_sdk/config.py
        # (ou celles définies dans .env si présentes)
    )
    await node.connect()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Second agent arrêté.")
