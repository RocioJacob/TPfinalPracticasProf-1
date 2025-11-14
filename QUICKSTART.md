# 🚀 Quick Start - Veterinary API

## ⚡ Inicio Rápido (2 minutos)

### 1. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 2. Ejecutar tests
```bash
pytest -v tests/
```

**Resultado esperado**: ✅ 19 passed

### 3. Iniciar servidor
```bash
uvicorn app.main:app --reload
```

**URL**: http://localhost:8000

### 4. Acceder a documentación interactiva
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

---

## 🐳 Con Docker

### Opción 1: docker-compose (Recomendado)
```bash
docker-compose up --build
```

### Opción 2: Construir imagen
```bash
docker build -t veterinary-api:latest .
docker run -p 8000:8000 veterinary-api:latest
```

---

## 🧪 Ejemplos de API

### Health Check
```bash
curl http://localhost:8000/health
```

### Crear propietario
```bash
curl -X POST http://localhost:8000/owners \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Juan García",
    "email": "juan@veterinaria.com",
    "phone": "+34 912 345 678"
  }'
```

### Crear mascota
```bash
curl -X POST http://localhost:8000/pets \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Bobbie",
    "species": "perro",
    "breed": "Labrador",
    "age": 3,
    "owner_id": 1
  }'
```

### Listar mascotas
```bash
curl http://localhost:8000/pets | jq
```

---

## 📋 Checklist de Requisitos

- [x] API en FastAPI con 2+ endpoints (GET, POST)
- [x] Dockerfile limpio, optimizado y con .dockerignore
- [x] docker-compose.yml con API y BD
- [x] Variables de entorno (DATABASE_URL)
- [x] Pruebas con pytest (19 tests)
- [x] Validación de campos (422, tipos correctos)
- [x] Contrato de error JSON estándar
- [x] README con instrucciones completas
- [x] GitHub Actions CI/CD
- [x] Documentación clara

---

## 📂 Estructura de archivos

```
app/
  ├── main.py      (6 endpoints + lifespan)
  ├── models.py    (SQLAlchemy + Pydantic)
  ├── db.py        (Configuración BD)
  └── __init__.py

tests/
  ├── test_health.py   (4 tests)
  ├── test_items.py    (15 tests)
  └── __init__.py

Dockerfile          (Multi-stage)
docker-compose.yml
requirements.txt
README.md
DEMO.md
pytest.ini
.env.example
.dockerignore
```

---

## 🔍 Troubleshooting

**Puerto 8000 en uso:**
```bash
uvicorn app.main:app --port 8001
```

**Error de importación:**
```bash
pip install -r requirements.txt --upgrade
```

**Tests fallan:**
```bash
# Limpiar caché
rm -rf .pytest_cache __pycache__ tests/__pycache__
# Ejecutar nuevamente
pytest -v tests/
```

---

**¡Listo para empezar!** 🎉
