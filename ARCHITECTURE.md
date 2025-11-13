# Arquitectura del Sistema de Traducción de Libros

## 📋 Resumen Ejecutivo

Sistema web asíncrono para traducción de libros (PDF/EPUB) usando LLMs, con capacidad de procesar 10 libros de ~150,000 palabras cada 10 minutos.

**Stack Tecnológico:**
- Backend: FastAPI (Python)
- Queue System: Redis + Python-RQ
- Storage: Sistema de archivos local (migrable a S3)
- Database: PostgreSQL
- LLM: Claude 3.5 Sonnet / GPT-4

---

## 🏗️ Arquitectura General

```
┌──────────────────────────────────────────────────────────────┐
│                        CLIENTE WEB                            │
│                    (React/Vue Frontend)                       │
└────────────────────────┬─────────────────────────────────────┘
                         │ HTTP/REST
                         ▼
┌──────────────────────────────────────────────────────────────┐
│                      API GATEWAY                              │
│                      (FastAPI)                                │
│                                                               │
│  Endpoints:                                                   │
│  • POST   /api/books/upload                                   │
│  • GET    /api/books/{id}/status                              │
│  • GET    /api/books/{id}/download                            │
│  • GET    /api/queue/stats                                    │
└────────────┬─────────────────────┬──────────────────────────┘
             │                     │
             ▼                     ▼
    ┌────────────────┐    ┌──────────────────┐
    │   PostgreSQL   │    │  File Storage    │
    │                │    │                  │
    │  • Metadata    │    │  • Libros orig.  │
    │  • Estado jobs │    │  • Traducidos    │
    │  • Progreso    │    │  • Temp files    │
    └────────────────┘    └──────────────────┘
             │
             ▼
    ┌─────────────────────────────────────────────────────────┐
    │                    REDIS                                 │
    │                                                          │
    │  • Job Queue (python-rq)                                │
    │  • Job Status & Progress                                │
    │  • Translation Cache                                    │
    └────────────┬────────────────────────────────────────────┘
                 │
                 ▼
    ┌─────────────────────────────────────────────────────────┐
    │               WORKER POOL (3-5 Workers)                  │
    │                                                          │
    │  Worker 1  │  Worker 2  │  Worker 3  │  Worker 4  │...  │
    └────────────┴────────────┴────────────┴────────────┴─────┘
                 │
                 ▼
    ┌─────────────────────────────────────────────────────────┐
    │                 LLM API (Claude/OpenAI)                  │
    └─────────────────────────────────────────────────────────┘
```

---

## 📦 Estructura del Monorepo

```
book-translator/
│
├── apps/
│   ├── api/                      # API Gateway (FastAPI)
│   │   ├── routes/
│   │   │   ├── books.py
│   │   │   └── queue.py
│   │   ├── middleware/
│   │   ├── main.py
│   │   └── config.py
│   │
│   ├── chunk_processor/          # Servicio de Chunking
│   │   ├── hierarchical.py       # Detección de capítulos
│   │   ├── paragraph_chunker.py  # Chunking por párrafos
│   │   └── overlap_manager.py    # Manejo de overlaps
│   │
│   └── translator/               # Servicio de Traducción
│       ├── llm_client.py         # Cliente LLM (Claude/GPT)
│       ├── context_builder.py    # Constructor de contexto
│       └── quality_checker.py    # Validaciones básicas
│
├── libs/                         # Librerías compartidas
│   ├── database/
│   │   ├── models.py             # SQLAlchemy models
│   │   ├── repositories.py       # Data access layer
│   │   └── migrations/
│   │
│   ├── queue/
│   │   ├── tasks.py              # Definición de tareas RQ
│   │   ├── job_manager.py        # Gestión de jobs
│   │   └── worker.py             # Worker base
│   │
│   ├── storage/
│   │   ├── file_manager.py       # Gestión de archivos
│   │   └── parsers/
│   │       ├── pdf_parser.py
│   │       └── epub_parser.py
│   │
│   └── utils/
│       ├── token_counter.py      # Conteo de tokens
│       ├── text_cleaner.py       # Limpieza de texto
│       └── validators.py         # Validaciones
│
├── infrastructure/
│   ├── docker-compose.yml        # Redis + PostgreSQL
│   ├── Dockerfile.api
│   ├── Dockerfile.worker
│   └── nginx.conf                # Opcional: reverse proxy
│
├── docs/
│   ├── ARCHITECTURE.md           # Este documento
│   └── IMPLEMENTATION_PLAN.md    # Plan de implementación
│
├── storage/                      # Storage local
│   ├── uploads/
│   ├── processed/
│   └── translations/
│
├── .env.example
├── requirements.txt
└── README.md
```

---

## 🔄 Flujo de Procesamiento

