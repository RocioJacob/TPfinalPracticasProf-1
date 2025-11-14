from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker
from typing import Generator
import os

# Usar SQLite para desarrollo local
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./veterinary.db")

# Crear engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)

# Crear SessionLocal
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base para modelos
Base = declarative_base()


def get_db() -> Generator:
    """Dependency para obtener sesión de base de datos."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Inicializar base de datos creando todas las tablas."""
    try:
        Base.metadata.create_all(bind=engine)
    except Exception as e:
        print(f"Advertencia: Error al inicializar BD: {e}")

