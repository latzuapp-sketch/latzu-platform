# AI System Interface Guide

## Overview

The Latzu Platform is **100% data-driven**. The AI agent can create new entities, properties, and relationships by writing directly to Neo4j. The backend automatically reads the schema and provides full CRUD APIs - **no code deployment needed**.

---

## 🎯 Core Concept

```
AI Agent → Writes EntityDef to Neo4j → Backend Auto-Discovers → APIs Work Instantly
```

**Traditional Approach:**
```
Developer → Write Python Code → Deploy → Restart Server → Test
```

**Latzu Approach:**
```
AI Agent → Write Cypher Query → Done! ✨
```

---

## 🔧 Available Services

### 1. Helper Functions (Type-Safe, Recommended)

Located in: `core/services/helpers.py`

These are sync wrappers that provide a clean, ergonomic interface:

```python
from core.services.helpers import (
    create_person,
    create_context,
    record_event,
    create_link,
    create_tenant,
)

# Create entities
person = create_person(
    tenant_key="edu_demo",
    key="alice",
    name="Alice Smith",
    email="alice@example.com",
    phone="+1234567890",
    user_context={"role": "admin"}
)

context = create_context(
    tenant_key="edu_demo",
    key="math_101",
    name="Mathematics 101",
    type="course",
    description="Intro to Algebra",
    user_context={"role": "admin"}
)

# Create relationships
link = create_link(
    tenant_key="edu_demo",
    from_entity_key="person",
    from_key="alice",
    rel_type="HAS_ROLE",
    to_entity_key="context",
    to_key="math_101",
    properties={"role": "teacher", "startDate": "2024-01-01"}
)

# Record events
event = record_event(
    tenant_key="edu_demo",
    action="user_login",
    actor_key="alice",
    metadata={"ip": "192.168.1.1", "device": "laptop"},
    user_context={"role": "admin"}
)
```

---

### 2. Dynamic Entity Service (Generic CRUD)

Located in: `core/services/dynamic_entity.py`

Works with **any entity type** - just needs EntityDef to exist in Neo4j:

```python
from core.services.dynamic_entity import get_dynamic_entity_service

service = get_dynamic_entity_service()

# CREATE
entity = await service.create(
    tenant_key="edu_demo",
    entity_key="assignment",  # Any entity!
    data={
        "key": "hw_001",
        "title": "Homework 1",
        "maxScore": 100,
        "dueDate": "2025-12-31",
        "metadata": {"tags": ["math", "algebra"]}  # Nested data auto-serialized
    },
    user_context={"role": "admin"}
)

# READ
entity = await service.get(
    tenant_key="edu_demo",
    entity_key="assignment",
    key="hw_001",
    user_context={"role": "admin"}
)

# LIST
entities = await service.list(
    tenant_key="edu_demo",
    entity_key="assignment",
    limit=50,
    offset=0
)

# UPDATE
updated = await service.update(
    tenant_key="edu_demo",
    entity_key="assignment",
    key="hw_001",
    data={"maxScore": 110},
    user_context={"role": "admin"}
)

# DELETE
deleted = await service.delete(
    tenant_key="edu_demo",
    entity_key="assignment",
    key="hw_001",
    user_context={"role": "admin"}
)
```

---

### 3. Dynamic Relationship Service

Located in: `core/services/dynamic_relationship.py`

Manage relationships between any entities:

```python
from core.services.dynamic_relationship import get_dynamic_relationship_service

rel_service = get_dynamic_relationship_service()

# CREATE LINK
link = await rel_service.create_link(
    tenant_key="edu_demo",
    from_entity_key="person",
    from_key="alice",
    rel_type="TEACHES",
    to_entity_key="context",
    to_key="math_101",
    properties={"since": "2024-01-01"}
)

# GET ALL RELATIONSHIPS
rels = await rel_service.get_relationships(
    tenant_key="edu_demo",
    entity_key="person",
    key="alice",
    direction="outgoing"  # or "incoming" or "both"
)

# GET RELATED ENTITIES
courses = await rel_service.get_related_entities(
    tenant_key="edu_demo",
    entity_key="person",
    key="alice",
    rel_type="TEACHES",
    direction="outgoing"
)

# REMOVE LINK
removed = await rel_service.remove_link(
    tenant_key="edu_demo",
    from_entity_key="person",
    from_key="alice",
    rel_type="TEACHES",
    to_entity_key="context",
    to_key="math_101"
)
```