```mermaid
flowchart TD
    A[Usuario sube libro] --> B[API recibe archivo]
    B --> C{Validar formato<br/>PDF/EPUB}
    C -->|Inválido| D[Error 400]
    C -->|Válido| E[Guardar archivo]
    E --> F[Crear registro en DB]
    F --> G[Encolar job en Redis]
    G --> H[Responder con book_id]

    H --> I[Worker toma job]
    I --> J[Extraer texto del libro]
    J --> K[Detectar estructura<br/>capítulos/secciones]

    K --> L{¿Capítulos<br/>detectados?}
    L -->|Sí| M[Chunking por capítulos]
    L -->|No| N[Chunking por párrafos]

    M --> O[Ajustar chunks grandes]
    N --> O

    O --> P[Agregar overlap entre chunks]
    P --> Q[Extraer contexto global<br/>glosario, estilo]

    Q --> R[Iterar chunks]
    R --> S[Construir prompt con contexto]
    S --> T[Llamar LLM API]
    T --> U[Recibir traducción]

    U --> V{¿Último<br/>chunk?}
    V -->|No| W[Actualizar progreso]
    W --> R

    V -->|Sí| X[Ensamblar libro completo]
    X --> Y[Generar archivo final]
    Y --> Z[Actualizar estado: completado]
    Z --> AA[Usuario descarga traducción]

    T -->|Error API| AB[Reintentar 3 veces]
    AB -->|Fallo final| AC[Marcar job como fallido]
```

---

## 🔀 Diagrama de Secuencia - Flujo Completo

```mermaid
sequenceDiagram
    actor User as Usuario
    participant FE as Frontend
    participant API as API Gateway
    participant DB as PostgreSQL
    participant FS as File Storage
    participant Redis as Redis Queue
    participant Worker as Worker
    participant Chunker as Chunk Processor
    participant Trans as Translator
    participant LLM as LLM API

    User->>FE: Sube libro (PDF/EPUB)
    FE->>API: POST /api/books/upload

    API->>FS: Guardar archivo
    FS-->>API: file_path

    API->>DB: Crear registro (book_id, status: queued)
    DB-->>API: book_id

    API->>Redis: Encolar job (book_id, file_path)
    Redis-->>API: job_id

    API-->>FE: 200 OK {book_id, job_id, status: queued}
    FE-->>User: "Tu libro está en cola..."

    Note over Worker,Redis: Worker toma el siguiente job

    Worker->>Redis: Obtener próximo job
    Redis-->>Worker: job data

    Worker->>DB: Actualizar status: processing
    Worker->>FS: Leer archivo
    FS-->>Worker: contenido del libro

    Worker->>Chunker: chunk_book(text)

    Chunker->>Chunker: Detectar capítulos
    Chunker->>Chunker: Dividir por párrafos
    Chunker->>Chunker: Agregar overlap
    Chunker->>Chunker: Extraer glosario

    Chunker-->>Worker: chunks[] + global_context

    Worker->>DB: Actualizar progreso: 10%

    loop Para cada chunk
        Worker->>Trans: translate_chunk(chunk, context)
        Trans->>Trans: Construir prompt con contexto
        Trans->>LLM: Llamada API
        LLM-->>Trans: texto traducido
        Trans-->>Worker: chunk traducido
        Worker->>DB: Actualizar progreso: X%

        opt Usuario consulta estado
            User->>FE: Consultar progreso
            FE->>API: GET /api/books/{id}/status
            API->>DB: Obtener estado
            DB-->>API: {status: processing, progress: X%}
            API-->>FE: Estado actual
            FE-->>User: "Traduciendo... X%"
        end
    end

    Worker->>Worker: Ensamblar libro completo
    Worker->>FS: Guardar traducción
    FS-->>Worker: output_path

    Worker->>DB: Actualizar (status: completed, output_path)
    Worker->>Redis: Marcar job completado

    Note over User,FE: Usuario solicita descarga

    User->>FE: Descargar traducción
    FE->>API: GET /api/books/{id}/download
    API->>DB: Verificar status: completed
    DB-->>API: output_path
    API->>FS: Leer archivo traducido
    FS-->>API: archivo
    API-->>FE: archivo traducido
    FE-->>User: Descarga completa
```

---

## 🔄 Diagrama de Secuencia - Procesamiento de Chunks

