# AgentMesh

AgentMesh est un gestionnaire de flotte d'agents IA auto-hébergé.

## Démarrage rapide

1. Configuration de l'environnement :
   ```bash
   uv sync
   ```

2. Démarrage du serveur :
   ```bash
   uv run uvicorn agentmesh_server.main:app --reload
   ```

3. Lancement d'un agent de démonstration :
   ```bash
   uv run python examples/simple_agent.py
   ```
