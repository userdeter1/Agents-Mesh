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

4. Lancement d'un second agent en parallèle (pour observer le comportement multi-agents du registre) :
   ```bash
   uv run python examples/second_agent.py
   ```

## Lancer avec Docker

Si vous préférez ne pas installer Python et `uv` localement, vous pouvez lancer le serveur avec Docker :

1. Démarrez le serveur en arrière-plan :
   ```bash
   docker-compose up --build -d
   ```

2. Vérifiez que le serveur fonctionne :
   ```bash
   curl http://localhost:8000/agents
   ```

3. (Optionnel) Lancez un agent local pour s'y connecter :
   ```bash
   uv run python examples/simple_agent.py
   ```
