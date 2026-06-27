import asyncio
import logging
from agentmesh_sdk import MeshNode

logging.basicConfig(level=logging.INFO)


async def main():
    node = MeshNode(
        server_url="http://localhost:8000",
        agent_id="agent-demo-1",
        name="Agent de démonstration",
    )
    await node.connect()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Agent arrêté.")
