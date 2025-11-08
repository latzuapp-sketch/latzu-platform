# 🌐 Latzu Platform - API Endpoints Reference

**CORRECT Endpoints** (based on actual code)

---

## 🔧 Dynamic Entity System

### 1. **Create Entity Definition** (Schema/Meta-Model)

```http
POST /api/schema/{tenant_key}/entities
Content-Type: application/json

{
  "key": "product",
  "label": "Product",
  "labelPlural": "Products",
  "icon": "📦",
  "color": "#3B82F6",
  "description": "Product catalog item",
  "properties": [
    {
      "key": "name",
      "type": "string",
      "required": true,
      "validations": {"minLength": 3, "maxLength": 100},
      "ui": {"widget": "text-input", "label": "Product Name", "order": 1}
    },
    {
      "key": "price",
      "type": "number",
      "required": true,
      "validations": {"min": 0},
      "ui": {"widget": "number-input", "label": "Price", "order": 2}
    }
  ]
}
```

**Response**: 200 OK
```json
{
  "key": "product",
  "label": "Product",
  "properties_count": 2
}
```

---

### 2. **Create Entity Instance**

```http
POST /api/{tenant_key}/{entity_key}
Content-Type: application/json

{
  "name": "Laptop Pro",
  "price": 1299.99,
  "category": "Electronics"
}
```

**Response**: 200 OK
```json
{
  "key": "laptop_pro_abc123",
  "name": "Laptop Pro",
  "price": 1299.99,
  "category": "Electronics",
  "created_at": "2025-11-07T20:00:00Z"
}
```

---

### 3. **List Entities**

```http
GET /api/{tenant_key}/{entity_key}
GET /api/{tenant_key}/{entity_key}?limit=50&offset=0&sort_by=name
```

**Response**: 200 OK
```json
[
  {
    "key": "laptop_pro_abc123",
    "name": "Laptop Pro",
    "price": 1299.99
  },
  {
    "key": "phone_xyz456",
    "name": "Phone Plus",
    "price": 899.99
  }
]
```

---

### 4. **Get Single Entity**

```http
GET /api/{tenant_key}/{entity_key}/{key}
```

**Response**: 200 OK
```json
{
  "key": "laptop_pro_abc123",
  "name": "Laptop Pro",
  "price": 1299.99,
  "category": "Electronics",
  "created_at": "2025-11-07T20:00:00Z"
}
```

---

### 5. **Update Entity**

```http
PUT /api/{tenant_key}/{entity_key}/{key}
Content-Type: application/json

{
  "price": 1199.99,
  "category": "Electronics - Sale"
}
```

**Response**: 200 OK
```json
{
  "key": "laptop_pro_abc123",
  "name": "Laptop Pro",
  "price": 1199.99,
  "category": "Electronics - Sale",
  "updated_at": "2025-11-07T21:00:00Z"
}
```

---

### 6. **Delete Entity**

```http
DELETE /api/{tenant_key}/{entity_key}/{key}
```

**Response**: 200 OK
```json
{
  "deleted": true
}
```

---

### 7. **Get Entity Schema**

```http
GET /api/schema/{tenant_key}/{entity_key}
```

**Response**: 200 OK
```json
{
  "entity": {
    "key": "product",
    "label": "Product",
    "icon": "📦",
    "color": "#3B82F6"
  },
  "properties": [
    {
      "key": "name",
      "type": "string",
      "required": true,
      "ui": {"widget": "text-input", "label": "Product Name"}
    }
  ],
  "relationships": [],
  "policies": []
}
```

---

### 8. **List All Entity Schemas**

```http
GET /api/schema/{tenant_key}
```

**Response**: 200 OK
```json
[
  {
    "key": "product",
    "label": "Product",
    "icon": "📦",
    "properties_count": 3
  },
  {
    "key": "customer",
    "label": "Customer",
    "icon": "👤",
    "properties_count": 5
  }
]
```

---

## 🤖 AI Endpoints

### 1. **Create Chat Session**

```http
POST /ai/chat/sessions
Content-Type: application/json

{
  "tenant_id": "demo",
  "user_id": "user123",
  "metadata": {"context": "support"}
}
```

**Response**: 200 OK
```json
{
  "session_id": "abc-123-def-456",
  "tenant_id": "demo",
  "created_at": "2025-11-07T20:00:00Z"
}
```

---

### 2. **Send Chat Message**

```http
POST /ai/chat/messages
Content-Type: application/json

{
  "session_id": "abc-123-def-456",
  "tenant_id": "demo",
  "message": "What products do we have?"
}
```

**Response**: 200 OK
```json
{
  "message": "Based on your catalog, you have laptops, phones, and tablets available.",
  "session_id": "abc-123-def-456",
  "requires_input": false,
  "timestamp": "2025-11-07T20:01:00Z"
}
```

---

### 3. **Natural Language Query (Text-to-Cypher)**

```http
POST /ai/cypher-qa/query
Content-Type: application/json

{
  "question": "Who are the main characters in the story?",
  "graph_id": "narrative-abc123",
  "tenant_id": "demo"
}
```

**Response**: 200 OK
```json
{
  "question": "Who are the main characters in the story?",
  "answer": "The main characters are Raskolnikov (protagonist), Sonya (supporting), and Porfiry (antagonist).",
  "generated_cypher": "MATCH (ng:NarrativeGraph {graph_id: $graph_id})-[:HAS_CHARACTER]->(c:Character) RETURN c.name, c.role LIMIT 25",
  "success": true
}
```