---

### 4. Meta Schema Service

Located in: `core/services/meta_schema.py`

Introspect the schema:

```python
from core.services.meta_schema import get_meta_schema_service

schema_service = get_meta_schema_service()

# Get entity definition
schema = schema_service.get_entity_schema("edu_demo", "person")
# Returns:
# {
#   "entity": {
#     "key": "person",
#     "label": "Person",
#     "icon": "👤",
#     "permissions": {...}
#   },
#   "properties": [
#     {"key": "name", "type": "string", "required": true, ...},
#     {"key": "email", "type": "string", "required": false, ...}
#   ]
# }

# List all entities for tenant
entities = schema_service.list_entities("edu_demo")
# Returns: [{"key": "person", "label": "Person", ...}, ...]
```

---

## 🤖 AI Agent Interface: Creating New Entities

This is the **magic** - the AI agent can create new entity types without code!

### Step 1: AI Writes Schema to Neo4j

The AI agent executes this Cypher query:

```cypher
// 1. Create the EntityDef
MATCH (t:Tenant {key: 'edu_demo'})
CREATE (t)-[:DEFINES]->(e:EntityDef {
  tenantKey: 'edu_demo',
  key: 'assignment',
  label: 'Assignment',
  labelPlural: 'Assignments',
  icon: '📝',
  color: '#8B5CF6',
  description: 'Homework assignment',
  listView: '{"defaultSort": "dueDate", "defaultColumns": ["title", "dueDate", "maxScore"]}',
  permissions: '{"create": ["admin", "teacher"], "read": ["admin", "teacher", "student"]}',
  createdAt: datetime()
})

// 2. Create properties
WITH e
CREATE (e)-[:HAS_PROP]->(p1:PropDef {
  tenantKey: 'edu_demo',
  entityKey: 'assignment',
  key: 'title',
  type: 'string',
  required: true,
  validations: '{"minLength": 2, "maxLength": 200}',
  ui: '{"widget": "text-input", "label": "Title", "order": 1}',
  createdAt: datetime()
})

WITH e
CREATE (e)-[:HAS_PROP]->(p2:PropDef {
  tenantKey: 'edu_demo',
  entityKey: 'assignment',
  key: 'maxScore',
  type: 'integer',
  required: true,
  validations: '{"min": 0, "max": 1000}',
  ui: '{"widget": "number-input", "label": "Max Score", "order": 2}',
  createdAt: datetime()
})

WITH e
CREATE (e)-[:HAS_PROP]->(p3:PropDef {
  tenantKey: 'edu_demo',
  entityKey: 'assignment',
  key: 'dueDate',
  type: 'string',
  required: false,
  validations: '{"pattern": "^\\\\d{4}-\\\\d{2}-\\\\d{2}$"}',
  ui: '{"widget": "date-picker", "label": "Due Date", "order": 3}',
  createdAt: datetime()
})

WITH e
CREATE (e)-[:HAS_PROP]->(p4:PropDef {
  tenantKey: 'edu_demo',
  entityKey: 'assignment',
  key: 'instructions',
  type: 'string',
  required: false,
  ui: '{"widget": "markdown-editor", "label": "Instructions", "order": 4}',
  createdAt: datetime()
})

RETURN e
```

### Step 2: Backend Auto-Discovers

**That's it!** No restart needed. The backend now automatically:
- ✅ Validates data against PropDef rules
- ✅ Provides full CRUD operations
- ✅ Enforces permissions
- ✅ Handles relationships

### Step 3: Use Immediately

```python
# This just works now!
assignment = await service.create(
    tenant_key="edu_demo",
    entity_key="assignment",  # The entity we just created
    data={
        "key": "hw_001",
        "title": "Linear Equations",
        "maxScore": 100,
        "dueDate": "2025-12-31"
    },
    user_context={"role": "teacher"}
)
```

---

## 📋 EntityDef Schema Reference

