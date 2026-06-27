# AgentMesh - Étape 1 : Fondations

Ce plan détaille l'implémentation de la première étape de l'application `agentmesh` en suivant strictement vos spécifications.

## Clarifications et Choix Techniques

1. **Calcul de `is_online` et Tâche de fond Heartbeat** :
   Comme vous l'avez suggéré, la propriété `is_online` sera purement calculée (ex: `(now() - last_heartbeat_at) <= 30 secondes`) lors de la sérialisation Pydantic (ou via une `@property` SQLAlchemy). De ce fait, **la tâche de fond (`heartbeat.py`) n'a pas besoin de modifier la base de données** pour mettre à jour l'état. Nous pouvons complètement nous en passer pour cette étape 1 afin de simplifier, ou bien la garder uniquement pour "nettoyer" la base ou logger les déconnexions.
   *Décision proposée* : Implémenter `is_online` comme une propriété calculée et omettre la tâche de fond (ou la transformer en simple logger) pour éviter une complexité inutile, comme suggéré dans votre prompt.

2. **Configuration du workspace `uv`** :
   Nous utiliserons un `pyproject.toml` à la racine définissant le workspace, et des `pyproject.toml` séparés pour `agentmesh-server` et `agentmesh-sdk`.

3. **Base de données** :
   Nous utiliserons `sqlite:///./agentmesh.db` par défaut, géré via SQLAlchemy. Le `lifespan` de l'application FastAPI créera les tables au démarrage (`Base.metadata.create_all()`).

## Proposed Changes

### Racine du projet

- [NEW] `README.md`
- [NEW] `LICENSE` (MIT)
- [NEW] `pyproject.toml` (Config workspace uv)
- [NEW] `.env.example`
- [NEW] `.gitignore`

---

### agentmesh-server

Backend FastAPI exposant le registre et les WebSockets.

- [NEW] `agentmesh-server/pyproject.toml`
- [NEW] `agentmesh-server/src/agentmesh_server/__init__.py`
- [NEW] `agentmesh-server/src/agentmesh_server/config.py` (Paramètres, DB URL)
- [NEW] `agentmesh-server/src/agentmesh_server/main.py` (App FastAPI, lifespan, CORS, routeur)

#### Base de données
- [NEW] `agentmesh-server/src/agentmesh_server/db/__init__.py`
- [NEW] `agentmesh-server/src/agentmesh_server/db/models.py` (Modèle `Agent` SQLAlchemy)
- [NEW] `agentmesh-server/src/agentmesh_server/db/session.py` (Engine, sessionmaker, get_db)

#### Registre & Heartbeat
- [NEW] `agentmesh-server/src/agentmesh_server/registry/__init__.py`
- [NEW] `agentmesh-server/src/agentmesh_server/registry/service.py` (`AgentRegistry` class)
- [NEW] `agentmesh-server/src/agentmesh_server/registry/heartbeat.py` (Tâche de fond de vérification - *sera simplifiée voire retirée grâce à is_online calculé*)

#### Transports
- [NEW] `agentmesh-server/src/agentmesh_server/transports/__init__.py`
- [NEW] `agentmesh-server/src/agentmesh_server/transports/base.py` (`AgentTransport` ABC)
- [NEW] `agentmesh-server/src/agentmesh_server/transports/websocket.py` (Implémentation WebSocket, écoute heartbeat)

#### API
- [NEW] `agentmesh-server/src/agentmesh_server/api/__init__.py`
- [NEW] `agentmesh-server/src/agentmesh_server/api/agents.py` (Route `GET /agents` et `WS /agents/{agent_id}/connect`)

#### Tests
- [NEW] `agentmesh-server/tests/test_registry.py`

---

### agentmesh-sdk

SDK pour les agents en Python, gérant la connexion au serveur.

- [NEW] `agentmesh-sdk/pyproject.toml`
- [NEW] `agentmesh-sdk/src/agentmesh_sdk/__init__.py`
- [NEW] `agentmesh-sdk/src/agentmesh_sdk/node.py` (Classe `MeshNode` avec reconnexion)
- [NEW] `agentmesh-sdk/src/agentmesh_sdk/transports/__init__.py`
- [NEW] `agentmesh-sdk/src/agentmesh_sdk/transports/websocket_client.py` (Client WS utilisant la librairie `websockets`)

#### Tests
- [NEW] `agentmesh-sdk/tests/test_node.py`

---

### Exemples

- [NEW] `examples/simple_agent.py` (Script de démonstration)

## Verification Plan

1. Vérifier que la structure de dossiers et fichiers est exactement celle demandée.
2. Lancer `uv run uvicorn agentmesh_server.main:app --reload` (ou équivalent via script uv) dans le serveur et vérifier qu'il démarre sans erreur.
3. Exécuter `curl http://localhost:8000/agents` pour confirmer que la liste vide `[]` est renvoyée.
4. Lancer `uv run python examples/simple_agent.py` et vérifier :
   - L'agent s'enregistre (logs serveur).
   - L'endpoint `/agents` le renvoie avec `is_online: true`.
5. Couper le script agent (Ctrl+C), attendre ~31 secondes, et interroger `/agents` pour voir `is_online: false`.
6. Exécuter `uv run pytest` dans les sous-projets pour confirmer que les tests passent avec `sqlite:///:memory:`.
