# 🚀 Latzu Platform
## 100% Data-Driven System con Neo4j

**Version**: 0.2.0 | **Status**: ✅ Production-Ready

> AI escribe en Neo4j → Backend ejecuta → Zero código generado

---

## TL;DR

```bash
# Setup
git clone <repo>
cd latzu_platform
make setup

# Configure
cp env.template env
# Edit env with Neo4j credentials

# Run
make migrate
poetry run python scripts/bootstrap_core_entities.py
make dev

# API ready at http://localhost:8000/docs
```

---

## ¿Qué Es Esto?

Un backend completamente dinámico donde:

1. **AI define schema en Neo4j** (como EntityDef, PropDef)
2. **Backend lo lee y ejecuta** (validaciones, permisos, CRUD)
3. **Frontend lo renderiza** (formularios, tablas dinámicas)

**Zero generación de código**. Solo datos.

### Ejemplo

```cypher
-- AI escribe esto en Neo4j:
CREATE (e:EntityDef {key: 'task', label: 'Task'})
CREATE (e)-[:HAS_PROP]->(:PropDef {key: 'title', type: 'string', required: true})
```

```bash
# API funciona automáticamente:
POST /api/edu_demo/task {"title": "My Task"}  # ✅
POST /api/edu_demo/task {"title": ""}         # ❌ Validation fails
```

---

## Stack

- **Python 3.12** + FastAPI
- **Neo4j 5.x** (Aura cloud)
- **Poetry** para dependencias
- **pytest** - 32 tests pasando

---

## Quick Start

### 1. Install

```bash
make setup
# O manualmente:
poetry install
```

### 2. Configure

```bash
cp env.template env

# Edit env:
NEO4J_URI=neo4j+s://your-instance.neo4j.io
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=your-password
```

### 3. Migrate & Bootstrap

```bash
make migrate                                          # Crea constraints
poetry run python scripts/bootstrap_core_entities.py  # Crea Person, Context, Event
```

### 4. Run

```bash
make dev
# API: http://localhost:8000
# Docs: http://localhost:8000/docs
```

### 5. Test

```bash
# Crear person
curl -X POST http://localhost:8000/api/edu_demo/person \
  -H "Content-Type: application/json" \
  -d '{"key": "alice", "name": "Alice Smith", "email": "alice@example.com"}'

# Obtener person
curl http://localhost:8000/api/edu_demo/person/alice

# Ver schema
curl http://localhost:8000/api/schema/edu_demo/person | jq
```

---

## API Endpoints

### CRUD Genérico

```http
POST   /api/{tenant}/{entity}          # Create
GET    /api/{tenant}/{entity}/{key}    # Read
GET    /api/{tenant}/{entity}          # List
PUT    /api/{tenant}/{entity}/{key}    # Update
DELETE /api/{tenant}/{entity}/{key}    # Delete
```

### Schema

```http
GET /api/schema/{tenant}               # List entities
GET /api/schema/{tenant}/{entity}      # Get entity schema
```

### Relationships

```http
POST   /api/{tenant}/relationships                        # Create link
DELETE /api/{tenant}/relationships                        # Remove link
GET    /api/{tenant}/{entity}/{key}/relationships         # Get relationships
```

---

## Python API

```python
from packages.core.services import (
    get_dynamic_entity_service,
    create_person,
    create_context,
    record_event,
)

# Generic (works for ANY entity)
service = get_dynamic_entity_service()
entity = service.create("edu_demo", "assignment", {"title": "Homework 1"})

# Type-safe helpers (for common entities)
person = create_person("edu_demo", "alice", "Alice Smith", email="alice@example.com")
context = create_context("edu_demo", "math_101", "Math 101", type="course")
event = record_event("edu_demo", "user_login", actor_key="alice")
```

---

## Testing

```bash
make test              # All tests (32)
make test-unit         # Unit tests only
make test-integration  # Integration tests only
make test-coverage     # With HTML coverage report
```

**32 tests** cubriendo:
- CRUD dinámico
- Relaciones
- Validaciones
- Permisos
- Multi-tenancy

---

## Comandos Útiles

```bash
make setup          # Install dependencies
make dev            # Run server (hot-reload)
make migrate        # Run migrations
make checks         # Neo4j health check

make test           # Run tests
make lint           # Run linter
make format         # Format code
make quality        # lint + format + type-check

make clean          # Clean caches
```

---

## Documentación

- **[SYSTEM_GUIDE.md](SYSTEM_GUIDE.md)** ⭐ - Todo lo que necesitas saber
- **[QUICK_REFERENCE.md](QUICK_REFERENCE.md)** - Comandos y APIs
- **[/docs](http://localhost:8000/docs)** - Swagger UI (cuando el servidor esté corriendo)

---

## Casos de Uso

### Sistema Educativo

```python
# AI crea schema
# EntityDef: Course, Assignment, Grade
# Backend: Ya funciona
# Frontend: Renderiza automáticamente
```

### CRM

```python
# AI crea schema
# EntityDef: Company, Contact, Deal
# Backend: Ya funciona
# Frontend: Renderiza automáticamente
```

### Gestión de Proyectos

```python
# AI crea schema
# EntityDef: Project, Task, Comment
# Backend: Ya funciona
# Frontend: Renderiza automáticamente
```

**Pattern**: AI define → Sistema ejecuta → Zero código manual

---

## Arquitectura

```
┌─────────────┐
│   AI Agent  │ (Escribe Cypher)
└──────┬──────┘
       │
       ▼
┌────────────────────────┐
│   Neo4j (Meta-Model)   │
│   • EntityDef          │
│   • PropDef            │
│   • Policy             │
└──────┬─────────────────┘
       │ (Lee schema)
       ▼
┌────────────────────────┐
│   Backend (FastAPI)    │
│   • DynamicEntity      │
│   • Validations        │
│   • Permissions        │
└──────┬─────────────────┘
       │
       ▼
   REST API
```

**Lee más**: [SYSTEM_GUIDE.md](SYSTEM_GUIDE.md)

---

## Roadmap

### ✅ v0.2 (Actual)
- Meta-modelo completo
- CRUD dinámico
- Relaciones dinámicas
- Validaciones dinámicas
- Policy engine
- 32 tests

### 🔄 v0.3 (Next)
- AI agent con LangChain
- Natural language → Cypher
- WhatsApp/Telegram bot

### 📋 v0.4 (Future)
- Frontend React dinámico
- Vector embeddings
- RAG system
- Semantic search

---

## Contributing

1. Fork
2. Create branch
3. Make changes
4. Run `make quality && make test`
5. PR

---

## License

Ver [LICENSE](LICENSE)

---

## Links

- **API Docs**: http://localhost:8000/docs
- **Neo4j Console**: https://console.neo4j.io/
- **System Guide**: [SYSTEM_GUIDE.md](SYSTEM_GUIDE.md)

---

**Latzu Platform v0.2.0** - Where AI defines, and code just works.

*"Wubba lubba dub dub!" - Rick Sanchez*
