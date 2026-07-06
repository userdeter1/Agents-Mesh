# Contributing to AgentMesh

Thank you for your interest in AgentMesh! This quick guide describes how to set up your environment and participate in development.

## Development Setup

1. **Server & SDK (Python)**
   Install all dependencies, including development tools and extras:
   ```bash
   uv sync --all-packages --extra dev
   ```

2. **Dashboard (Node.js)**
   ```bash
   cd agentmesh-dashboard
   npm install
   ```

## Tests and Linter

Before submitting a PR, ensure that the tests pass and the linter reports no errors:

```bash
# Run tests
uv run pytest agentmesh-server/tests agentmesh-sdk/tests

# Run linter
uv run --with ruff ruff check agentmesh-server/src agentmesh-sdk/src
```

## Adding a New Framework Adapter

If you wish to add support for a new agent framework:
1. Implement the abstract `AgentAdapter` class (defined in `agentmesh_sdk/adapters/base.py`).
2. Declare the optional dependency (extra) in the SDK's `pyproject.toml` file.
3. Add a test in `agentmesh-sdk/tests/adapters/`. Remember to mock framework calls — our tests must pass without installing heavy frameworks locally.

## Database Modifications

AgentMesh does not yet use Alembic for migrations. 
If your PR modifies `agentmesh-server/src/agentmesh_server/db/models.py`:
- Add a note in the `README.md` file ("Database schema evolution" section) to warn users about the change.
- Document the manual SQL migration command (e.g., `ALTER TABLE ...`) to allow updates without data loss.
