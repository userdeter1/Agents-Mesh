import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from agentmesh_server.db.models import Base

@pytest.fixture(scope="session")
def test_engine_and_sessionmaker(tmp_path_factory):
    """
    Crée une base de données SQLite temporaire (fichier réel) pour les tests qui importent l'app.
    """
    db_path = tmp_path_factory.mktemp("db") / "test.db"
    test_url = f"sqlite:///{db_path}"
    
    test_engine = create_engine(test_url, connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=test_engine)
    
    TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    
    yield test_engine, TestSessionLocal
    
    test_engine.dispose()
    if db_path.exists():
        db_path.unlink()

@pytest.fixture(autouse=True)
def isolate_db_session(monkeypatch, test_engine_and_sessionmaker):
    """
    Remplace automatiquement l'engine et la SessionLocal dans agentmesh_server.db.session
    pour tous les tests. Cela empêche TestClient de créer/modifier agentmesh.db.
    """
    test_engine, TestSessionLocal = test_engine_and_sessionmaker
    
    monkeypatch.setattr("agentmesh_server.db.session.engine", test_engine)
    monkeypatch.setattr("agentmesh_server.db.session.SessionLocal", TestSessionLocal)
