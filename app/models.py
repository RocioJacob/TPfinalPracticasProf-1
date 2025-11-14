from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from app.db import Base


# ============ SQLAlchemy Models ============

class Owner(Base):
    """Modelo SQLAlchemy para propietarios."""
    __tablename__ = "owners"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False, index=True)
    phone = Column(String, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    pets = relationship("Pet", back_populates="owner", cascade="all, delete-orphan")


class Pet(Base):
    """Modelo SQLAlchemy para mascotas."""
    __tablename__ = "pets"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    species = Column(String, nullable=False)  # perro, gato, etc.
    breed = Column(String, nullable=False)
    age = Column(Integer, nullable=False)
    owner_id = Column(Integer, ForeignKey("owners.id"), nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    owner = relationship("Owner", back_populates="pets")


# ============ Pydantic Schemas ============

class OwnerBase(BaseModel):
    """Schema base para propietarios."""
    name: str = Field(..., min_length=1, max_length=100, description="Nombre del propietario")
    email: str = Field(..., description="Email único del propietario")
    phone: str = Field(..., min_length=7, max_length=20, description="Teléfono de contacto")


class OwnerCreate(OwnerBase):
    """Schema para crear propietario."""
    pass


class OwnerResponse(OwnerBase):
    """Schema para respuesta de propietario."""
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PetBase(BaseModel):
    """Schema base para mascotas."""
    name: str = Field(..., min_length=1, max_length=100, description="Nombre de la mascota")
    species: str = Field(..., min_length=1, max_length=50, description="Especie (perro, gato, etc.)")
    breed: str = Field(..., min_length=1, max_length=100, description="Raza de la mascota")
    age: int = Field(..., ge=0, le=150, description="Edad en años")


class PetCreate(PetBase):
    """Schema para crear mascota."""
    owner_id: int = Field(..., description="ID del propietario")


class PetResponse(PetBase):
    """Schema para respuesta de mascota."""
    id: int
    owner_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PetWithOwner(PetResponse):
    """Schema de mascota con información del propietario."""
    owner: OwnerResponse


class HealthResponse(BaseModel):
    """Schema para respuesta de health check."""
    status: str = Field(..., description="Estado del servicio")
    message: str = Field(..., description="Mensaje descriptivo")


class ErrorResponse(BaseModel):
    """Schema estándar para errores."""
    error: str = Field(..., description="Código de error")
    message: str = Field(..., description="Descripción del error")
    status_code: int = Field(..., description="Código HTTP de estado")
