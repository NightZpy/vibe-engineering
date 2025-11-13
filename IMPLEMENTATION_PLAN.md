# Plan de Implementación - Sistema de Traducción de Libros

## 📑 Índice

1. [Resumen del Proyecto](#resumen-del-proyecto)
2. [Fases de Implementación](#fases-de-implementación)
3. [Fase 0: Setup Inicial](#fase-0-setup-inicial)
4. [Fase 1: Infraestructura Base](#fase-1-infraestructura-base)
5. [Fase 2: Chunk Processor](#fase-2-chunk-processor)
6. [Fase 3: Sistema de Traducción](#fase-3-sistema-de-traducción)
7. [Fase 4: API y Frontend](#fase-4-api-y-frontend)
8. [Fase 5: Integración y Refinamiento](#fase-5-integración-y-refinamiento)
9. [Consideraciones Técnicas](#consideraciones-técnicas)

---

## Resumen del Proyecto

**Objetivo:** Sistema MVP para traducción de libros (PDF/EPUB) procesando hasta 10 libros de 150K palabras cada 10 minutos.

**Timeline Estimado:** 6-8 semanas
**Stack:** FastAPI + Redis + PostgreSQL + Python-RQ + Claude/GPT

---

## Fases de Implementación

### Distribución de Tiempo

```
Fase 0: Setup Inicial            [▓▓░░░░░░░░] 1 semana
Fase 1: Infraestructura Base     [▓▓▓░░░░░░░] 1.5 semanas
Fase 2: Chunk Processor          [▓▓▓░░░░░░░] 1.5 semanas
Fase 3: Sistema de Traducción    [▓▓░░░░░░░░] 1 semana
Fase 4: API y Frontend           [▓▓░░░░░░░░] 1 semana
Fase 5: Integración              [▓▓░░░░░░░░] 1 semana
                                  ────────────
                                  Total: 7 semanas
```

---

## Fase 0: Setup Inicial

**Duración:** 1 semana
**Objetivo:** Preparar el entorno de desarrollo y estructura del proyecto

### ✅ Tareas

#### Estructura del Proyecto
- [ ] Crear estructura de monorepo
  - [ ] Directorio `/apps` (api, chunk_processor, translator)
  - [ ] Directorio `/libs` (database, queue, storage, utils)
  - [ ] Directorio `/infrastructure` (Docker configs)
  - [ ] Directorio `/docs`
  - [ ] Directorio `/storage` (uploads, processed, translations)

#### Configuración de Entorno
- [ ] Crear `requirements.txt` con dependencias principales
  - [ ] FastAPI + uvicorn
  - [ ] python-rq + redis
  - [ ] SQLAlchemy + psycopg2
  - [ ] PyPDF2 + ebooklib
  - [ ] anthropic (Claude API)
  - [ ] sentence-transformers (opcional)
- [ ] Crear `.env.example` con variables de entorno
  - [ ] DATABASE_URL
  - [ ] REDIS_URL
  - [ ] ANTHROPIC_API_KEY / OPENAI_API_KEY
  - [ ] STORAGE_PATH
  - [ ] MAX_CHUNK_TOKENS
- [ ] Crear `docker-compose.yml` para Redis y PostgreSQL
- [ ] Crear `README.md` con instrucciones de setup

#### Control de Versiones
- [ ] Inicializar repositorio Git
- [ ] Crear `.gitignore` (venv, __pycache__, .env, storage/)
- [ ] Crear primer commit: "Initial project structure"

#### Validación
- [ ] Verificar que `docker-compose up` levanta Redis y PostgreSQL correctamente
- [ ] Crear virtualenv y verificar instalación de dependencias

---

## Fase 1: Infraestructura Base

**Duración:** 1.5 semanas
**Objetivo:** Implementar capa de datos, storage y sistema de colas

### ✅ Tareas

#### Database Layer (`libs/database/`)
- [ ] Crear modelos SQLAlchemy
  - [ ] Modelo `Book` (id, filename, status, progress, created_at, etc.)
  - [ ] Modelo `TranslationJob` (id, book_id, job_id, status, error_message)
  - [ ] Modelo `Chunk` (id, book_id, index, text, translated_text, tokens)
- [ ] Crear archivo de migraciones (Alembic)
  - [ ] Inicializar Alembic
  - [ ] Crear migración inicial con tablas
  - [ ] Script para aplicar migraciones
- [ ] Implementar repositorios (repositories.py)
  - [ ] `BookRepository` (create, get_by_id, update_status, update_progress)
  - [ ] `ChunkRepository` (bulk_create, get_by_book_id, update_translation)
- [ ] Crear funciones de conexión a DB
  - [ ] Session factory
  - [ ] Connection pooling
  - [ ] Health check de DB

#### Storage Layer (`libs/storage/`)
- [ ] Implementar `FileManager` (file_manager.py)
  - [ ] Método `save_upload(file, book_id)` → devuelve path
  - [ ] Método `get_file_path(book_id, type)` → devuelve path
  - [ ] Método `delete_file(file_path)`
  - [ ] Método `list_files(book_id)`
- [ ] Implementar parsers de archivos
  - [ ] `PDFParser` (extract_text_from_pdf)
  - [ ] `EPUBParser` (extract_text_from_epub)
  - [ ] Ambos devuelven texto plano limpio
- [ ] Crear estructura de carpetas en storage/
  - [ ] `/uploads/{book_id}/` para archivos originales
  - [ ] `/processed/{book_id}/` para chunks intermedios
  - [ ] `/translations/{book_id}/` para resultado final

#### Queue System (`libs/queue/`)
- [ ] Configurar conexión a Redis
  - [ ] Clase `RedisConnection` (singleton)
  - [ ] Health check de Redis
- [ ] Implementar `JobManager` (job_manager.py)
  - [ ] Método `enqueue_translation(book_id, file_path, target_lang)`
  - [ ] Método `get_job_status(job_id)`
  - [ ] Método `cancel_job(job_id)`
  - [ ] Método `get_queue_stats()`
- [ ] Crear worker base (`worker.py`)
  - [ ] Configuración de RQ worker
  - [ ] Exception handling
  - [ ] Logging
- [ ] Definir tareas principales (`tasks.py`)
  - [ ] Tarea `process_book_translation(book_id, file_path, target_lang)`
  - [ ] Skeleton con placeholders para chunk y translate

#### Testing Manual - Fase 1
- [ ] **Test 1:** Crear libro en DB y verificar en PostgreSQL
- [ ] **Test 2:** Guardar archivo dummy en storage y recuperarlo
- [ ] **Test 3:** Parsear PDF de prueba y extraer texto
- [ ] **Test 4:** Parsear EPUB de prueba y extraer texto
- [ ] **Test 5:** Encolar job dummy en Redis y verificar en redis-cli
- [ ] **Test 6:** Iniciar worker y procesar job dummy

---

## Fase 2: Chunk Processor

**Duración:** 1.5 semanas
**Objetivo:** Implementar chunking inteligente por capítulos y párrafos

### ✅ Tareas

#### Utilidades de Texto (`libs/utils/`)
- [ ] Implementar `TokenCounter` (token_counter.py)
  - [ ] Método `count_tokens(text)` → int
  - [ ] Método `estimate_from_words(word_count)` → int (factor 1.3x)
  - [ ] Soporte para diferentes modelos (Claude vs GPT)
- [ ] Implementar `TextCleaner` (text_cleaner.py)
  - [ ] Normalizar espacios en blanco
  - [ ] Remover caracteres especiales problemáticos
  - [ ] Preservar estructura de párrafos

#### Detección de Estructura (`apps/chunk_processor/hierarchical.py`)
- [ ] Implementar detector de capítulos
  - [ ] Regex patterns para "Capítulo X", "Chapter X", "Cap. X"
  - [ ] Regex patterns para números romanos (I, II, III, IV, etc.)
  - [ ] Detectar títulos de capítulos (líneas cortas seguidas de salto)
  - [ ] Devolver lista de capítulos con posiciones
- [ ] Implementar detector de secciones/escenas
  - [ ] Detectar separadores (* * *, ---, etc.)
  - [ ] Detectar sub-títulos numerados (1.1, 1.2, etc.)
- [ ] Crear función `detect_book_structure(text)`
  - [ ] Devuelve: {chapters: [], sections: [], has_clear_structure: bool}

#### Chunking por Párrafos (`apps/chunk_processor/paragraph_chunker.py`)
- [ ] Implementar función `split_by_paragraphs(text)`
  - [ ] Dividir por dobles saltos de línea (\n\n)
  - [ ] Preservar párrafos completos
  - [ ] No cortar oraciones a la mitad
- [ ] Implementar función `chunk_by_token_limit(paragraphs, max_tokens)`
  - [ ] Agrupar párrafos hasta alcanzar max_tokens
  - [ ] Si un párrafo > max_tokens, dividir por oraciones
  - [ ] Devolver lista de chunks con metadata

#### Gestión de Overlap (`apps/chunk_processor/overlap_manager.py`)
- [ ] Implementar función `add_overlap_to_chunks(chunks, overlap_size)`
  - [ ] Extraer últimas N palabras del chunk[i-1]
  - [ ] Agregar como campo `previous_context` en chunk[i]
  - [ ] No agregar overlap al primer chunk
- [ ] Implementar función `extract_last_sentences(text, max_words)`
  - [ ] Extraer últimas 2-3 oraciones completas
  - [ ] No exceder max_words

#### Chunker Principal (`apps/chunk_processor/main.py`)
- [ ] Implementar clase `BookChunker`
  - [ ] Constructor con parámetros (max_tokens, overlap_tokens)
  - [ ] Método principal `chunk_book(text, metadata)` que:
    1. Detecta estructura del libro
    2. Si hay capítulos claros → chunking por capítulos
    3. Si no → chunking por párrafos
    4. Ajusta chunks que excedan max_tokens
    5. Agrega overlap entre chunks
    6. Extrae contexto global (glosario, estilo)
    7. Devuelve {chunks: [], global_context: {}, stats: {}}

#### Extracción de Contexto Global
- [ ] Implementar `extract_glossary(chunks, top_n=50)`
  - [ ] Detectar palabras capitalizadas frecuentes (nombres propios)
  - [ ] Detectar términos técnicos recurrentes
  - [ ] Devolver diccionario {término: frecuencia}
- [ ] Implementar `analyze_writing_style(sample_text)`
  - [ ] Detectar persona narrativa (1ra, 3ra)
  - [ ] Detectar tono (formal/informal)
  - [ ] Detectar tiempo verbal predominante
  - [ ] Devolver objeto con características del estilo

#### Testing Manual - Fase 2
- [ ] **Test 1:** Procesar libro con capítulos claros (ej: novela)
  - [ ] Verificar que detecta todos los capítulos
  - [ ] Verificar que chunks respetan límites de capítulos
- [ ] **Test 2:** Procesar libro sin capítulos (ej: ensayo)
  - [ ] Verificar que divide por párrafos correctamente
  - [ ] Verificar que no corta párrafos a la mitad
- [ ] **Test 3:** Procesar libro con capítulos muy largos
  - [ ] Verificar que subdivide capítulos grandes
  - [ ] Verificar que mantiene coherencia
- [ ] **Test 4:** Verificar overlap entre chunks
  - [ ] Chunk[1].previous_context contiene final de chunk[0]
  - [ ] Overlap tiene ~150-200 palabras
- [ ] **Test 5:** Verificar extracción de glosario
  - [ ] Nombres de personajes aparecen en glosario
  - [ ] Términos frecuentes están presentes
- [ ] **Test 6:** Procesar libro de 150K palabras
  - [ ] Medir tiempo de procesamiento (debe ser < 30 segundos)
  - [ ] Verificar cantidad de chunks (~70-100 chunks)

---

## Fase 3: Sistema de Traducción

**Duración:** 1 semana
**Objetivo:** Implementar traducción con LLM y manejo de contexto

### ✅ Tareas

#### Cliente LLM (`apps/translator/llm_client.py`)
- [ ] Implementar clase `ClaudeClient`
  - [ ] Constructor con API key
  - [ ] Método `translate(prompt, max_tokens=4096)`
  - [ ] Método `get_model_info()` → devuelve límites de tokens
  - [ ] Manejo de rate limits con backoff exponencial
  - [ ] Reintentos automáticos (max 3 intentos)
  - [ ] Logging de llamadas y errores
- [ ] Implementar clase `OpenAIClient` (alternativa)
  - [ ] Misma interfaz que ClaudeClient
  - [ ] Para poder cambiar entre proveedores fácilmente
- [ ] Crear factory `get_llm_client(provider='claude')`

#### Constructor de Contexto (`apps/translator/context_builder.py`)
- [ ] Implementar función `build_translation_prompt(chunk, context)`
  - [ ] Incluir idioma destino
  - [ ] Incluir estilo del libro (de global_context)
  - [ ] Incluir glosario de términos clave
  - [ ] Incluir overlap del chunk anterior (previous_context)
  - [ ] Incluir instrucciones específicas:
    * Mantener consistencia terminológica
    * Preservar nombres propios
    * Respetar tono y estilo
    * No agregar/omitir contenido
  - [ ] Incluir el texto del chunk a traducir
  - [ ] Devolver prompt completo formateado
- [ ] Implementar función `extract_chunk_context(chunk, global_context)`
  - [ ] Combinar contexto global con contexto del chunk
  - [ ] Filtrar glosario relevante al chunk actual

#### Calidad y Validación (`apps/translator/quality_checker.py`)
- [ ] Implementar validaciones básicas post-traducción
  - [ ] Verificar que traducción no está vacía
  - [ ] Verificar longitud similar a original (±20%)
  - [ ] Verificar que nombres propios se preservaron
  - [ ] Detectar traducciones incompletas (ej: termina a mitad de frase)
- [ ] Implementar función `validate_translation(original, translated, context)`
  - [ ] Devuelve {is_valid: bool, issues: [], confidence: float}

#### Traductor Principal (`apps/translator/main.py`)
- [ ] Implementar clase `BookTranslator`
  - [ ] Constructor con LLM client y configuración
  - [ ] Método `translate_chunk(chunk, context)` que:
    1. Construye prompt con contexto
    2. Llama a LLM API
    3. Valida traducción
    4. Si falla validación → reintenta con prompt ajustado
    5. Devuelve texto traducido
  - [ ] Método `translate_chunks(chunks, global_context)` que:
    1. Itera sobre chunks
    2. Para cada chunk:
       - Traduce
       - Guarda resultado
       - Actualiza progreso en DB
    3. Devuelve lista de chunks traducidos

#### Ensamblador de Libro (`apps/translator/assembler.py`)
- [ ] Implementar función `assemble_translated_book(chunks, metadata)`
  - [ ] Combinar todos los chunks traducidos en orden
  - [ ] Preservar estructura de capítulos/secciones
  - [ ] Agregar metadata (título, autor, fecha de traducción)
  - [ ] Generar archivo final (TXT o PDF simple)
  - [ ] Devolver path del archivo generado

#### Testing Manual - Fase 3
- [ ] **Test 1:** Traducir chunk simple (1 párrafo)
  - [ ] Verificar que traducción es coherente
  - [ ] Verificar que mantiene el estilo
- [ ] **Test 2:** Traducir chunk con nombres propios
  - [ ] Verificar que nombres NO se traducen
  - [ ] Verificar consistencia con glosario
- [ ] **Test 3:** Traducir secuencia de 5 chunks consecutivos
  - [ ] Verificar continuidad entre chunks
  - [ ] Verificar que overlap ayuda con la coherencia
- [ ] **Test 4:** Simular error de API (desconectar internet)
  - [ ] Verificar reintentos con backoff
  - [ ] Verificar que falla gracefully después de 3 intentos
- [ ] **Test 5:** Traducir capítulo completo (~2000 palabras)
  - [ ] Medir tiempo de traducción
  - [ ] Verificar calidad de traducción (lectura manual)
- [ ] **Test 6:** Ensamblar libro de 10 chunks traducidos
  - [ ] Verificar que archivo final es legible
  - [ ] Verificar estructura preservada

---

## Fase 4: API y Frontend

**Duración:** 1 semana
**Objetivo:** Crear API REST y frontend básico para interactuar con el sistema

### ✅ Tareas

#### API Routes - Books (`apps/api/routes/books.py`)
- [ ] Implementar endpoint `POST /api/books/upload`
  - [ ] Recibe archivo (PDF/EPUB) via multipart/form-data
  - [ ] Recibe parámetros: target_language
  - [ ] Valida formato de archivo
  - [ ] Valida tamaño (< 50MB para MVP)
  - [ ] Guarda archivo en storage
  - [ ] Crea registro en DB
  - [ ] Encola job de traducción
  - [ ] Devuelve: {book_id, job_id, status: "queued"}
- [ ] Implementar endpoint `GET /api/books/{book_id}/status`
  - [ ] Consulta estado en DB
  - [ ] Devuelve: {book_id, status, progress, estimated_time, error}
- [ ] Implementar endpoint `GET /api/books/{book_id}/download`
  - [ ] Verifica que traducción está completada
  - [ ] Devuelve archivo traducido
  - [ ] Content-Type: application/pdf o text/plain
- [ ] Implementar endpoint `GET /api/books`
  - [ ] Lista todos los libros del usuario
  - [ ] Paginación (limit, offset)
  - [ ] Filtros: status, date_range
- [ ] Implementar endpoint `DELETE /api/books/{book_id}`
  - [ ] Marca libro como eliminado
  - [ ] Opcionalmente elimina archivos de storage

#### API Routes - Queue (`apps/api/routes/queue.py`)
- [ ] Implementar endpoint `GET /api/queue/stats`
  - [ ] Devuelve estadísticas de la cola
  - [ ] {queued: N, processing: N, completed: N, failed: N}
- [ ] Implementar endpoint `POST /api/queue/retry/{job_id}`
  - [ ] Re-encola job fallido
  - [ ] Solo si status = failed

#### API Main (`apps/api/main.py`)
- [ ] Configurar FastAPI app
  - [ ] CORS middleware (para frontend)
  - [ ] Exception handlers globales
  - [ ] Health check endpoint `GET /health`
  - [ ] Registro de routers (books, queue)
- [ ] Implementar middleware de logging
  - [ ] Log de requests entrantes
  - [ ] Log de errores
- [ ] Implementar middleware de autenticación (opcional MVP)
  - [ ] API keys básicas si es necesario

#### Frontend Básico (`frontend/`)
- [ ] Crear estructura básica
  - [ ] HTML + CSS + Vanilla JS (o React simple)
  - [ ] Página principal con formulario de upload
- [ ] Implementar vista de upload
  - [ ] Selector de archivo (PDF/EPUB)
  - [ ] Dropdown de idioma destino
  - [ ] Botón "Traducir"
  - [ ] Al enviar → muestra book_id y redirige a status
- [ ] Implementar vista de status
  - [ ] Muestra progreso en tiempo real (polling cada 2s)
  - [ ] Barra de progreso visual
  - [ ] Estimación de tiempo restante
  - [ ] Botón "Descargar" cuando completa
  - [ ] Mensaje de error si falla
- [ ] Implementar vista de historial
  - [ ] Lista de libros traducidos
  - [ ] Estado de cada uno
  - [ ] Botón para descargar o eliminar

#### Docker y Deploy (`infrastructure/`)
- [ ] Crear `Dockerfile.api`
  - [ ] Base image Python 3.11
  - [ ] Instalar dependencias
  - [ ] Exponer puerto 8000
  - [ ] CMD: uvicorn
- [ ] Crear `Dockerfile.worker`
  - [ ] Similar a API
  - [ ] CMD: rq worker
- [ ] Actualizar `docker-compose.yml`
  - [ ] Servicio `api` (puerto 8000)
  - [ ] Servicio `worker` (múltiples replicas: 3)
  - [ ] Servicio `frontend` (nginx simple)
  - [ ] Servicios `redis` y `postgres`
  - [ ] Networks entre servicios
- [ ] Crear script `start.sh`
  - [ ] docker-compose up
  - [ ] Aplicar migraciones de DB
  - [ ] Health checks

#### Testing Manual - Fase 4
- [ ] **Test 1:** Upload de libro via Postman/curl
  - [ ] Verificar respuesta 200 con book_id
  - [ ] Verificar que archivo se guardó en storage
  - [ ] Verificar registro en DB
- [ ] **Test 2:** Consultar status de libro en proceso
  - [ ] Verificar que progress aumenta gradualmente
  - [ ] Verificar formato de respuesta
- [ ] **Test 3:** Descargar libro traducido
  - [ ] Verificar que devuelve archivo correcto
  - [ ] Verificar Content-Type header
- [ ] **Test 4:** Probar desde frontend
  - [ ] Subir libro desde interfaz web
  - [ ] Ver progreso en tiempo real
  - [ ] Descargar resultado
- [ ] **Test 5:** Probar con múltiples usuarios simultáneos
  - [ ] Subir 3 libros al mismo tiempo
  - [ ] Verificar que queue los procesa correctamente
- [ ] **Test 6:** Levantar sistema completo con Docker
  - [ ] `docker-compose up`
  - [ ] Verificar que todos los servicios están healthy
  - [ ] Probar flujo completo end-to-end

---

## Fase 5: Integración y Refinamiento

**Duración:** 1 semana
**Objetivo:** Integrar todos los componentes y refinar el sistema

### ✅ Tareas

#### Integración de Worker Completo (`libs/queue/tasks.py`)
- [ ] Completar implementación de `process_book_translation()`
  - [ ] Integrar FileManager para leer archivo
  - [ ] Integrar BookChunker para dividir libro
  - [ ] Integrar BookTranslator para traducir chunks
  - [ ] Integrar Assembler para generar archivo final
  - [ ] Manejar excepciones en cada paso
  - [ ] Actualizar progreso en DB en cada etapa
  - [ ] Logging detallado de cada paso

#### Optimizaciones
- [ ] Implementar caché de traducciones comunes en Redis
  - [ ] Cachear frases estándar ("Capítulo X", "Fin", etc.)
  - [ ] TTL: 24 horas
- [ ] Implementar estimación de tiempo
  - [ ] Calcular tiempo estimado basado en cantidad de chunks
  - [ ] Considerar velocidad promedio del LLM API
  - [ ] Actualizar estimación en cada chunk procesado
- [ ] Implementar estimación de costo
  - [ ] Calcular costo aproximado antes de encolar
  - [ ] Mostrar al usuario en frontend
  - [ ] Guardar costo real al finalizar
- [ ] Optimizar queries a DB
  - [ ] Índices en columnas frecuentes (book_id, status)
  - [ ] Usar bulk updates donde sea posible

#### Manejo de Errores Robusto
- [ ] Implementar manejo de errores en worker
  - [ ] Try-catch en cada función principal
  - [ ] Marcar job como failed con mensaje de error claro
  - [ ] Guardar error_message en DB
  - [ ] No bloquear la cola si un job falla
- [ ] Implementar retry logic mejorado
  - [ ] Retry automático para errores temporales (rate limits)
  - [ ] No retry para errores permanentes (archivo corrupto)
  - [ ] Max 3 reintentos con backoff exponencial
- [ ] Implementar timeout global para jobs
  - [ ] Timeout de 2 horas por libro
  - [ ] Si excede → cancelar y marcar como failed

#### Monitoreo y Logs
- [ ] Configurar logging estructurado
  - [ ] Usar `structlog` o similar
  - [ ] Logs en formato JSON
  - [ ] Niveles: DEBUG, INFO, WARNING, ERROR
- [ ] Implementar métricas básicas
  - [ ] Tiempo promedio por chunk
  - [ ] Tasa de éxito/fallo
  - [ ] Cantidad de libros procesados
  - [ ] Costo total de API calls
- [ ] Crear dashboard de monitoreo (opcional)
  - [ ] rq-dashboard para visualizar cola
  - [ ] pgAdmin para inspeccionar DB

#### Documentación
- [ ] Actualizar README.md
  - [ ] Instrucciones de instalación
  - [ ] Cómo levantar el sistema
  - [ ] Cómo ejecutar workers
  - [ ] Variables de entorno requeridas
  - [ ] Ejemplos de uso de API
- [ ] Documentar API con OpenAPI/Swagger
  - [ ] FastAPI genera automáticamente en `/docs`
  - [ ] Revisar y mejorar descripciones
- [ ] Crear guía de troubleshooting
  - [ ] Errores comunes y soluciones
  - [ ] Cómo revisar logs
  - [ ] Cómo reiniciar workers

#### Testing End-to-End
- [ ] **Test E2E 1:** Traducir libro pequeño (10K palabras)
  - [ ] Tiempo total < 2 minutos
  - [ ] Verificar calidad de traducción
- [ ] **Test E2E 2:** Traducir libro mediano (50K palabras)
  - [ ] Tiempo total < 5 minutos
  - [ ] Verificar consistencia terminológica
- [ ] **Test E2E 3:** Traducir libro grande (150K palabras)
  - [ ] Tiempo total < 10 minutos
  - [ ] Verificar que no hay errores
- [ ] **Test E2E 4:** Procesar 3 libros simultáneamente
  - [ ] Verificar que workers los procesan en paralelo
  - [ ] Verificar que todos completan exitosamente
- [ ] **Test E2E 5:** Simular fallo de worker
  - [ ] Matar worker a mitad de procesamiento
  - [ ] Verificar que otro worker retoma el job
- [ ] **Test E2E 6:** Stress test - 10 libros simultáneos
  - [ ] Procesar 10 libros de 150K palabras
  - [ ] Verificar que se completan en ~10-15 minutos
  - [ ] Verificar estabilidad del sistema

#### Refinamientos Finales
- [ ] Revisar y mejorar mensajes de error para usuarios
- [ ] Mejorar UX del frontend (spinners, mensajes claros)
- [ ] Implementar validaciones adicionales (ej: detectar idioma de entrada)
- [ ] Agregar límites de rate (ej: 5 libros por usuario por día)
- [ ] Limpiar código y eliminar TODOs/FIXMEs
- [ ] Code review interno

---

## Consideraciones Técnicas

### Gestión de Recursos

**Redis:**
- Configurar `maxmemory-policy: allkeys-lru`
- Reservar al menos 2GB RAM para MVP
- Monitorear uso de memoria

**PostgreSQL:**
- Connection pool: max 20 conexiones
- Índices en: `books.status`, `books.created_at`, `chunks.book_id`
- Vacuum automático habilitado

**Workers:**
- 1 worker puede procesar ~1 libro de 150K palabras en 8-10 minutos
- Para 10 libros en 10 minutos → mínimo 10 workers
- Recomendado: 12-15 workers con margen

### Variables de Entorno Críticas

```bash
# Base de datos
DATABASE_URL=postgresql://user:password@localhost:5432/book_translator

# Redis
REDIS_URL=redis://localhost:6379/0

# LLM API
ANTHROPIC_API_KEY=sk-ant-...
# o
OPENAI_API_KEY=sk-...

# Configuración
MAX_CHUNK_TOKENS=2000
OVERLAP_TOKENS=200
STORAGE_PATH=/app/storage
MAX_FILE_SIZE_MB=50

# Worker
WORKER_TIMEOUT=7200  # 2 horas
WORKER_MAX_RETRIES=3
```

### Costos Estimados (Claude 3.5 Sonnet)

```
Libro de 150K palabras:
- Tokens de entrada: ~195K tokens
- Tokens de salida: ~195K tokens (traducción)
- Costo por 1M tokens: $3 input, $15 output
- Costo por libro: ~$0.58 + ~$2.92 = $3.50 USD

10 libros: ~$35 USD en API calls
```

### Checklist de Deployment

- [ ] Variables de entorno configuradas en servidor
- [ ] Docker y docker-compose instalados
- [ ] Puertos abiertos: 8000 (API), 5432 (Postgres), 6379 (Redis)
- [ ] SSL/TLS configurado (Nginx reverse proxy)
- [ ] Backups de PostgreSQL configurados
- [ ] Monitoreo configurado (Sentry, DataDog, etc.)
- [ ] Logs centralizados (CloudWatch, LogDNA, etc.)
- [ ] Health checks configurados
- [ ] Documentación de runbooks

---

## Próximas Iteraciones (Post-MVP)

### Fase 6: Mejoras de Calidad (Futuro)
- [ ] Implementar traducción en dos pasadas
  - [ ] Pasada 1: Traducción inicial
  - [ ] Pasada 2: Revisión de consistencia
- [ ] Implementar detección automática de idioma
- [ ] Agregar soporte para más formatos (MOBI, TXT, DOCX)
- [ ] Implementar preview de traducción (primeros 3 capítulos gratis)

### Fase 7: Escalabilidad (Futuro)
- [ ] Migrar storage a S3
- [ ] Implementar CDN para descargas
- [ ] Agregar RabbitMQ para mayor robustez
- [ ] Implementar auto-scaling de workers (Kubernetes)
- [ ] Agregar métricas avanzadas (Prometheus + Grafana)

### Fase 8: Features Adicionales (Futuro)
- [ ] Sistema de usuarios y autenticación
- [ ] Diferentes planes (free, premium)
- [ ] Historial de traducciones
- [ ] Compartir traducciones
- [ ] Edición post-traducción (editor WYSIWYG)
- [ ] Soporte para múltiples idiomas destino

---

**Última actualización:** 2025-01-12
**Versión:** 1.0
**Estado:** Plan Aprobado
