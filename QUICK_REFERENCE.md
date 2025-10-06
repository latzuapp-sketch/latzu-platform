# ⚡ Quick Reference
> Comandos y APIs. Zero explicaciones. - Rick S.

---

## 📦 Make Commands

```bash
make setup              # Install dependencies
make dev                # Run server (localhost:8000)
make migrate            # Run Neo4j migrations
make checks             # Neo4j health check

make test               # All tests
make test-unit          # Unit tests
make test-integration   # Integration tests
make test-coverage      # Tests + HTML coverage

make lint               # Ruff linter
make format             # Black formatter
make type-check         # Mypy
make quality            # lint + format + type-check

make clean              # Clean caches
```

---

## 🐍 Python Scripts

```bash
# Migrations
poetry run python scripts/migrate.py

# Bootstrap core entities (Person, Context, Event)
poetry run python scripts/bootstrap_core_entities.py

# Health checks
poetry run python scripts/checks.py

# Run API
poetry run uvicorn apps.api.main:app --reload --port 8000
```

---

## 🔌 HTTP API

### Entities (CRUD)

```http
POST   /api/{tenant}/{entity}
GET    /api/{tenant}/{entity}/{key}
GET    /api/{tenant}/{entity}?limit=100&offset=0&sort_by=createdAt
PUT    /api/{tenant}/{entity}/{key}
DELETE /api/{tenant}/{entity}/{key}
```

**Example**:
```bash
POST http://localhost:8000/api/edu_demo/person
{"key": "alice", "name": "Alice", "email": "alice@example.com"}
```

### Schema

```http
GET /api/schema/{tenant}
GET /api/schema/{tenant}/{entity}
```

**Example**:
```bash
GET http://localhost:8000/api/schema/edu_demo/person
```

### Relationships

```http
POST   /api/{tenant}/relationships
DELETE /api/{tenant}/relationships
GET    /api/{tenant}/{entity}/{key}/relationships?direction=both&rel_type=HAS_ROLE
GET    /api/{tenant}/{entity}/{key}/related/{rel_type}?direction=outgoing
```

**Example**:
```bash
POST http://localhost:8000/api/edu_demo/relationships
{
  "fromEntity": "person",
  "fromKey": "alice",
  "relType": "HAS_ROLE",
  "toEntity": "context",
  "toKey": "math_101",
  "properties": {"role": "teacher"}
}
```

### Health

```http
GET /health
GET /
```

---

## 🐍 Python API

### Imports

```python
from packages.core.services import (
    # Services
    get_dynamic_entity_service,
    get_dynamic_relationship_service,
    get_meta_schema_service,

    # Helpers
    create_person,
    update_person,
    get_person,
    create_context,
    update_context,
    get_context,
    record_event,
    create_tenant,
    create_link,
    remove_link,
)
```

### Dynamic CRUD

```python
service = get_dynamic_entity_service()

# Create
entity = service.create("edu_demo", "person", {"key": "alice", "name": "Alice"}, user_context={"role": "admin"})

# Read
entity = service.get("edu_demo", "person", "alice", user_context={"role": "admin"})

# List
entities = service.list("edu_demo", "person", limit=100, offset=0, sort_by="createdAt", user_context={"role": "admin"})

# Update
entity = service.update("edu_demo", "person", "alice", {"name": "Alice Smith"}, user_context={"role": "admin"})

# Delete
deleted = service.delete("edu_demo", "person", "alice", user_context={"role": "admin"})
```

### Type-Safe Helpers

```python
# Person
person = create_person("edu_demo", "alice", "Alice", email="alice@example.com", user_context={"role": "admin"})
person = update_person("edu_demo", "alice", name="Alice Smith", user_context={"role": "admin"})
person = get_person("edu_demo", "alice", user_context={"role": "admin"})

# Context
context = create_context("edu_demo", "math_101", "Math 101", type="course", user_context={"role": "admin"})
context = update_context("edu_demo", "math_101", name="Mathematics 101", user_context={"role": "admin"})
context = get_context("edu_demo", "math_101", user_context={"role": "admin"})

# Event
event = record_event("edu_demo", "user_login", actor_key="alice", metadata={"ip": "192.168.1.1"}, user_context={"role": "admin"})

# Tenant
tenant = create_tenant("new_tenant", "New Tenant", description="...")
```

### Relationships

```python
rel_service = get_dynamic_relationship_service()

# Create
link = rel_service.create_link("edu_demo", "person", "alice", "HAS_ROLE", "context", "math_101", properties={"role": "teacher"})

# Get
rels = rel_service.get_relationships("edu_demo", "person", "alice", direction="both", rel_type="HAS_ROLE")

# Get related
contexts = rel_service.get_related_entities("edu_demo", "person", "alice", "HAS_ROLE", direction="outgoing")

# Remove
removed = rel_service.remove_link("edu_demo", "person", "alice", "HAS_ROLE", "context", "math_101")
```

### Meta-Schema