```mermaid
sequenceDiagram
    participant Worker
    participant Chunker as Chunk Processor
    participant Trans as Translator
    participant LLM as LLM API
    participant DB as Database

    Worker->>Chunker: process_book(text)

    Note over Chunker: Fase 1: Análisis Estructural
    Chunker->>Chunker: Detectar capítulos<br/>(regex patterns)

    alt Capítulos detectados
        Chunker->>Chunker: Dividir por capítulos
        Note over Chunker: Si cap > max_tokens:<br/>subdividir por párrafos
    else Sin estructura clara
        Chunker->>Chunker: Dividir por párrafos<br/>(respetando \n\n)
    end

    Note over Chunker: Fase 2: Overlap
    Chunker->>Chunker: Agregar últimas 200 palabras<br/>de chunk[i-1] a chunk[i]

    Note over Chunker: Fase 3: Contexto Global
    Chunker->>Chunker: Extraer términos frecuentes<br/>(nombres, lugares)
    Chunker->>Chunker: Analizar estilo<br/>(primeros 3 chunks)

    Chunker-->>Worker: {chunks[], global_context}

    Note over Worker: Fase 4: Traducción Iterativa

    loop Para cada chunk
        Worker->>Trans: translate(chunk, context)

        Trans->>Trans: Construir prompt:<br/>- Global context<br/>- Glosario<br/>- Overlap anterior<br/>- Chunk actual

        Trans->>LLM: POST /v1/messages

        alt Éxito
            LLM-->>Trans: traducción
            Trans-->>Worker: chunk traducido
            Worker->>Worker: Agregar a buffer
            Worker->>DB: progress += 1/total_chunks
        else Error (rate limit / API down)
            LLM-->>Trans: Error 429/500
            Trans->>Trans: Esperar con backoff<br/>(5s, 10s, 20s)
            Trans->>LLM: Reintentar (max 3 veces)

            alt Reintento exitoso
                LLM-->>Trans: traducción
                Trans-->>Worker: chunk traducido
            else Fallo definitivo
                Trans-->>Worker: Error
                Worker->>DB: status = failed
            end
        end
    end

    Worker->>Worker: Ensamblar chunks traducidos
    Worker-->>Worker: Libro completo traducido
```

---

## 📊 Capacidad y Escalabilidad

### Cálculo de Capacidad

**Objetivo:** 10 libros de 150,000 palabras en 10 minutos

```
Libro promedio:
- Palabras: 150,000
- Tokens estimados: 195,000 (factor 1.3x)
- Chunks (2000 tokens c/u): ~98 chunks

Procesamiento:
- 10 libros × 98 chunks = 980 chunks totales
- Tiempo disponible: 10 minutos = 600 segundos
- Tiempo por chunk: ~0.6 segundos

Workers necesarios:
- Tiempo real LLM por chunk: ~5-8 segundos
- Workers necesarios: 8 seg × 980 / 600 seg ≈ 13 workers
- Recomendado con margen: 15-20 workers
```

### Configuración Recomendada

**MVP (1-3 libros simultáneos):**
- Workers: 3-5
- Redis: 1 instancia
- PostgreSQL: 1 instancia
- Storage: 50GB local

**Producción (10 libros/10min):**
- Workers: 15-20
- Redis: 1 instancia (6GB RAM)
- PostgreSQL: 1 instancia (con pool de conexiones)
- Storage: 500GB (o S3)

---

## 🔐 Consideraciones Técnicas

### Manejo de Errores

1. **Errores de LLM API:**
   - Rate limits: Backoff exponencial (5s, 10s, 20s)
   - Timeouts: Reintentar hasta 3 veces
   - Errores 5xx: Cambiar a modelo alternativo (Haiku si falla Sonnet)

2. **Errores de Parsing:**
   - PDF corrupto: Notificar usuario, marcar como fallido
   - EPUB mal formado: Intentar extracción alternativa

3. **Fallo de Workers:**
   - Redis mantiene jobs en cola si worker muere
   - Otro worker retoma el job automáticamente

### Optimizaciones

1. **Caché de Traducciones:**
   - Frases comunes (ej: "Capítulo X", "Fin") en Redis
   - TTL: 24 horas

2. **Batch Processing:**
   - Agrupar chunks pequeños (< 500 tokens) para reducir llamadas API

3. **Priority Queue:**
   - Usuarios premium tienen prioridad
   - Implementable con múltiples colas en Redis

4. **Estimación de Costo:**
   - Calcular costo aproximado antes de procesar
   - Mostrar al usuario: "~$15 USD estimado"

---

## 🎯 Métricas de Éxito

### KPIs Técnicos

- **Throughput:** 10 libros de 150K palabras en 10 minutos
- **Latencia promedio:** < 10 minutos por libro de 150K palabras
- **Tasa de éxito:** > 95% de libros completados sin errores
- **Uptime:** > 99% disponibilidad del sistema

### Calidad de Traducción

- **Consistencia terminológica:** 100% (medible con glosario)
- **Respeto a párrafos:** 100% (no cortar a mitad)
- **Preservación de formato:** 100% (capítulos, secciones)

---

## 🚀 Próximos Pasos

Ver **IMPLEMENTATION_PLAN.md** para el plan de desarrollo por fases.

---

**Última actualización:** 2025-01-12
**Versión:** 1.0
**Estado:** Diseño Aprobado
