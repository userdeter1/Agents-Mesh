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

## Lancer le dashboard

1. Démarrer le serveur (voir section précédente)
2. Dans un nouveau terminal :
   ```bash
   cd agentmesh-dashboard
   npm install
   npm run dev
   ```
3. Ouvrir http://localhost:5173 dans le navigateur
4. Connecter un ou plusieurs agents (voir `examples/`) pour les voir apparaître dans le dashboard

## Fonctionnement global

Une fois le serveur, le dashboard et au moins un agent (par exemple `examples/chat_agent.py`) démarrés :
- Le serveur sert de point de relais (hub) en gérant les connexions WebSocket des agents et l'API pour le frontend.
- Les agents s'enregistrent automatiquement auprès du serveur dès leur lancement.
- Le dashboard affiche la liste en temps réel des agents connectés.
- Vous pouvez sélectionner un agent dans la liste et initier une conversation directement via l'interface du dashboard. Le streaming des réponses fonctionnera de façon transparente.

## Lancer avec Docker

Si vous préférez ne pas installer Python et `uv` localement, vous pouvez lancer le serveur avec Docker :

1. Démarrez le serveur en arrière-plan :
   ```bash
   AGENTMESH_CORS_ALLOWED_ORIGINS="http://localhost:3000,https://mon-dashboard-vercel.app" docker-compose up --build -d
   ```

2. Vérifiez que le serveur fonctionne :
   ```bash
   curl http://localhost:8000/agents
   ```

3. (Optionnel) Lancez un agent local pour s'y connecter :
   ```bash
   uv run python examples/simple_agent.py
   ```
