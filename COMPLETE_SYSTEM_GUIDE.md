# Complete System Guide - Latzu Platform

**One guide for everything:** Setup, testing, AI features, and dynamic entities.

---

## 🚀 Quick Start (5 Minutes)

### 1. Setup Environment
```bash
# Clone and enter directory
cd /home/sam/Documents/latzu_platform

# Create .env file with your credentials
cat > .env << 'EOF'
# Neo4j Aura (Cloud)
NEO4J_URI=neo4j+s://dbd17c36.databases.neo4j.io
NEO4J_USER=neo4j
NEO4J_PASSWORD=oeobRctPMzIlzjOtzs6wevmK7ILxypXwHI5lrY6C-8w
NEO4J_DATABASE=neo4j

# AI Configuration
GEMINI_API_KEY=your-gemini-api-key-here
AI_MODEL_NAME=gemini-2.0-flash-001
EOF

# Install dependencies
pip install -r requirements.txt
# OR: poetry install
```

### 2. Start Services
```bash
# Activate virtual environment
source venv/bin/activate

# Start API (Terminal 1)
uvicorn apps.api.main:app --reload --port 8000

# Start AI Service (Terminal 2)
uvicorn apps.ai.main:app --reload --port 8001
```

### 3. Verify Everything Works
```bash
# Run all tests
pytest

# Check API health
curl http://localhost:8000/health

# Check AI health
curl http://localhost:8001/health
```

**✅ Done! System is ready.**

---

## 📚 Table of Contents