### EntityDef Properties

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `tenantKey` | string | ✅ | Tenant isolation |
| `key` | string | ✅ | Unique entity identifier (e.g., "assignment") |
| `label` | string | ✅ | Display name (e.g., "Assignment") |
| `labelPlural` | string | ⬜ | Plural form (e.g., "Assignments") |
| `icon` | string | ⬜ | Emoji or icon identifier |
| `color` | string | ⬜ | Hex color code |
| `description` | string | ⬜ | Human-readable description |
| `listView` | JSON string | ⬜ | List view configuration |
| `permissions` | JSON string | ⬜ | CRUD permissions by role |
| `createdAt` | datetime | ✅ | Creation timestamp |

### PropDef Properties

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `tenantKey` | string | ✅ | Tenant isolation |
| `entityKey` | string | ✅ | Parent entity key |
| `key` | string | ✅ | Property name (e.g., "title") |
| `type` | string | ✅ | Data type: `string`, `integer`, `number`, `boolean`, `json` |
| `required` | boolean | ✅ | Is this field required? |
| `defaultValue` | JSON string | ⬜ | Default value if not provided |
| `validations` | JSON string | ⬜ | Validation rules (see below) |
| `ui` | JSON string | ⬜ | UI rendering hints |
| `createdAt` | datetime | ✅ | Creation timestamp |

### Validation Rules (JSON)

```json
{
  "minLength": 2,
  "maxLength": 200,
  "min": 0,
  "max": 1000,
  "pattern": "^[\\w.-]+@[\\w.-]+\\.[\\w]+$",
  "enum": ["course", "organization", "department"]
}
```

### UI Configuration (JSON)

```json
{
  "widget": "text-input",          // Widget type
  "label": "Full Name",             // Display label
  "placeholder": "e.g., John Doe",  // Input placeholder
  "helpText": "Your legal name",    // Help text
  "order": 1,                       // Display order
  "showInList": true,               // Show in list views
  "searchable": true                // Enable search
}
```

**Available Widgets:**
- `text-input` - Single line text
- `textarea` - Multi-line text
- `email-input` - Email validation
- `number-input` - Numeric input
- `date-picker` - Date selector
- `select` - Dropdown (requires `options` array)
- `checkbox` - Boolean toggle
- `json-editor` - JSON editor
- `markdown-editor` - Markdown editor

---

## 🔐 Automatic Features

### 1. Validation

Based on PropDef, the system automatically validates:
- ✅ Required fields
- ✅ Type checking (string, int, boolean, etc.)
- ✅ Pattern matching (regex)
- ✅ Min/max values
- ✅ Enum constraints

```python
# This will raise ValidationError automatically
entity = await service.create(
    tenant_key="edu_demo",
    entity_key="person",
    data={"key": "bob"},  # Missing required 'name' field
    user_context={"role": "admin"}
)
# ValidationError: Property 'name' is required
```

### 2. JSON Serialization

Nested dicts/lists are automatically serialized:

```python
# You can store complex data
entity = await service.create(
    tenant_key="edu_demo",
    entity_key="assignment",
    data={
        "key": "hw_001",
        "title": "Homework 1",
        "metadata": {                    # Dict auto-serialized to JSON
            "tags": ["math", "algebra"],
            "difficulty": "intermediate"
        }
    },
    user_context={"role": "admin"}
)

# Retrieved data is auto-deserialized
retrieved = await service.get(
    tenant_key="edu_demo",
    entity_key="assignment",
    key="hw_001",
    user_context={"role": "admin"}
)

print(retrieved["metadata"])  # Returns dict, not string!
# Output: {"tags": ["math", "algebra"], "difficulty": "intermediate"}
```

### 3. Multi-Tenancy

All operations are automatically tenant-scoped:
- ✅ Same entity key in different tenants = different nodes
- ✅ Queries automatically filtered by tenant
- ✅ No cross-tenant data leakage

---

## 🚀 Complete AI Workflow Example

Here's how an AI agent would add a new "Grade" entity to the system:

### 1. AI Receives Request

```
User: "I need to track student grades for assignments"
```

### 2. AI Executes Cypher