```python
meta = get_meta_schema_service()

# Get schema
schema = meta.get_entity_schema("edu_demo", "person")
# Returns: {"entity": {...}, "properties": [...], "relationships": [...], "policies": [...]}

# List entities
entities = meta.list_entities("edu_demo")
# Returns: [{"key": "person", ...}, {"key": "context", ...}]

# Get label
label = meta.get_entity_label("edu_demo", "person")
# Returns: "Person"
```

---

## 📊 Cypher Queries

### Create EntityDef

```cypher
MATCH (t:Tenant {key: 'edu_demo'})
MERGE (t)-[:DEFINES]->(e:EntityDef {
  tenantKey: 'edu_demo',
  key: 'assignment'
})
SET e.label = 'Assignment',
    e.icon = '📝',
    e.permissions = '{"create": ["teacher"], "read": ["student", "teacher"]}'
```

### Create PropDef

```cypher
MATCH (e:EntityDef {tenantKey: 'edu_demo', key: 'assignment'})
MERGE (e)-[:HAS_PROP]->(p:PropDef {
  tenantKey: 'edu_demo',
  entityKey: 'assignment',
  key: 'title'
})
SET p.type = 'string',
    p.required = true,
    p.validations = '{"minLength": 3, "maxLength": 100}'
```

### Query Meta-Model

```cypher
// List entities
MATCH (t:Tenant {key: 'edu_demo'})-[:DEFINES]->(e:EntityDef)
RETURN e.key, e.label

// Get entity schema
MATCH (e:EntityDef {key: 'person'})-[:HAS_PROP]->(p:PropDef)
RETURN e, collect(p)

// Get permissions
MATCH (e:EntityDef {key: 'person'})
RETURN e.permissions
```

### Query Business Data

```cypher
// List persons
MATCH (p:Person {tenantKey: 'edu_demo'})
RETURN p
LIMIT 10

// Person with relationships
MATCH (p:Person {key: 'alice'})-[r]-(other)
RETURN p, type(r), other

// Contexts of person
MATCH (p:Person {key: 'alice'})-[r:HAS_ROLE]->(c:Context)
RETURN c.name, r.role
```

---

## 🧪 Testing

```bash
# All
pytest

# Specific file
pytest tests/unit/test_policies.py -v

# Specific test
pytest tests/integration/test_dynamic_system_complete.py::TestHelpers::test_create_person_helper -v

# Coverage
pytest --cov=packages --cov-report=html
open htmlcov/index.html

# With output
pytest -v -s

# Stop on first failure
pytest -x

# Last failed
pytest --lf
```

---

## 🔧 Troubleshooting

```bash
# Check Neo4j
make checks

# View logs (structlog JSON)
cat logs.json | jq '.event'
grep "error" logs.json | jq

# Validate schema
curl http://localhost:8000/api/schema/edu_demo/person | jq

# Clean database (⚠️ destructive)
# Neo4j Browser:
MATCH (n) DETACH DELETE n

# Re-bootstrap
make migrate
poetry run python scripts/bootstrap_core_entities.py
```

---

## 🔗 URLs

```
http://localhost:8000                   # API root
http://localhost:8000/docs              # Swagger UI
http://localhost:8000/redoc             # ReDoc
http://localhost:8000/health            # Health check
https://console.neo4j.io/               # Neo4j Aura console
```

---

## 📝 Environment Variables

```bash
# Required
NEO4J_URI=neo4j+s://your-instance.neo4j.io
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=your-password
NEO4J_DATABASE=neo4j

# Optional
ENVIRONMENT=development         # development | production
LOG_LEVEL=INFO                 # DEBUG | INFO | WARNING | ERROR
NEO4J_POOL_MAX_SIZE=50
NEO4J_POOL_ACQUISITION_TIMEOUT=60
```

---

## 🎯 Quick Recipes

### Add Entity

```cypher
MATCH (t:Tenant {key: 'edu_demo'})
CREATE (t)-[:DEFINES]->(e:EntityDef {key: 'exam', label: 'Exam'})
CREATE (e)-[:HAS_PROP]->(:PropDef {key: 'title', type: 'string', required: true})
```

### Add Validation

```cypher
MATCH (p:PropDef {entityKey: 'assignment', key: 'title'})
SET p.validations = '{"minLength": 5}'
```

### Change Permissions

```cypher
MATCH (e:EntityDef {key: 'assignment'})
SET e.permissions = '{"create": ["teacher"], "read": ["*"]}'
```

### Reset Bootstrap

```bash
# 1. Drop bootstrap data
# Neo4j Browser:
MATCH (e:EntityDef)-[r:HAS_PROP]->(p:PropDef) DELETE r, p, e

# 2. Re-bootstrap
poetry run python scripts/bootstrap_core_entities.py
```

---

**Quick Reference v0.2.0** | Updated: 2025-10-05

*Para conceptos y explicaciones → [SYSTEM_GUIDE.md](SYSTEM_GUIDE.md)*