---

### 4. **Get Cypher QA Examples**

```http
GET /ai/cypher-qa/examples
```

**Response**: 200 OK
```json
{
  "examples": {
    "narrative_graphs": {
      "description": "Questions for story/narrative knowledge graphs",
      "examples": [
        "Who are the main characters?",
        "What is the timeline of events?",
        "What are the major themes?"
      ]
    },
    "informative_books": {
      "examples": [
        "What are the main principles in chapter 3?",
        "Show me principles related to leadership"
      ]
    }
  }
}
```

---

### 5. **Extract Knowledge from Text**

```http
POST /ai/knowledge-graph/extract/text
Content-Type: application/json

{
  "text": "Crime and Punishment is a novel by Fyodor Dostoevsky about Raskolnikov...",
  "graph_type": "narrative",
  "tenant_id": "demo",
  "title": "Crime and Punishment"
}
```

**Response**: 200 OK
```json
{
  "graph_id": "narrative-abc123",
  "title": "Crime and Punishment",
  "document_type": "narrative",
  "num_nodes": 45,
  "num_edges": 78,
  "created_at": "2025-11-07T20:05:00Z"
}
```

---

### 6. **List MCP Tools**

```http
GET /ai/mcp/tools?tenant_id=demo
```

**Response**: 200 OK
```json
[
  {
    "tool_id": "query_database",
    "name": "Query Database",
    "description": "Execute a Cypher query on Neo4j",
    "tool_type": "database_query",
    "enabled": true
  },
  {
    "tool_id": "create_entity",
    "name": "Create Entity",
    "description": "Create a new entity in the system",
    "tool_type": "api_call",
    "enabled": true
  }
]
```

---

### 7. **Execute MCP Tool**

```http
POST /ai/mcp/execute
Content-Type: application/json

{
  "tool_id": "query_database",
  "tenant_id": "demo",
  "parameters": {
    "query": "MATCH (n) RETURN count(n) as total",
    "params": {}
  },
  "permissions": ["database.read"]
}
```

**Response**: 200 OK
```json
{
  "tool_id": "query_database",
  "success": true,
  "result": {
    "status": "success",
    "records": [{"total": 156}],
    "count": 1
  },
  "duration_ms": 45
}
```

---

### 8. **Health Check (Cypher QA)**

```http
GET /ai/cypher-qa/health
```

**Response**: 200 OK
```json
{
  "status": "healthy",
  "service": "cypher_qa",
  "langchain": "connected",
  "neo4j": "connected",
  "schema": {
    "node_types": 15,
    "relationship_types": 23
  }
}
```

---

### 9. **Optimization Analysis**

```http
POST /ai/optimization/analyze
Content-Type: application/json

{
  "tenant_id": "demo"
}
```

**Response**: 200 OK
```json
{
  "suggestions": [
    {
      "category": "performance",
      "title": "Slow operations detected",
      "priority": 7,
      "implementation_steps": ["Add indexes", "Optimize queries"]
    }
  ]
}
```

---

## ⚠️ Common Mistakes

### ❌ WRONG Endpoints (Don't Use These)

```http
# These DON'T EXIST:
POST /api/tenants                          # 404 Not Found
POST /api/schema/entity-types              # Wrong path!
POST /api/dynamic/{tenant}/{entity}        # Wrong path!
GET /api/entities                          # Doesn't exist
```

### ✅ CORRECT Endpoints

```http
# Use these instead:
POST /api/schema/{tenant_key}/entities     # Create schema
POST /api/{tenant_key}/{entity_key}        # Create entity
GET /api/{tenant_key}/{entity_key}         # List entities
GET /api/schema/{tenant_key}               # List schemas
```

---

## 🧪 Testing

### Quick Test Script

```bash
#!/bin/bash
TENANT="test_$(date +%s)"

# 1. Create schema
curl -X POST "http://localhost:8000/api/schema/$TENANT/entities" \
  -H "Content-Type: application/json" \
  -d '{
    "key": "product",
    "label": "Product",
    "labelPlural": "Products",
    "properties": [
      {"key": "name", "type": "string", "required": true},
      {"key": "price", "type": "number", "required": true}
    ]
  }'

# 2. Create entity
curl -X POST "http://localhost:8000/api/$TENANT/product" \
  -H "Content-Type: application/json" \
  -d '{"name": "Laptop", "price": 999.99}'

# 3. List entities
curl "http://localhost:8000/api/$TENANT/product"

# 4. Test AI chat
curl -X POST "http://localhost:8001/ai/chat/sessions" \
  -H "Content-Type: application/json" \
  -d "{\"tenant_id\": \"$TENANT\"}"
```

---

## 📚 API Documentation

**Interactive API Docs**:
- API Service: http://localhost:8000/docs
- AI Service: http://localhost:8001/docs

**Health Checks**:
- API: http://localhost:8000/health
- AI: http://localhost:8001/health

---

## 🔑 Key Points

1. **No `/api/tenants` endpoint** - Tenants are created implicitly when you create schemas
2. **Schema vs Instance** - Create schema first, then create instances
3. **Path structure**: `/api/{tenant}/{entity}` NOT `/api/dynamic/{tenant}/{entity}`
4. **AI endpoints** are separate on port 8001
5. **Always check** http://localhost:8000/docs for current endpoints

---

**Use the correct test script**: `./test_api_correct.sh`