```python
from core.db import get_driver
from shared.config import get_settings

driver = get_driver()
settings = get_settings()

with driver.session(database=settings.neo4j_database) as session:
    session.run("""
        MATCH (t:Tenant {key: 'edu_demo'})
        CREATE (t)-[:DEFINES]->(e:EntityDef {
          tenantKey: 'edu_demo',
          key: 'grade',
          label: 'Grade',
          icon: '📊',
          createdAt: datetime()
        })

        WITH e
        CREATE (e)-[:HAS_PROP]->(p1:PropDef {
          tenantKey: 'edu_demo',
          entityKey: 'grade',
          key: 'score',
          type: 'integer',
          required: true,
          validations: '{"min": 0, "max": 100}',
          createdAt: datetime()
        })

        WITH e
        CREATE (e)-[:HAS_PROP]->(p2:PropDef {
          tenantKey: 'edu_demo',
          entityKey: 'grade',
          key: 'feedback',
          type: 'string',
          required: false,
          createdAt: datetime()
        })

        RETURN e
    """)
```

### 3. Use Immediately

```python
# Create grade
grade = await service.create(
    tenant_key="edu_demo",
    entity_key="grade",
    data={
        "key": "grade_001",
        "score": 95,
        "feedback": "Excellent work!"
    },
    user_context={"role": "teacher"}
)

# Link to student and assignment
await rel_service.create_link(
    tenant_key="edu_demo",
    from_entity_key="person",
    from_key="alice",
    rel_type="RECEIVED",
    to_entity_key="grade",
    to_key="grade_001"
)

await rel_service.create_link(
    tenant_key="edu_demo",
    from_entity_key="grade",
    from_key="grade_001",
    rel_type="FOR",
    to_entity_key="assignment",
    to_key="hw_001"
)
```

### 4. Query Grade with Relationships

```cypher
// Get all grades for a student
MATCH (p:Person {tenantKey: 'edu_demo', key: 'alice'})
      -[:RECEIVED]->(g:Grade)
      -[:FOR]->(a:Assignment)
RETURN g.score, g.feedback, a.title
```

---

## 📊 Bootstrap Script

For core entities (Person, Context, Event), use the bootstrap script:

```bash
poetry run python scripts/bootstrap_core_entities.py
```

This creates EntityDefs for the three core entity types across all tenants.

---

## 🎯 Key Advantages for AI Agent

1. **No Code Deployment** - Write Cypher, get instant APIs
2. **Schema Evolution** - Add properties without breaking existing data
3. **Type Safety** - Automatic validation based on PropDef
4. **Multi-Tenant** - Same schema works across all tenants
5. **Graph Native** - Relationships are first-class citizens
6. **Introspection** - AI can query its own schema
7. **Zero Config** - Backend auto-discovers everything

---

## 🔍 Debugging Tips

### Check if EntityDef exists:

```cypher
MATCH (e:EntityDef {tenantKey: 'edu_demo', key: 'assignment'})
RETURN e
```

### List all properties for an entity:

```cypher
MATCH (e:EntityDef {tenantKey: 'edu_demo', key: 'assignment'})
      -[:HAS_PROP]->(p:PropDef)
RETURN p.key, p.type, p.required, p.validations
```

### See actual entity instances:

```cypher
MATCH (n:Assignment {tenantKey: 'edu_demo'})
RETURN n
LIMIT 10
```

---

## 🚨 Important Notes

1. **EntityDef names are immutable** - Once created, don't change `key`
2. **Properties can be added** - New PropDef nodes can be added anytime
3. **JSON fields** - Use type `json` for complex nested data
4. **Relationship types** - Use UPPER_SNAKE_CASE (e.g., `HAS_ROLE`, `TEACHES`)
5. **Keys must be unique** - Within tenant + entity type
6. **Timestamps are ISO strings** - Auto-generated for `createdAt`/`updatedAt`

---

## 📚 Next Steps

1. ✅ Run tests: `make test`
2. 📖 See examples: `examples/integration_demo.py`
3. 🔧 Check bootstrap: `scripts/bootstrap_core_entities.py`
4. 🧪 Try creating a custom entity yourself!

**The entire system is data-driven. The AI agent has full control over the schema! 🚀**
