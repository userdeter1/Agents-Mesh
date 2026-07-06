<div align="center">
  <img src="assets/logo.png" alt="AgentMesh Logo" width="120" />
  <h1>AgentMesh</h1>
  <p><strong>The Self-Hosted AI Agent Fleet Manager</strong></p>

  <!-- Badges -->
  <p>
    <a href="https://python.org"><img src="https://img.shields.io/badge/Python-3.10+-blue.svg?style=flat-square&logo=python&logoColor=white" alt="Python Version"></a>
    <a href="https://fastapi.tiangolo.com"><img src="https://img.shields.io/badge/FastAPI-005571?style=flat-square&logo=fastapi" alt="FastAPI"></a>
    <a href="https://nextjs.org/"><img src="https://img.shields.io/badge/Next.js-black?style=flat-square&logo=next.js&logoColor=white" alt="Next.js"></a>
    <a href="#"><img src="https://img.shields.io/badge/License-MIT-green.svg?style=flat-square" alt="License"></a>
  </p>

  <p>
    <em>A powerful, framework-agnostic hub to orchestrate, monitor, and interact with multiple AI agents in real-time.</em>
  </p>
</div>

<hr />

## Table of Contents

- [Features](#features)
- [Quickstart](#quickstart)
- [Supported Frameworks](#supported-frameworks)
- [Agent States](#agent-states)
- [Configuration (Environment Variables)](#configuration-environment-variables)
- [Dashboard (User Interface)](#dashboard-user-interface)
- [Docker Deployment](#docker-deployment)
- [Architecture](#architecture)
- [Testing & Development](#testing--development)
- [Contributing](#contributing)

---

## Features

- **Framework Agnostic:** Compatible with major frameworks: Agno, LangChain, LangGraph, CrewAI, and AutoGen via an elegant adapter system.
- **Real-Time WebSockets:** Low-latency bidirectional communication. Response streaming and tool calls dispatch instantly to the UI.
- **Agent-to-Agent (A2A):** Built-in discovery registry and task delegation. Let your agents collaborate securely within the Mesh.
- **AGUI (Agentic GUI):** Go beyond text chats. Agents can generate and stream rich interactive UI components directly to the user interface in real-time.
- **Self-Hosted & Private:** Run the server and the UI entirely on your infrastructure. Keep complete control over your agents' code, data, and logs without exposing them to third-party platforms.

---

## Quickstart

### Prerequisites
- **Python 3.10+**
- **[uv](https://github.com/astral-sh/uv)** (Recommended package manager)
- **Node.js 18+** (for the dashboard)

### 1. Installation

Clone the repository and install the main dependencies:
```bash
uv sync
```

### 2. Start the Server

The server centralizes WebSocket connections and exposes the frontend API:
```bash
uv run uvicorn agentmesh_server.main:app --reload
```

### 3. Connect Your First Agent

To add your own agent to the Mesh, simply write a standard Python script with your favorite framework, wrap it with our `MeshNode` SDK, and execute it:

```bash
uv run python my_custom_agent.py
```
*(See the [Integration Example](#integration-example) below for the Python code).*

**Test with Demos:** If you don't have an agent ready, you can start our built-in examples in a new terminal:
```bash
uv run python examples/simple_agent.py
```

### 4. Launch the Interfaces

To monitor and chat with your connected fleet, start the Next.js frontend applications:
```bash
# 1. Dashboard (http://localhost:3000)
cd agentmesh-dashboard && npm install && npm run dev

# 2. Documentation Website (http://localhost:3001)
cd agentmesh-website && npm install && npm run dev
```

> **Pro Tip:** You can skip manual startup and launch the Server, Dashboard, and Website all at once using Docker: `docker-compose up -d --build`

---

## Supported Frameworks

AgentMesh natively integrates with major market frameworks through an extensible adapter system. To enable a framework, install the corresponding extension (`extra`):

| Framework | Installation Command | Notes |
|-----------|-------------------------|-------|
| **Agno** | `uv sync --extra agno` | Full support. |
| **LangChain** | `uv sync --extra langchain` | Full support. |
| **LangGraph** | `uv sync --extra langgraph` | Full support. |
| **CrewAI** | `uv sync --extra crewai` | *Note: Real-time tool calls forwarding is not yet supported.* |
| **AutoGen** | `uv sync --extra autogen` | Full support. |

### Integration Example

```python
import asyncio
from agentmesh_sdk import MeshNode
from agentmesh_sdk.adapters.agno_adapter import AgnoAdapter
from agno.agent import Agent

async def main():
    # 1. Define your business agent
    my_agent = Agent(name="Assistant", description="A smart agent")

    # 2. Wrap it in the adapter
    adapter = AgnoAdapter(my_agent)

    # 3. Connect to the AgentMesh network
    node = MeshNode(
        agent_id="my-agent-1",
        name="Assistant",
        agent=my_agent,
        adapter=adapter,
    )
    await node.connect()

if __name__ == "__main__":
    asyncio.run(main())
```

---

## Agent States

To optimize resources and ensure privacy, each agent has a dynamic lifecycle and status:

- **`shared`**: The agent is public and available to receive tasks via A2A discovery. *(Note: simultaneous conversation with multiple clients for a single `shared` agent is under development).*
- **`private`**: The agent is connected to the server for individual use but hidden from the A2A registry (endpoints `/agents/{id}/card` and `/agents/{id}/tasks` return a 404 error).
- **`sleep`**: The agent automatically goes into sleep mode after 60 seconds of inactivity to save computational resources.

---

## Configuration (Environment Variables)

| Variable | Component | Default Value | Description |
|---|---|---|---|
| `AGENTMESH_DATABASE_URL` | Server | `sqlite:///./agentmesh.db` | Database connection URL (SQLite by default). |
| `AGENTMESH_CORS_ALLOWED_ORIGINS`| Server | `http://localhost:3000` | Allowed origins (CORS) for API access. |
| `AGENTMESH_DEFAULT_SERVER_URL` | SDK | `ws://localhost:8000` | Default URL for agent WebSocket connections. |
| `AGENTMESH_DEFAULT_HEARTBEAT_INTERVAL` | SDK | `10` | Frequency (in seconds) of connection keep-alive pings (heartbeats). |
| `GROQ_API_KEY` | Examples | *None* | Groq API key required to run scripts in the `examples/` folder. |
| `NEXT_PUBLIC_AGENTMESH_SERVER_URL` | Dashboard | `http://localhost:8000` | Server API URL for the web client. |

> **Note:** You can copy the `.env.example` file to `.env` to easily set up your local configuration.

---

## Dashboard (User Interface)

The dashboard provides a monitoring interface for your fleet and allows direct interaction with connected agents.

### Dashboard Overview
![Dashboard Screenshot](assets/dashboard.png)

### Chat & Functionality
![Fonctionnement Screenshot](assets/fonctionnement.png)

```bash
# 1. Navigate to the directory
cd agentmesh-dashboard

# 2. Install dependencies
npm install

# 3. Run in development mode
npm run dev
```
Then access the interface at [http://localhost:3000](http://localhost:3000).

---

## Docker Deployment

For simplified and isolated deployment in production or testing environments:

1. Start the containers in the background:
   ```bash
   AGENTMESH_CORS_ALLOWED_ORIGINS="http://localhost:3000,https://your-domain.com" docker-compose up --build -d
   ```
2. Check the server health via the REST API:
   ```bash
   curl http://localhost:8000/agents
   ```

---

## Architecture

AgentMesh relies on an event-driven architecture via WebSockets, allowing smooth, low-latency bidirectional communication.

```mermaid
graph TD
    Client[Dashboard Next.js] <-->|REST / WebSocket| Server[FastAPI Server]
    Server <-->|SQLite| DB[(Registry & TaskStore)]
    
    subgraph "Agent Fleet (SDKs)"
        Agent1[Agno Agent] <-->|WebSocket A2A| Server
        Agent2[LangChain Agent] <-->|WebSocket A2A| Server
        Agent3[CrewAI Agent] <-->|WebSocket A2A| Server
    end
```

---

## Testing & Development

To run the unit test suite and static code analysis (linter):

```bash
# Set up the complete environment
uv sync --all-packages --extra dev

# Run the test suite
uv run pytest agentmesh-server/tests agentmesh-sdk/tests

# Check code quality (Linter)
uv run --with ruff ruff check agentmesh-server/src agentmesh-sdk/src
```
> **Tip:** Adapter tests use mocks, making it unnecessary to install heavy third-party dependencies locally (e.g., LangChain, CrewAI).

---

## Contributing

Contributions are highly appreciated! To learn more about project standards, check out our [Contributing Guide](./CONTRIBUTING.md).

**Database schema evolution:** AgentMesh does not yet use an automatic migration tool like Alembic. Any modification to `db/models.py` requires manual database updates via `sqlite3` (e.g., `ALTER TABLE...`).

<br>
<p align="center">
  <em>Designed for next-generation multi-agent architectures.</em>
</p>
