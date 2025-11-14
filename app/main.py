from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from pydantic import ValidationError
import logging

from app.db import get_db, init_db
from app.models import (
    Owner, Pet,
    OwnerCreate, OwnerResponse,
    PetCreate, PetResponse, PetWithOwner,
    HealthResponse, ErrorResponse
)

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# ============ Lifespan Handler ============

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manejo del ciclo de vida de la aplicación."""
    # Startup
    try:
        logger.info("Inicializando base de datos...")
        init_db()
        logger.info("Base de datos inicializada correctamente.")
    except Exception as e:
        logger.warning(f"No se pudo inicializar BD automáticamente: {e}")
    yield
    # Shutdown
    logger.info("Cerrando aplicación...")


# Crear aplicación FastAPI
app = FastAPI(
    title="Veterinary API",
    description="API minimalista para gestión de veterinaria",
    version="1.0.0",
    lifespan=lifespan
)


# ============ Exception Handlers ============

@app.exception_handler(ValidationError)
async def validation_exception_handler(request, exc):
    """Manejo de errores de validación."""
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": "VALIDATION_ERROR",
            "message": "Los campos proporcionados no cumplen con los requisitos.",
            "status_code": 422,
            "details": exc.errors()
        }
    )


# ============ Health Endpoint ============

@app.get(
    "/health",
    response_model=HealthResponse,
    tags=["Health"],
    summary="Health Check",
    description="Verifica que la API esté operativa."
)
def health_check() -> HealthResponse:
    """Endpoint para verificar el estado de la API."""
    return HealthResponse(
        status="healthy",
        message="API de veterinaria operativa"
    )


# ============ Owner Endpoints ============

@app.post(
    "/owners",
    response_model=OwnerResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Owners"],
    summary="Crear propietario",
    description="Crea un nuevo propietario en el sistema.",
    responses={
        201: {"description": "Propietario creado exitosamente"},
        422: {"model": ErrorResponse, "description": "Error de validación"}
    }
)
def create_owner(owner: OwnerCreate, db: Session = Depends(get_db)) -> OwnerResponse:
    """Crear un nuevo propietario."""
    try:
        db_owner = Owner(**owner.model_dump())
        db.add(db_owner)
        db.commit()
        db.refresh(db_owner)
        logger.info(f"Propietario creado: {db_owner.id}")
        return db_owner
    except IntegrityError:
        db.rollback()
        logger.error(f"Email duplicado: {owner.email}")
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={
                "error": "DUPLICATE_EMAIL",
                "message": f"El email '{owner.email}' ya está registrado.",
                "status_code": 409
            }
        )
    except Exception as e:
        db.rollback()
        logger.error(f"Error al crear propietario: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "INTERNAL_ERROR",
                "message": "Error interno del servidor.",
                "status_code": 500
            }
        )


@app.get(
    "/owners/{owner_id}",
    response_model=OwnerResponse,
    tags=["Owners"],
    summary="Obtener propietario",
    description="Obtiene los datos de un propietario específico."
)
def get_owner(owner_id: int, db: Session = Depends(get_db)) -> OwnerResponse:
    """Obtener propietario por ID."""
    owner = db.query(Owner).filter(Owner.id == owner_id).first()
    if not owner:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "error": "NOT_FOUND",
                "message": f"Propietario con ID {owner_id} no encontrado.",
                "status_code": 404
            }
        )
    return owner


# ============ Pet Endpoints ============

@app.post(
    "/pets",
    response_model=PetResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Pets"],
    summary="Crear mascota",
    description="Crea una nueva mascota en el sistema.",
    responses={
        201: {"description": "Mascota creada exitosamente"},
        422: {"model": ErrorResponse, "description": "Error de validación"},
        404: {"model": ErrorResponse, "description": "Propietario no encontrado"}
    }
)
def create_pet(pet: PetCreate, db: Session = Depends(get_db)) -> PetResponse:
    """Crear una nueva mascota."""
    # Verificar que el propietario existe
    owner = db.query(Owner).filter(Owner.id == pet.owner_id).first()
    if not owner:
        logger.warning(f"Intento de crear mascota con propietario inexistente: {pet.owner_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "error": "OWNER_NOT_FOUND",
                "message": f"Propietario con ID {pet.owner_id} no encontrado.",
                "status_code": 404
            }
        )

    try:
        db_pet = Pet(**pet.model_dump())
        db.add(db_pet)
        db.commit()
        db.refresh(db_pet)
        logger.info(f"Mascota creada: {db_pet.id}")
        return db_pet
    except Exception as e:
        db.rollback()
        logger.error(f"Error al crear mascota: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "INTERNAL_ERROR",
                "message": "Error interno del servidor.",
                "status_code": 500
            }
        )


@app.get(
    "/pets",
    response_model=list[PetWithOwner],
    tags=["Pets"],
    summary="Listar mascotas",
    description="Obtiene la lista de todas las mascotas con información de propietarios."
)
def list_pets(db: Session = Depends(get_db)) -> list[PetWithOwner]:
    """Obtener lista de todas las mascotas."""
    pets = db.query(Pet).all()
    return pets


@app.get(
    "/pets/{pet_id}",
    response_model=PetWithOwner,
    tags=["Pets"],
    summary="Obtener mascota",
    description="Obtiene los datos de una mascota específica."
)
def get_pet(pet_id: int, db: Session = Depends(get_db)) -> PetWithOwner:
    """Obtener mascota por ID."""
    pet = db.query(Pet).filter(Pet.id == pet_id).first()
    if not pet:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "error": "NOT_FOUND",
                "message": f"Mascota con ID {pet_id} no encontrada.",
                "status_code": 404
            }
        )
    return pet


# ============ Root Endpoint ============

@app.get(
    "/",
    tags=["Root"],
    summary="Información de API",
    description="Retorna información básica sobre la API."
)
def root():
    """Endpoint raíz con información de la API."""
    return {
        "name": "Veterinary API",
        "version": "1.0.0",
        "documentation": "/docs",
        "endpoints": {
            "health": "/health",
            "owners": "/owners",
            "pets": "/pets"
        }
    }
