import pytest
from unittest.mock import MagicMock

# Evitar que init_db se conecte a SQL Server durante el lifespan de la app de pruebas
import app.database
app.database.init_db = MagicMock()

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.main import app
from app.utils.dependencies import get_db

# Usar SQLite en memoria para que sea rápido y no interfiera con SQL Server local
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session():
    """Crea una base de datos limpia para cada caso de prueba."""
    # Creamos las tablas
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    """Retorna un TestClient de FastAPI que usa la base de datos de prueba."""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    # Reemplazamos la dependencia de base de datos
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    # Limpiamos los overrides después del test
    app.dependency_overrides.clear()
