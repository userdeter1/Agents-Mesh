FROM python:3.12-slim

# Installation de uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Le projet utilise un workspace uv à la racine, on définit le WORKDIR principal ici
WORKDIR /workspace

# Copie des fichiers de configuration du workspace
COPY pyproject.toml uv.lock ./

# Copie du code source du serveur uniquement
COPY agentmesh-server/ ./agentmesh-server/

# Installation des dépendances spécifiquement pour le serveur
RUN uv sync --package agentmesh-server --no-dev

# Exposition du port
EXPOSE 8000

# On se place dans le dossier du serveur pour l'exécution
WORKDIR /workspace/agentmesh-server

# Commande de démarrage
CMD ["uv", "run", "uvicorn", "agentmesh_server.main:app", "--host", "0.0.0.0", "--port", "8000"]
