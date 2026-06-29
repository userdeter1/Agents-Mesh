import asyncio
import logging
from agentmesh_sdk import MeshNode

logging.basicConfig(level=logging.INFO)


async def main():
    # server_url et heartbeat_interval peuvent être omis : ils utiliseront alors
    # les valeurs définies dans .env (AGENTMESH_DEFAULT_SERVER_URL, AGENTMESH_DEFAULT_HEARTBEAT_INTERVAL)
    # ou les valeurs par défaut codées dans agentmesh_sdk/config.py
    node = MeshNode(
        agent_id="agent-demo-1",
        name="Agent de démonstration",
        server_url="http://localhost:8000",
    )
    await node.connect()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Agent arrêté.")
