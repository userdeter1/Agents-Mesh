import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from agentmesh_server.db import session as db_session
from agentmesh_server.db.models import Base
from agentmesh_server.api.agents import router as agents_router
from agentmesh_server.api.chat import router as chat_router
from agentmesh_server.api.health import router as health_router
from agentmesh_server.api.a2a import router as a2a_router
from agentmesh_server.registry.heartbeat import heartbeat_checker_task
from agentmesh_server.a2a.task_store import TaskStore
from agentmesh_server.config import settings

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.task_store = TaskStore()
    # Initialisation de la base de données
    Base.metadata.create_all(bind=db_session.engine)

    # Démarrage de la tâche de vérification du heartbeat
    task = asyncio.create_task(heartbeat_checker_task())

    yield

    # Annulation de la tâche à l'arrêt
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass


app = FastAPI(
    title="AgentMesh Server",
    description="Gestionnaire de flotte d'agents IA",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS configuré
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.cors_allowed_origins.split(",") if origin.strip()],
    allow_credentials=False,  # Mis à False car pas d'auth/cookies dans ce MVP
    allow_methods=["*"],
    allow_headers=["*"],
)

for r in [agents_router, chat_router, health_router, a2a_router]:
    app.include_router(r)