1. [Core Features](#core-features)
2. [Testing Dynamic Entities](#testing-dynamic-entities)
3. [Testing AI Features](#testing-ai-features)
4. [Complete Integration Test](#complete-integration-test)
5. [Common Use Cases](#common-use-cases)
6. [Troubleshooting](#troubleshooting)

---

## 🎯 Core Features

### What's Available

**Dynamic Entity System:**
- Multi-tenant support
- Schema-less entities
- Dynamic relationships
- Custom validation rules
- Audit logging

**AI Features:**
- Text-to-Cypher (Natural language → Database queries)
- Knowledge graph extraction (from text/books)
- Interactive chat with context
- MCP tool architecture
- Embedding generation
- Pattern analysis & optimization

---

## 🧪 Testing Dynamic Entities

### 1. Create a Tenant
```bash
curl -X POST http://localhost:8000/api/tenants \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_id": "demo-company",
    "name": "Demo Company",
    "metadata": {"industry": "technology"}
  }'
```

### 2. Define Entity Schema
```bash
curl -X POST http://localhost:8000/api/schema/entity-types \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_id": "demo-company",
    "entity_type": "Product",
    "schema": {
      "properties": {
        "name": {"type": "string", "required": true},
        "price": {"type": "number", "required": true},
        "category": {"type": "string"}
      }
    }
  }'
```

### 3. Create Entities
```bash
curl -X POST http://localhost:8000/api/dynamic/demo-company/Product \
  -H "Content-Type: application/json" \
  -d '{
    "data": {
      "name": "Laptop Pro",
      "price": 1299.99,
      "category": "Electronics"
    }
  }'
```

### 4. Create Relationships
```bash
# Define relationship type
curl -X POST http://localhost:8000/api/schema/relationship-types \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_id": "demo-company",
    "relationship_type": "PURCHASED",
    "from_types": ["Customer"],
    "to_types": ["Product"]
  }'

# Create relationship
curl -X POST http://localhost:8000/api/relationships \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_id": "demo-company",
    "from_entity_id": "customer-123",
    "to_entity_id": "product-456",
    "relationship_type": "PURCHASED",
    "properties": {"date": "2025-11-05", "quantity": 1}
  }'
```

### 5. Query Entities
```bash
# Get all products
curl "http://localhost:8000/api/dynamic/demo-company/Product"

# Get specific entity
curl "http://localhost:8000/api/dynamic/demo-company/Product/entity-id"

# Query with filters
curl -X POST http://localhost:8000/api/dynamic/demo-company/Product/query \
  -H "Content-Type: application/json" \
  -d '{
    "filters": {"category": "Electronics"},
    "limit": 10
  }'
```

---

## 🤖 Testing AI Features

### 1. Text-to-Cypher (Natural Language Queries)

**Ask questions about your database:**
```bash
curl -X POST http://localhost:8001/ai/cypher-qa/query \
  -H "Content-Type: application/json" \
  -d '{
    "question": "Show me all products in the Electronics category",
    "graph_id": "demo-company",
    "tenant_id": "demo-company"
  }'
```

**Get example questions:**
```bash
curl http://localhost:8001/ai/cypher-qa/examples
```

**Check service health:**
```bash
curl http://localhost:8001/ai/cypher-qa/health
```

### 2. Knowledge Graph Extraction

**Extract from text:**
```bash
curl -X POST http://localhost:8001/ai/knowledge-graph/extract/text \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Apple Inc. was founded by Steve Jobs and Steve Wozniak in 1976. The company is headquartered in Cupertino, California.",
    "graph_type": "generic",
    "tenant_id": "demo-company"
  }'
```

**Extract from book (narrative):**
```bash
curl -X POST http://localhost:8001/ai/knowledge-graph/extract/file \
  -H "Content-Type: application/json" \
  -d '{
    "file_path": "/path/to/story.txt",
    "extraction_type": "narrative",
    "tenant_id": "demo-company"
  }'
```

**Query knowledge graph:**
```bash
curl -X POST http://localhost:8001/ai/knowledge-graph/query/graph-id-here \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Who founded Apple?",
    "tenant_id": "demo-company"
  }'
```

### 3. Interactive Chat

**Create chat session:**
```bash
curl -X POST http://localhost:8001/ai/chat/sessions \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user-123",
    "tenant_id": "demo-company",
    "context": {"type": "product_inquiry"}
  }'
```

**Send message:**
```bash
curl -X POST http://localhost:8001/ai/chat/messages \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "session-id-from-previous-step",
    "message": "What products do you have?",
    "tenant_id": "demo-company"
  }'
```

### 4. MCP Tools (AI can execute these)

**List available tools:**
```bash
curl http://localhost:8001/ai/mcp/tools
```

**Execute a tool:**
```bash
curl -X POST http://localhost:8001/ai/mcp/execute \
  -H "Content-Type: application/json" \
  -d '{
    "tool_id": "query_database",
    "parameters": {
      "query": "MATCH (n:Product) RETURN n LIMIT 5",
      "params": {}
    },
    "context": {
      "tenant_id": "demo-company",
      "user_id": "user-123"
    }
  }'
```

### 5. Optimization & Analysis

**Analyze patterns:**
```bash
curl -X POST http://localhost:8001/ai/optimization/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_id": "demo-company",
    "analysis_type": "performance"
  }'
```

---

## 🔗 Complete Integration Test

This demonstrates how AI and dynamic entities work together:

```bash
#!/bin/bash
# Complete integration test

BASE_API="http://localhost:8000/api"
BASE_AI="http://localhost:8001/ai"
TENANT="integration-test"

echo "=== 1. Create Tenant ==="
curl -X POST $BASE_API/tenants -H "Content-Type: application/json" -d "{
  \"tenant_id\": \"$TENANT\",
  \"name\": \"Integration Test Tenant\"
}"

echo -e "\n\n=== 2. Define Schema ==="
curl -X POST $BASE_API/schema/entity-types -H "Content-Type: application/json" -d "{
  \"tenant_id\": \"$TENANT\",
  \"entity_type\": \"Customer\",
  \"schema\": {
    \"properties\": {
      \"name\": {\"type\": \"string\", \"required\": true},
      \"email\": {\"type\": \"string\", \"required\": true}
    }
  }
}"

echo -e "\n\n=== 3. Create Entities ==="
curl -X POST $BASE_API/dynamic/$TENANT/Customer -H "Content-Type: application/json" -d '{
  "data": {"name": "John Doe", "email": "john@example.com"}
}'

echo -e "\n\n=== 4. Extract Knowledge from Text ==="
curl -X POST $BASE_AI/knowledge-graph/extract/text -H "Content-Type: application/json" -d "{
  \"text\": \"John Doe purchased a laptop from TechStore. He paid $1299 and received it on November 5th.\",
  \"graph_type\": \"generic\",
  \"tenant_id\": \"$TENANT\"
}"

echo -e "\n\n=== 5. Query with Natural Language ==="
curl -X POST $BASE_AI/cypher-qa/query -H "Content-Type: application/json" -d "{
  \"question\": \"Show me all customers\",
  \"graph_id\": \"$TENANT\",
  \"tenant_id\": \"$TENANT\"
}"

echo -e "\n\n=== 6. AI Chat About Data ==="
SESSION_ID=$(curl -X POST $BASE_AI/chat/sessions -H "Content-Type: application/json" -d "{
  \"user_id\": \"admin\",
  \"tenant_id\": \"$TENANT\"
}" | jq -r '.session_id')

curl -X POST $BASE_AI/chat/messages -H "Content-Type: application/json" -d "{
  \"session_id\": \"$SESSION_ID\",
  \"message\": \"What data do we have in our system?\",
  \"tenant_id\": \"$TENANT\"
}"

echo -e "\n\n✅ Integration test complete!"
```

Save as `test_integration.sh` and run:
```bash
chmod +x test_integration.sh
./test_integration.sh
```

---

## 💡 Common Use Cases

### Use Case 1: AI-Powered Customer Support

```bash
# 1. Customer data exists in dynamic entities
# 2. AI extracts context from conversation
# 3. AI queries database with natural language
# 4. AI provides personalized responses

# Example flow:
curl -X POST $BASE_AI/chat/messages -d '{
  "session_id": "support-session-123",
  "message": "What are my recent orders?",
  "tenant_id": "my-company"
}'
```

### Use Case 2: Document Intelligence

```bash
# 1. Upload a document
# 2. AI extracts knowledge graph
# 3. Query the graph with natural language
# 4. Get insights

curl -X POST $BASE_AI/knowledge-graph/extract/file -d '{
  "file_path": "/data/contract.pdf",
  "extraction_type": "generic",
  "tenant_id": "legal-dept"
}'

# Then query:
curl -X POST $BASE_AI/cypher-qa/query -d '{
  "question": "What are the payment terms?",
  "graph_id": "contract-graph-id",
  "tenant_id": "legal-dept"
}'
```

### Use Case 3: Business Intelligence

```bash
# 1. Define business entities (Products, Sales, Customers)
# 2. Let AI analyze patterns
# 3. Get optimization suggestions
# 4. Query with natural language

curl -X POST $BASE_AI/optimization/analyze -d '{
  "tenant_id": "my-business",
  "analysis_type": "sales_patterns"
}'

curl -X POST $BASE_AI/cypher-qa/query -d '{
  "question": "Which products are selling best this month?",
  "graph_id": "sales-data",
  "tenant_id": "my-business"
}'
```

---

## 🧪 Running Tests

### Unit Tests
```bash
# All tests
pytest

# Specific tests
pytest tests/unit/test_langchain_integration.py -v
pytest tests/unit/test_cypher_qa_service.py -v

# With coverage
pytest --cov=apps --cov=core
```

### Integration Tests
```bash
# Run integration test script
./test_integration.sh

# Or use pytest
pytest tests/integration/ -v
```

### Manual Testing Checklist

**Dynamic Entities:**
- [ ] Create tenant
- [ ] Define schema
- [ ] Create entities
- [ ] Update entities
- [ ] Delete entities
- [ ] Create relationships
- [ ] Query with filters

**AI Features:**
- [ ] Text-to-Cypher query
- [ ] Knowledge graph extraction
- [ ] Chat session
- [ ] MCP tool execution
- [ ] Pattern analysis

**Integration:**
- [ ] AI queries dynamic entities
- [ ] Chat uses entity data
- [ ] Knowledge graphs link to entities

---

## 🔧 Troubleshooting

### Issue: 404 on `/ai/cypher-qa/query`

**Solution**: Restart the AI service
```bash
# Stop with Ctrl+C, then:
uvicorn apps.ai.main:app --reload --port 8001
```

### Issue: "Neo4j connection failed"

**Check**:
1. NEO4J_URI in .env is correct
2. Password has no extra spaces
3. Aura instance is not paused
```bash
python -c "from core.db.connection import verify_connectivity; print('✅' if verify_connectivity() else '❌')"
```

### Issue: "Module not found: langchain"

**Solution**: Install dependencies
```bash
pip install langchain langchain-google-vertexai langchain-neo4j langchain-community langchain-core
```

### Issue: Tests fail

**Common fixes**:
```bash
# Reinstall dependencies
pip install -r requirements.txt --upgrade

# Clear cache
pytest --cache-clear

# Run specific failing test with verbose output
pytest tests/unit/test_name.py::test_function -vv
```

---

## 📊 API Endpoints Summary

### API Service (Port 8000)
- `POST /api/tenants` - Create tenant
- `POST /api/schema/entity-types` - Define entity schema
- `POST /api/dynamic/{tenant}/{type}` - Create entity
- `GET /api/dynamic/{tenant}/{type}` - List entities
- `POST /api/relationships` - Create relationship
- `POST /api/dynamic/{tenant}/{type}/query` - Query entities

### AI Service (Port 8001)
- `POST /ai/cypher-qa/query` - Natural language query
- `GET /ai/cypher-qa/examples` - Example questions
- `POST /ai/knowledge-graph/extract/text` - Extract from text
- `POST /ai/knowledge-graph/query/{graph_id}` - Query KG
- `POST /ai/chat/sessions` - Create chat
- `POST /ai/chat/messages` - Send message
- `GET /ai/mcp/tools` - List AI tools
- `POST /ai/mcp/execute` - Execute tool

---

## 🎯 Next Steps

1. **Customize for your use case** - Define your entity schemas
2. **Load data** - Import your existing data
3. **Train AI** - Add domain-specific knowledge
4. **Integrate** - Connect to your existing systems
5. **Scale** - Deploy to production

---

## 📚 Additional Resources

- **README.md** - Project overview
- **API Docs** - http://localhost:8000/docs (when running)
- **AI Docs** - http://localhost:8001/docs (when running)
- **Test Suite** - `pytest --verbose`

---

**That's it! One guide for everything.** 🚀

