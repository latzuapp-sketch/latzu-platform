# 🧠 Latzu Platform - System Guide
> Todo lo que necesitas saber. Zero bullshit. - Rick S.

**Version**: 0.2.0 | **Updated**: 2025-10-05

---

## 📍 Tabla de Contenidos

1. [Concepto Core](#1-concepto-core)
2. [Arquitectura](#2-arquitectura)
3. [Meta-Modelo](#3-meta-modelo)
4. [Sistema Dinámico](#4-sistema-dinámico)
5. [Development](#5-development)
6. [Testing](#6-testing)
7. [AI Integration](#7-ai-integration)
8. [Production](#8-production)

---

## 1. Concepto Core

### El Sistema en 30 Segundos

```
AI escribe schema en Neo4j → Backend lo lee → Todo funciona
```

**No genera código**. Solo datos.

### Cómo Funciona

```python
# 1. AI escribe en Neo4j (solo Cypher, zero código)
CREATE (e:EntityDef {key: 'assignment', label: 'Assignment'})
CREATE (e)-[:HAS_PROP]->(:PropDef {key: 'title', type: 'string', required: true})

# 2. API funciona automáticamente
POST /api/edu_demo/assignment {"title": "Homework 1"}  # ✅ Ya funciona

# 3. Validaciones automáticas
POST /api/edu_demo/assignment {"title": "H"}  # ❌ minLength validation

# 4. Permisos automáticos
POST /api/edu_demo/assignment  # ❌ Solo teachers pueden crear
```

### Por Qué Es Mejor

| Antes (Hardcoded) | Ahora (Data-Driven) |
|-------------------|---------------------|
| Escribir Person.py | Escribir en Neo4j |
| Escribir upsert_person() | Ya existe |
| Escribir tests | Ya cubierto |
| Deploy | Zero deploy |
| **3 días** | **3 minutos** |

---

## 2. Arquitectura

### Stack

- **Backend**: Python 3.12 + FastAPI
- **Database**: Neo4j 5.x (Aura)
- **Validation**: Pydantic (input) + PropDef (schema)
- **Logging**: Structlog (JSON)
- **Testing**: pytest + 32 tests

### Estructura

```
latzu_platform/
├── apps/api/                    # FastAPI routers
│   ├── main.py                 # Entry point
│   └── routers/
│       ├── dynamic.py          # Generic CRUD
│       ├── schema.py           # Meta-model API
│       └── relationships.py    # Relationships API
│
├── packages/core/
│   ├── services/               # Core logic
│   │   ├── dynamic_entity.py        # Generic CRUD
│   │   ├── dynamic_relationship.py  # Generic relationships
│   │   ├── meta_schema.py           # Read schema from Neo4j
│   │   └── policies.py              # Permission engine
│   └── db/                     # Neo4j connection
│
├── packages/graph/
│   └── migrations/             # Cypher scripts
│
└── tests/                      # 32 tests
```

### Dependency Flow

```
Apps → Core Services → Neo4j Driver → Neo4j
```

**Rule**: Solo hacia abajo. Nunca circular.

---

## 3. Meta-Modelo

### Nodos del Meta-Modelo

```cypher
// Define el tenant
(:Tenant {key, name})

// Define tipos de entidades
(:EntityDef {key, label, icon, permissions})

// Define propiedades con validaciones
(:PropDef {key, type, required, validations})

// Define relaciones permitidas (opcional)
(:RelDef {fromEntity, toEntity, type, cardinality})

// Define permisos dinámicos (opcional)
(:Policy {expression, action, scope})
```

### Relaciones

```
(Tenant)-[:DEFINES]->(EntityDef)-[:HAS_PROP]->(PropDef)
                               |-[:POLICY]->(Policy)
        |-[:DEFINES]->(RelDef)
```

### EntityDef Example

```cypher
CREATE (e:EntityDef {
  tenantKey: 'edu_demo',
  key: 'assignment',
  label: 'Assignment',
  icon: '📝',
  permissions: '{"create": ["teacher"], "read": ["student", "teacher"]}'
})
```

### PropDef Example

```cypher
CREATE (p:PropDef {
  tenantKey: 'edu_demo',
  entityKey: 'assignment',
  key: 'title',
  type: 'string',
  required: true,
  validations: '{"minLength": 3, "maxLength": 100}'
})
```

### Tipos Soportados

- `string`, `integer`, `float`, `boolean`
- `date`, `datetime`
- `json` (stored as string)

### Validaciones

```json
{
  "minLength": 3,
  "maxLength": 100,
  "pattern": "^[a-z]+$",
  "enum": ["active", "inactive"],
  "min": 0,
  "max": 100
}
```

---

## 4. Sistema Dinámico

### DynamicEntityService

**El servicio core**. Hace CRUD genérico para CUALQUIER entidad.

```python
from packages.core.services import get_dynamic_entity_service

service = get_dynamic_entity_service()

# Create
entity = service.create(
    tenant_key="edu_demo",
    entity_key="assignment",  # Lee schema desde Neo4j
    data={"title": "Homework 1", "maxScore": 100},
    user_context={"role": "teacher"}
)

# Read
entity = service.get("edu_demo", "assignment", "hw_001")

# List
entities = service.list("edu_demo", "assignment", limit=50)

# Update
updated = service.update("edu_demo", "assignment", "hw_001", {"title": "New Title"})

# Delete
deleted = service.delete("edu_demo", "assignment", "hw_001")
```

### Helpers (Type-Safe)

Para entidades comunes (Person, Context, Event):

```python
from packages.core.services import create_person, create_context, record_event

# Person
person = create_person(
    tenant_key="edu_demo",
    key="alice",
    name="Alice Smith",
    email="alice@example.com"
)

# Context
context = create_context(
    tenant_key="edu_demo",
    key="math_101",
    name="Math 101",
    type="course"
)

# Event
event = record_event(
    tenant_key="edu_demo",
    action="user_login",
    actor_key="alice"
)
```

### DynamicRelationshipService

```python
from packages.core.services import get_dynamic_relationship_service

rel_service = get_dynamic_relationship_service()

# Create link
link = rel_service.create_link(
    tenant_key="edu_demo",
    from_entity_key="person",
    from_key="alice",
    rel_type="HAS_ROLE",
    to_entity_key="context",
    to_key="math_101",
    properties={"role": "teacher"}
)

# Get relationships
rels = rel_service.get_relationships(
    tenant_key="edu_demo",
    entity_key="person",
    key="alice",
    direction="outgoing"  # or "incoming", "both"
)

# Remove link
removed = rel_service.remove_link(
    tenant_key="edu_demo",
    from_entity_key="person",
    from_key="alice",
    rel_type="HAS_ROLE",
    to_entity_key="context",
    to_key="math_101"
)
```

### Policy Engine

```python
# Expression (seguro, sin eval())
"role == 'admin' OR (role == 'teacher' AND context.type == 'course')"

# Se parsea a AST y se evalúa
from packages.core.services import evaluate_policy

allowed = evaluate_policy(expression, context={"role": "teacher", "context": {"type": "course"}})
# True
```

**Operadores soportados**: `==`, `!=`, `<`, `>`, `<=`, `>=`, `AND`, `OR`, `NOT`

---

## 5. Development

### Setup

```bash
# Install
poetry install

# Configure
cp env.template env
# Edit env with your Neo4j credentials

# Migrate
poetry run python scripts/migrate.py

# Bootstrap core entities (Person, Context, Event)
poetry run python scripts/bootstrap_core_entities.py

# Run
poetry run uvicorn apps.api.main:app --reload
# API: http://localhost:8000
# Docs: http://localhost:8000/docs
```

### Makefile Commands

```bash
make setup          # Install todo
make dev            # Run server con hot-reload
make migrate        # Run migrations
make checks         # Neo4j health check

make test           # All tests
make test-unit      # Unit tests only
make test-integration  # Integration tests only

make lint           # Ruff linter
make format         # Black formatter
make quality        # lint + format + type-check

make clean          # Clean caches
```

### Crear Nueva Entidad

#### Opción A: Via Neo4j (AI-friendly)

```cypher
// 1. Create EntityDef
MATCH (t:Tenant {key: 'edu_demo'})
MERGE (t)-[:DEFINES]->(e:EntityDef {
  tenantKey: 'edu_demo',
  key: 'exam'
})
SET e.label = 'Exam',
    e.icon = '📝',
    e.permissions = '{"create": ["teacher"], "read": ["student", "teacher"]}'

// 2. Create PropDefs
WITH e
MERGE (e)-[:HAS_PROP]->(p1:PropDef {
  tenantKey: 'edu_demo',
  entityKey: 'exam',
  key: 'title'
})
SET p1.type = 'string', p1.required = true

WITH e
MERGE (e)-[:HAS_PROP]->(p2:PropDef {
  tenantKey: 'edu_demo',
  entityKey: 'exam',
  key: 'maxScore'
})
SET p2.type = 'integer', p2.validations = '{"min": 0, "max": 100"}'

// 3. ✅ API ya funciona
// POST /api/edu_demo/exam
```

#### Opción B: Via Python

```python
# Para testing o scripts
service = get_dynamic_entity_service()

# Crear directamente
exam = service.create(
    tenant_key="edu_demo",
    entity_key="exam",  # Debe existir EntityDef en Neo4j
    data={"title": "Final Exam", "maxScore": 100}
)
```

---

## 6. Testing

### Run Tests

```bash
# All
make test

# Specific
pytest tests/unit/test_policies.py -v
pytest tests/integration/test_dynamic_system_complete.py::TestHelpers -v

# Coverage
make test-coverage
open htmlcov/index.html
```

### Test Structure

```
tests/
├── unit/                       # 27 tests
│   ├── test_datetime_utils.py
│   ├── test_policies.py
│   └── test_validators.py
│
└── integration/                # 23 tests
    ├── test_neo4j_connection.py
    └── test_dynamic_system_complete.py  # ⭐ Main test suite
```

### Key Test Classes

```python
# test_dynamic_system_complete.py
TestHelpers                  # 4 tests - Type-safe helpers
TestDynamicCRUD              # 4 tests - CRUD operations
TestDynamicRelationships     # 4 tests - Relationships
TestDynamicValidations       # 3 tests - Validations
TestMultiTenancy             # 1 test - Tenant isolation
TestMetaSchemaService        # 2 tests - Schema reading
```

### Writing Tests

```python
import pytest
from packages.core.services import get_dynamic_entity_service

@pytest.mark.integration
def test_my_feature(setup_tenant):
    """Test description."""
    service = get_dynamic_entity_service()

    result = service.create(
        tenant_key="edu_demo",
        entity_key="person",
        data={"key": "test", "name": "Test"},
        user_context={"role": "admin"}
    )

    assert result["key"] == "test"
```

---

## 7. AI Integration

### Concepto

El AI **solo escribe Cypher** en Neo4j. No genera código Python/TypeScript.

### AI Agent Architecture (Futuro)

```
packages/ai/
├── agent.py                # Main orchestrator
├── tools/
│   ├── meta_model.py      # Create/update EntityDef
│   ├── entity.py          # CRUD operations
│   └── query.py           # Natural language → Cypher
├── llm/
│   ├── client.py          # OpenAI/Claude
│   └── prompts.py         # Prompt templates
└── interfaces/
    ├── whatsapp.py        # WhatsApp bot
    └── telegram.py        # Telegram bot
```

### MetaModelManager (Para AI)

```python
class MetaModelManager:
    """Tool para que AI gestione meta-modelo."""

    async def create_entity_definition(
        self,
        tenant_key: str,
        entity_key: str,
        label: str,
        properties: List[Dict],
        permissions: Dict = None
    ):
        """Crea EntityDef + PropDefs en Neo4j."""
        # Escribe Cypher directamente
        # Ya funciona después
```

### Prompt Template Example

```
You are an AI agent for Latzu Platform.

User: "Necesito gestionar tareas"

Your task:
1. Extract: entity="task", properties=[{name, dueDate, status}]
2. Call: create_entity_definition(...)
3. Respond: "✅ Entity 'Task' created. API ready at POST /api/edu_demo/task"

DO NOT generate Python/TypeScript code.
ONLY write to Neo4j meta-model.
```

---

## 8. Production

### Environment Variables

```bash
# Neo4j
NEO4J_URI=neo4j+s://your-instance.neo4j.io
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=your-password
NEO4J_DATABASE=neo4j

# App
ENVIRONMENT=production
LOG_LEVEL=INFO
```

### Docker (Optional)

```bash
# Build
docker build -t latzu-platform .

# Run
docker run -p 8000:8000 --env-file env latzu-platform
```

### Monitoring

- **Logs**: Structlog → JSON → ElasticSearch/CloudWatch
- **Metrics**: Endpoint `/health` para health checks
- **Neo4j**: Monitor via Aura console

### Scaling

- **Horizontal**: Multiple API instances (stateless)
- **Neo4j**: Managed by Aura (auto-scaling)
- **Cache**: Redis para schemas (opcional, futuro)

---

## 🎯 Quick Recipes

### Recipe 1: Add New Entity Type

```cypher
// 1. Write to Neo4j
MATCH (t:Tenant {key: 'edu_demo'})
CREATE (t)-[:DEFINES]->(e:EntityDef {key: 'grade', label: 'Grade'})
CREATE (e)-[:HAS_PROP]->(:PropDef {key: 'score', type: 'integer'})

// 2. ✅ Done
// POST /api/edu_demo/grade
```

### Recipe 2: Add Validation

```cypher
// Update PropDef
MATCH (p:PropDef {entityKey: 'assignment', key: 'title'})
SET p.validations = '{"minLength": 5, "maxLength": 200"}'

// ✅ Validation active immediately
```

### Recipe 3: Change Permissions

```cypher
// Update EntityDef
MATCH (e:EntityDef {key: 'assignment'})
SET e.permissions = '{"create": ["teacher", "admin"], "read": ["*"]}'

// ✅ Permissions updated
```

### Recipe 4: Debug Issues

```bash
# 1. Check Neo4j connection
make checks

# 2. View entity schema
curl http://localhost:8000/api/schema/edu_demo/person | jq

# 3. View logs
# Logs are JSON, grep friendly:
grep "entity_created" logs.json | jq

# 4. Run specific test
pytest tests/integration/test_dynamic_system_complete.py::TestDynamicCRUD::test_create_and_get -v
```

---

## 🚨 Common Issues

### Issue: "Entity not defined"

**Cause**: EntityDef no existe en Neo4j

**Fix**:
```bash
# Run bootstrap
poetry run python scripts/bootstrap_core_entities.py

# Or create manually via Cypher
```

### Issue: "Validation failed"

**Cause**: Datos no cumplen PropDef validations

**Fix**:
```bash
# Check schema
curl http://localhost:8000/api/schema/edu_demo/person | jq '.properties'

# Fix data or update validations in Neo4j
```

### Issue: "Permission denied"

**Cause**: user_context.role no está en permissions

**Fix**:
```cypher
MATCH (e:EntityDef {key: 'assignment'})
SET e.permissions = '{"create": ["teacher", "admin"]}'
```

---

## 📝 Best Practices

1. **Always use tenant_key**: Todo es multi-tenant
2. **EntityDef first**: Crear schema antes de datos
3. **Validations in PropDef**: No validar en frontend, usar PropDef
4. **Permissions in EntityDef**: Definir quién puede qué
5. **Log everything**: Ya está con structlog
6. **Test schema changes**: Ejecutar tests después de cambios
7. **Bootstrap for dev**: `make migrate && poetry run python scripts/bootstrap_core_entities.py`

---

## 🎓 Learning Path

1. ✅ Lee este documento
2. ✅ Run `make setup && make dev`
3. ✅ Play con `/docs` (Swagger UI)
4. ✅ Lee tests en `tests/integration/test_dynamic_system_complete.py`
5. ✅ Crea tu primera entidad custom
6. ✅ Integra AI agent (opcional)

---

## 🔗 Links Útiles

- **API Docs**: http://localhost:8000/docs
- **Neo4j Console**: https://console.neo4j.io/
- **Quick Reference**: Ver `QUICK_REFERENCE.md`
- **Tests**: `tests/integration/test_dynamic_system_complete.py`

---

**System Guide v0.2.0** | Last updated: 2025-10-05
**Status**: ✅ Production-ready

*"If you're not creating EntityDefs in Neo4j, you're doing it wrong." - Rick Sanchez*
