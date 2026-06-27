from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

from agentmesh_server.config import settings
from agentmesh_server.db.models import Base

# sqlite in-memory needs StaticPool to share connection across threads if used across requests,
# but for local dev with a file, standard configuration is fine.
# We add connect_args={"check_same_thread": False} for SQLite.
engine_args = {}
if settings.database_url.startswith("sqlite"):
    engine_args["connect_args"] = {"check_same_thread": False}

engine = create_engine(settings.database_url, **engine_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
