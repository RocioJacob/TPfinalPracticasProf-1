import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Importar modelos ANTES que app para registrar en Base
from app.models import Owner, Pet
from app.main import app, get_db
from app.db import Base

# Usar SQLite en memoria para tests
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)


def override_get_db():
    """Override para usar BD en memoria en tests."""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


class TestHealth:
    """Tests para el endpoint de health."""

    def test_health_check_status_code(self):
        """Test que /health retorna 200."""
        response = client.get("/health")
        assert response.status_code == 200

    def test_health_check_response_format(self):
        """Test que /health retorna formato correcto."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "message" in data

    def test_health_check_status_value(self):
        """Test que status es 'healthy'."""
        response = client.get("/health")
        data = response.json()
        assert data["status"] == "healthy"

    def test_health_check_message_value(self):
        """Test que el mensaje es correcto."""
        response = client.get("/health")
        data = response.json()
        assert data["message"] == "API de veterinaria operativa"
