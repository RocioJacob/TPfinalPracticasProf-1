# 🏥 Veterinary API

API minimalista para gestión de veterinaria desarrollada con FastAPI, SQLAlchemy, Docker y GitHub Actions.

## 📋 Contenido

- [Características](#características)
- [Requisitos Previos](#requisitos-previos)
- [Instalación](#instalación)
- [Ejecución](#ejecución)
- [Endpoints](#endpoints)
- [Testing](#testing)
- [Estructura del Proyecto](#estructura-del-proyecto)
- [Errores Comunes](#errores-comunes)

## ✨ Características

✅ **API RESTful completa** con FastAPI
✅ **2+ endpoints funcionales** (GET, POST)
✅ **Validación de datos** con Pydantic
✅ **Base de datos** con SQLAlchemy (SQLite/PostgreSQL)
✅ **Docker containerizado** con multi-stage build optimizado
✅ **docker-compose** con API y BD integradas
✅ **Tests automáticos** con pytest
✅ **CI/CD** con GitHub Actions
✅ **Documentación Swagger** automática
✅ **Manejo de errores** con formato JSON estándar
✅ **Health Check** integrado

## 🔧 Requisitos Previos

### Opción 1: Ejecución Local
- Python 3.11+
- pip

### Opción 2: Con Docker (Recomendado)
- Docker
- Docker Compose

## 💻 Instalación

### Opción 1: Instalación Local

```bash
# Clonar o descargar el proyecto
cd TPfinalRocioJacob

# Crear entorno virtual
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt
```

### Opción 2: Con Docker (Recomendado)

```bash
# Solo asegurarse de tener Docker y Docker Compose instalados
docker --version
docker-compose --version
```

## 🚀 Ejecución

### Opción 1: Ejecución Local

```bash
# Activar entorno virtual
source venv/bin/activate  # En Windows: venv\Scripts\activate

# Iniciar la API
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

La API estará disponible en: `http://localhost:8000`

### Opción 2: Con Docker Compose (Recomendado)

```bash
# Construir y levantar los servicios
docker-compose up --build

# En segundo plano:
docker-compose up -d --build

# Ver logs
docker-compose logs -f api
```

La API estará disponible en: `http://localhost:8000`

## 📚 Endpoints

### 1. Health Check
```http
GET /health
```
**Descripción**: Verifica que la API esté operativa.

**Respuesta (200)**:
```json
{
  "status": "healthy",
  "message": "API de veterinaria operativa"
}
```

### 2. Crear Propietario
```http
POST /owners
Content-Type: application/json

{
  "name": "Juan García",
  "email": "juan@example.com",
  "phone": "+34 912 345 678"
}
```

**Validaciones**:
- `name`: 1-100 caracteres, requerido
- `email`: formato válido, único, requerido
- `phone`: 7-20 caracteres, requerido

**Respuesta (201)**:
```json
{
  "id": 1,
  "name": "Juan García",
  "email": "juan@example.com",
  "phone": "+34 912 345 678",
  "created_at": "2024-11-14T10:30:00"
}
```

**Errores**:
- `422`: Validación fallida (campos faltantes o inválidos)
- `409`: Email duplicado

### 3. Obtener Propietario
```http
GET /owners/{owner_id}
```

**Respuesta (200)**:
```json
{
  "id": 1,
  "name": "Juan García",
  "email": "juan@example.com",
  "phone": "+34 912 345 678",
  "created_at": "2024-11-14T10:30:00"
}
```

**Errores**:
- `404`: Propietario no encontrado

### 4. Crear Mascota
```http
POST /pets
Content-Type: application/json

{
  "name": "Bobbie",
  "species": "perro",
  "breed": "Labrador",
  "age": 3,
  "owner_id": 1
}
```

**Validaciones**:
- `name`: 1-100 caracteres, requerido
- `species`: 1-50 caracteres, requerido
- `breed`: 1-100 caracteres, requerido
- `age`: 0-150, requerido
- `owner_id`: debe existir, requerido

**Respuesta (201)**:
```json
{
  "id": 1,
  "name": "Bobbie",
  "species": "perro",
  "breed": "Labrador",
  "age": 3,
  "owner_id": 1,
  "created_at": "2024-11-14T10:35:00"
}
```

**Errores**:
- `422`: Validación fallida
- `404`: Propietario no encontrado

### 5. Listar Mascotas
```http
GET /pets
```

**Respuesta (200)**:
```json
[
  {
    "id": 1,
    "name": "Bobbie",
    "species": "perro",
    "breed": "Labrador",
    "age": 3,
    "owner_id": 1,
    "created_at": "2024-11-14T10:35:00",
    "owner": {
      "id": 1,
      "name": "Juan García",
      "email": "juan@example.com",
      "phone": "+34 912 345 678",
      "created_at": "2024-11-14T10:30:00"
    }
  }
]
```

### 6. Obtener Mascota
```http
GET /pets/{pet_id}
```

**Respuesta (200)**:
```json
{
  "id": 1,
  "name": "Bobbie",
  "species": "perro",
  "breed": "Labrador",
  "age": 3,
  "owner_id": 1,
  "created_at": "2024-11-14T10:35:00",
  "owner": {
    "id": 1,
    "name": "Juan García",
    "email": "juan@example.com",
    "phone": "+34 912 345 678",
    "created_at": "2024-11-14T10:30:00"
  }
}
```

**Errores**:
- `404`: Mascota no encontrada

### 📖 Documentación Interactiva

La API incluye documentación automática con Swagger UI:

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## 🧪 Testing

### Ejecutar Tests Localmente

```bash
# Activar entorno virtual
source venv/bin/activate  # En Windows: venv\Scripts\activate

# Instalar dependencias de testing
pip install -r requirements.txt

# Ejecutar todos los tests
pytest -v

# Ejecutar tests con cobertura
pytest --cov=app tests/

# Ejecutar un archivo específico
pytest tests/test_items.py -v

# Ejecutar un test específico
pytest tests/test_items.py::test_health_check -v
```

### Ejecutar Tests en Docker

```bash
# Construir imagen de testing
docker-compose build

# Ejecutar tests
docker-compose exec api pytest -v

# Tests con cobertura
docker-compose exec api pytest --cov=app tests/
```

### Tests Disponibles

✅ `test_health_check` - Verifica endpoint de health
✅ `test_create_owner_success` - Creación exitosa de propietario
✅ `test_create_owner_duplicate_email` - Prevención de emails duplicados
✅ `test_create_owner_missing_fields` - Validación de campos requeridos
✅ `test_create_owner_invalid_phone` - Validación de formato de teléfono
✅ `test_get_owner_success` - Obtención de propietario
✅ `test_get_owner_not_found` - Error cuando propietario no existe
✅ `test_create_pet_success` - Creación exitosa de mascota
✅ `test_create_pet_invalid_age` - Validación de edad
✅ `test_create_pet_nonexistent_owner` - Error con propietario inexistente
✅ `test_create_pet_missing_fields` - Validación de campos requeridos
✅ `test_list_pets_empty` - Listar sin mascotas
✅ `test_list_pets_with_owner` - Listar con propietarios
✅ `test_get_pet_success` - Obtención de mascota
✅ `test_get_pet_not_found` - Error cuando mascota no existe

## 📁 Estructura del Proyecto

```
TPfinalRocioJacob/
├── app/
│   ├── __init__.py
│   ├── main.py              # Endpoints y aplicación FastAPI
│   ├── models.py            # Modelos SQLAlchemy y Pydantic
│   └── db.py                # Configuración de base de datos
├── tests/
│   ├── __init__.py
│   ├── test_health.py       # Tests del health check
│   └── test_items.py        # Tests de endpoints
├── Dockerfile               # Multi-stage build optimizado
├── docker-compose.yml       # Orquestación de servicios
├── .dockerignore            # Archivos a excluir de imagen
├── .env.example             # Ejemplo de variables de entorno
├── requirements.txt         # Dependencias Python
├── .github/
│   └── workflows/
│       └── ci.yml           # GitHub Actions CI/CD
└── README.md                # Este archivo
```

## 🔌 Variables de Entorno

Crear archivo `.env` basándose en `.env.example`:

```bash
cp .env.example .env
```

**Contenido de `.env`**:
```env
# Base de datos
DATABASE_URL=sqlite:///./veterinary.db
# O para PostgreSQL: postgresql://user:password@db:5432/veterinary

# PostgreSQL (opcional)
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=veterinary

# Logging
LOG_LEVEL=INFO
```

## 🐳 Docker

### Construir imagen
```bash
docker build -t veterinary-api:latest .
```

### Ejecutar contenedor
```bash
docker run -p 8000:8000 veterinary-api:latest
```

### Con variables de entorno
```bash
docker run -p 8000:8000 -e DATABASE_URL=sqlite:///./veterinary.db veterinary-api:latest
```

## 🔄 CI/CD con GitHub Actions

El proyecto incluye un workflow automático de GitHub Actions que:

1. ✅ Ejecuta tests automáticamente en cada push
2. ✅ Valida que todos los tests pasen
3. ✅ Construye la imagen Docker
4. ✅ Verifica la calidad del código

**Ver estado de CI/CD**: Ir a `Actions` en el repositorio GitHub

## 🚨 Errores Comunes

### Error: "Port 8000 is already in use"
```bash
# Solución 1: Usar otro puerto
docker run -p 8001:8000 veterinary-api:latest

# Solución 2: Liberar el puerto
lsof -i :8000
kill -9 <PID>

# Solución 3: Con docker-compose
docker-compose down
```

### Error: "Cannot connect to Docker daemon"
```bash
# Asegurarse de que Docker está corriendo
sudo systemctl start docker  # Linux

# O iniciar Docker Desktop (macOS, Windows)
```

### Error: "ModuleNotFoundError: No module named 'fastapi'"
```bash
# Solución: Instalar dependencias
pip install -r requirements.txt

# O con Poetry
poetry install
```

### Error: "sqlalchemy.exc.ArgumentError: Could not determine SQLAlchemy version"
```bash
# Solución: Reinstalar
pip uninstall sqlalchemy -y
pip install SQLAlchemy==2.0.23
```

## 📊 Ejemplo de Uso Completo

```bash
# 1. Levantar API
docker-compose up --build

# 2. En otra terminal, crear propietario
curl -X POST http://localhost:8000/owners \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Juan García",
    "email": "juan@example.com",
    "phone": "+34 912 345 678"
  }'

# Respuesta:
# {
#   "id": 1,
#   "name": "Juan García",
#   "email": "juan@example.com",
#   "phone": "+34 912 345 678",
#   "created_at": "2024-11-14T10:30:00"
# }

# 3. Crear mascota
curl -X POST http://localhost:8000/pets \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Bobbie",
    "species": "perro",
    "breed": "Labrador",
    "age": 3,
    "owner_id": 1
  }'

# 4. Obtener listado de mascotas
curl http://localhost:8000/pets | jq

# 5. Verificar health
curl http://localhost:8000/health | jq

# 6. Ver documentación interactiva
# Abrir: http://localhost:8000/docs
```

## 🔐 Seguridad

- ✅ Usuario no-root en contenedor Docker
- ✅ Validación de entrada con Pydantic
- ✅ SQLAlchemy ORM previene SQL injection
- ✅ CORS configurado por defecto
- ✅ Health checks integrados
- ✅ Logging de operaciones

## 📝 Licencia

Proyecto de práctica profesionalizante - ITS

## 👨‍💻 Autor

Rocío Jacob

## 📞 Soporte

Para problemas o dudas:
1. Revisar la sección de "Errores Comunes"
2. Consultar la documentación en `/docs`
3. Revisar los logs: `docker-compose logs -f api`

---

**Última actualización**: 14 de noviembre de 2024
