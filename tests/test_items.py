import pytest
import os
from pathlib import Path
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Configurar BD de testing ANTES de importar app
TEST_DB_PATH = Path(__file__).parent / "test.db"
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB_PATH}"

# IMPORTANTE: Importar modelos para registrar tablas
from app.models import Owner, Pet
from app.main import app, get_db
from app.db import Base, init_db

# Crear engine de test
SQLALCHEMY_DATABASE_URL = f"sqlite:///{TEST_DB_PATH}"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Crear tablas
Base.metadata.create_all(bind=engine)


def override_get_db():
    """Override para usar BD de test."""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


# Sobreescribir la dependencia
app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


# ============ Cleanup ============

@pytest.fixture(autouse=True)
def cleanup():
    """Limpiar BD entre tests."""
    yield
    # Truncate tables
    try:
        session = TestingSessionLocal()
        for table in Base.metadata.tables.values():
            session.execute(table.delete())
        session.commit()
        session.close()
    except:
        pass


# ============ Health Tests ============

def test_health_check():
    """Test que /health retorna 200 y estado healthy."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["message"] == "API de veterinaria operativa"


# ============ Owner Tests ============

def test_create_owner_success():
    """Test creación exitosa de propietario."""
    owner_data = {
        "name": "Juan García",
        "email": "juan@example.com",
        "phone": "+34 912 345 678"
    }
    response = client.post("/owners", json=owner_data)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == owner_data["name"]
    assert data["email"] == owner_data["email"]
    assert data["phone"] == owner_data["phone"]
    assert "id" in data
    assert "created_at" in data


def test_create_owner_duplicate_email():
    """Test que no permite email duplicado."""
    owner_data = {
        "name": "María Rodríguez",
        "email": "maria@example.com",
        "phone": "+34 912 345 679"
    }
    # Crear primer propietario
    response1 = client.post("/owners", json=owner_data)
    assert response1.status_code == 201

    # Intentar crear con mismo email
    owner_data["name"] = "Otro nombre"
    response2 = client.post("/owners", json=owner_data)
    assert response2.status_code == 409
    assert response2.json()["detail"]["error"] == "DUPLICATE_EMAIL"


def test_create_owner_missing_fields():
    """Test validación de campos requeridos."""
    # Sin email
    response = client.post("/owners", json={
        "name": "Pedro López",
        "phone": "+34 912 345 680"
    })
    assert response.status_code == 422

    # Sin nombre
    response = client.post("/owners", json={
        "email": "pedro@example.com",
        "phone": "+34 912 345 681"
    })
    assert response.status_code == 422

    # Sin teléfono
    response = client.post("/owners", json={
        "name": "Carlos Martín",
        "email": "carlos@example.com"
    })
    assert response.status_code == 422


def test_create_owner_invalid_phone():
    """Test que valida longitud mínima de teléfono."""
    owner_data = {
        "name": "Ana Torres",
        "email": "ana@example.com",
        "phone": "123"  # Muy corto
    }
    response = client.post("/owners", json=owner_data)
    assert response.status_code == 422


def test_get_owner_success():
    """Test obtener propietario existente."""
    # Crear propietario
    owner_data = {
        "name": "Luis Fernández",
        "email": "luis@example.com",
        "phone": "+34 912 345 682"
    }
    response1 = client.post("/owners", json=owner_data)
    owner_id = response1.json()["id"]

    # Obtener propietario
    response2 = client.get(f"/owners/{owner_id}")
    assert response2.status_code == 200
    data = response2.json()
    assert data["name"] == owner_data["name"]
    assert data["email"] == owner_data["email"]


def test_get_owner_not_found():
    """Test obtener propietario inexistente."""
    response = client.get("/owners/9999")
    assert response.status_code == 404
    assert response.json()["detail"]["error"] == "NOT_FOUND"


# ============ Pet Tests ============

@pytest.fixture
def owner_id():
    """Fixture que crea un propietario para tests."""
    owner_data = {
        "name": "Fixture Owner",
        "email": "fixture@example.com",
        "phone": "+34 912 345 683"
    }
    response = client.post("/owners", json=owner_data)
    return response.json()["id"]


def test_create_pet_success(owner_id):
    """Test creación exitosa de mascota."""
    pet_data = {
        "name": "Bobbie",
        "species": "perro",
        "breed": "Labrador",
        "age": 3,
        "owner_id": owner_id
    }
    response = client.post("/pets", json=pet_data)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == pet_data["name"]
    assert data["species"] == pet_data["species"]
    assert data["breed"] == pet_data["breed"]
    assert data["age"] == pet_data["age"]
    assert data["owner_id"] == owner_id
    assert "id" in data
    assert "created_at" in data


def test_create_pet_invalid_age():
    """Test validación de edad de mascota."""
    # Edad negativa
    response = client.post("/pets", json={
        "name": "Fluffy",
        "species": "gato",
        "breed": "Persa",
        "age": -1,
        "owner_id": 1
    })
    assert response.status_code == 422

    # Edad mayor a 150
    response = client.post("/pets", json={
        "name": "Mittens",
        "species": "gato",
        "breed": "Siamés",
        "age": 200,
        "owner_id": 1
    })
    assert response.status_code == 422


def test_create_pet_nonexistent_owner():
    """Test crear mascota con propietario inexistente."""
    pet_data = {
        "name": "Rex",
        "species": "perro",
        "breed": "Pastor Alemán",
        "age": 5,
        "owner_id": 9999
    }
    response = client.post("/pets", json=pet_data)
    assert response.status_code == 404
    assert response.json()["detail"]["error"] == "OWNER_NOT_FOUND"


def test_create_pet_missing_fields(owner_id):
    """Test validación de campos requeridos en mascota."""
    # Sin nombre
    response = client.post("/pets", json={
        "species": "perro",
        "breed": "Bulldog",
        "age": 2,
        "owner_id": owner_id
    })
    assert response.status_code == 422

    # Sin especie
    response = client.post("/pets", json={
        "name": "Bruno",
        "breed": "Bulldog",
        "age": 2,
        "owner_id": owner_id
    })
    assert response.status_code == 422

    # Sin edad
    response = client.post("/pets", json={
        "name": "Bruno",
        "species": "perro",
        "breed": "Bulldog",
        "owner_id": owner_id
    })
    assert response.status_code == 422


def test_list_pets_empty():
    """Test listar mascotas cuando no hay ninguna."""
    response = client.get("/pets")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_list_pets_with_owner(owner_id):
    """Test listar mascotas incluye información del propietario."""
    # Crear mascota
    pet_data = {
        "name": "Max",
        "species": "perro",
        "breed": "Golden Retriever",
        "age": 4,
        "owner_id": owner_id
    }
    client.post("/pets", json=pet_data)

    # Listar mascotas
    response = client.get("/pets")
    assert response.status_code == 200
    data = response.json()
    assert len(data) > 0
    pet = data[0]
    assert "owner" in pet
    assert "id" in pet["owner"]
    assert "name" in pet["owner"]
    assert "email" in pet["owner"]


def test_get_pet_success(owner_id):
    """Test obtener mascota específica."""
    # Crear mascota
    pet_data = {
        "name": "Buddy",
        "species": "perro",
        "breed": "Cocker Spaniel",
        "age": 6,
        "owner_id": owner_id
    }
    response1 = client.post("/pets", json=pet_data)
    pet_id = response1.json()["id"]

    # Obtener mascota
    response2 = client.get(f"/pets/{pet_id}")
    assert response2.status_code == 200
    data = response2.json()
    assert data["name"] == pet_data["name"]
    assert data["species"] == pet_data["species"]
    assert "owner" in data


def test_get_pet_not_found():
    """Test obtener mascota inexistente."""
    response = client.get("/pets/9999")
    assert response.status_code == 404
    assert response.json()["detail"]["error"] == "NOT_FOUND"
