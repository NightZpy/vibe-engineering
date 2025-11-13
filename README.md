# Book Translation System

Sistema web asíncrono para traducción de libros (PDF/EPUB) usando LLMs.

## 🚀 Quick Start

### 1. Requisitos Previos

- Python 3.11+
- Docker y Docker Compose
- PostgreSQL 16+ (o usar Docker)
- Redis 7+ (o usar Docker)

### 2. Instalación

```bash
# Clonar repositorio
git clone <repo-url>
cd vibe-engineering

# Crear entorno virtual
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

# Copiar archivo de configuración
cp .env.example .env
# Editar .env con tus API keys y configuración
```

### 3. Iniciar Servicios

```bash
# Iniciar PostgreSQL y Redis con Docker
cd infrastructure
docker-compose up -d

# Verificar que están corriendo
docker-compose ps
```

### 4. Configurar Base de Datos

```bash
# Aplicar migraciones
alembic upgrade head
```

### 5. Iniciar Worker

```bash
# En una terminal separada
python -m libs.queue.worker
```

### 6. Iniciar API (Fase 4)

```bash
# TODO: Implementar en Fase 4
# uvicorn apps.api.main:app --reload
```

## 📁 Estructura del Proyecto

```
vibe-engineering/
├── apps/                      # Aplicaciones
│   ├── api/                   # API Gateway (FastAPI)
│   ├── chunk_processor/       # Servicio de Chunking
│   └── translator/            # Servicio de Traducción
├── libs/                      # Librerías compartidas
│   ├── database/              # Modelos y repositorios
│   ├── queue/                 # Sistema de colas (RQ)
│   ├── storage/               # Gestión de archivos
│   └── utils/                 # Utilidades
├── infrastructure/            # Docker configs
├── storage/                   # Almacenamiento de archivos
│   ├── uploads/
│   ├── processed/
│   └── translations/
├── docs/                      # Documentación
├── requirements.txt           # Dependencias Python
└── README.md                  # Este archivo
```

## 🔧 Configuración

### Variables de Entorno

Edita el archivo `.env` con tu configuración:

```bash
# Database
DATABASE_URL=postgresql://book_translator:password@localhost:5432/book_translator

# Redis
REDIS_URL=redis://localhost:6379/0

# LLM API Keys
ANTHROPIC_API_KEY=sk-ant-...
OPENAI_API_KEY=sk-...

# Storage
STORAGE_PATH=./storage
MAX_FILE_SIZE_MB=50

# Chunking
MAX_CHUNK_TOKENS=2000
OVERLAP_TOKENS=200

# Worker
WORKER_TIMEOUT=7200
WORKER_MAX_RETRIES=3
```

## 🧪 Testing

### Test Manual - Fase 1

```bash
# Test 1: Verificar conexión a PostgreSQL
python -c "from libs.database import db_connection; print('✓ DB OK' if db_connection.health_check() else '✗ DB FAIL')"

# Test 2: Verificar conexión a Redis
python -c "from libs.queue import redis_connection; print('✓ Redis OK' if redis_connection.health_check() else '✗ Redis FAIL')"

# Test 3: Crear libro en DB
python scripts/test_db.py

# Test 4: Parsear PDF
python scripts/test_pdf_parser.py path/to/test.pdf

# Test 5: Parsear EPUB
python scripts/test_epub_parser.py path/to/test.epub

# Test 6: Encolar job
python scripts/test_queue.py
```

## 📚 Documentación

- [Arquitectura](ARCHITECTURE.md) - Diseño del sistema
- [Plan de Implementación](IMPLEMENTATION_PLAN.md) - Plan detallado por fases

## 🛠️ Desarrollo

### Estado Actual: Fase 1 - Infraestructura Base ✅

- [x] Estructura del proyecto
- [x] Database Layer (SQLAlchemy)
- [x] Storage Layer (FileManager + Parsers)
- [x] Queue System (Redis + RQ)
- [x] Worker base
- [ ] Testing manual completo

### Próximas Fases

- **Fase 2**: Chunk Processor (chunking inteligente)
- **Fase 3**: Sistema de Traducción (LLM integration)
- **Fase 4**: API y Frontend
- **Fase 5**: Integración y Refinamiento

## 🤝 Contribuir

Este es un proyecto en desarrollo activo. Ver [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) para detalles.

## 📝 Licencia

TBD

---

**Última actualización**: 2025-01-12
**Versión**: 0.1.0 (Fase 1)
