# AgentMesh

AgentMesh is a self-hosted AI agent fleet manager.

## Getting Started

1. Set up the environment:
   ```bash
   uv sync
   ```

2. Run the server:
   ```bash
   uv run uvicorn agentmesh_server.main:app --reload
   ```

3. Run the example agent:
   ```bash
   uv run python examples/simple_agent.py
   ```
