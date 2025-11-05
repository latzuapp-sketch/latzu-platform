# 🚀 Latzu Platform

**Complete Dynamic Entity System + Advanced AI with Neo4j Knowledge Graphs**

A production-ready platform combining:
- **Dynamic Entity System** - Schema-less, multi-tenant entities with Neo4j
- **AI Features** - Text-to-Cypher, knowledge graph extraction, interactive chat, MCP tools

---

## ⚡ Quick Start (5 Minutes)

### 1. Setup
```bash
# Clone and configure
cp env.template .env

# Add your credentials to .env:
# NEO4J_URI=neo4j+s://your-instance.databases.neo4j.io
# NEO4J_USER=neo4j
# NEO4J_PASSWORD=your-password
# GEMINI_API_KEY=your-api-key

# Install dependencies
pip install -r requirements.txt
# OR: poetry install
```

### 2. Start Services
```bash
# Terminal 1: API Service
uvicorn apps.api.main:app --reload --port 8000

# Terminal 2: AI Service
uvicorn apps.ai.main:app --reload --port 8001
```

### 3. Test Everything
```bash
# Run complete system test
./test_complete_system.sh

# OR run unit tests
pytest
```

**✅ Done! System is ready.**

---

## 📚 Documentation

**Main Guide** - Everything in one place:
- **[COMPLETE_SYSTEM_GUIDE.md](COMPLETE_SYSTEM_GUIDE.md)** ← **START HERE**

Additional Resources:
- **[PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md)** - Code organization
- **[docs/AI_GUIDE.md](docs/AI_GUIDE.md)** - AI features reference
- **API Docs**: http://localhost:8000/docs (when running)
- **AI Docs**: http://localhost:8001/docs (when running)

---

## 🎯 What Can It Do?

### Dynamic Entities
- Create any entity type on-the-fly
- Multi-tenant support
- Dynamic relationships
- Custom validation rules
- Audit logging

### AI Features  
- **Text-to-Cypher** - Ask questions in natural language, get database queries
- **Knowledge Graphs** - Extract entities and relationships from text/books
- **Interactive Chat** - Conversational AI with context
- **MCP Tools** - AI can execute database queries, create entities, validate data
- **Pattern Analysis** - Automatic optimization suggestions

### Example Use Cases
```bash
# Create dynamic entities
curl -X POST http://localhost:8000/api/dynamic/my-tenant/Product \
  -d '{"data": {"name": "Laptop", "price": 999}}'

# Ask questions about your data
curl -X POST http://localhost:8001/ai/cypher-qa/query \
  -d '{"question": "Show me all products under $1000"}'

# Extract knowledge from text
curl -X POST http://localhost:8001/ai/knowledge-graph/extract/text \
  -d '{"text": "Apple was founded by Steve Jobs..."}'
```

---

## 🧪 Testing

```bash
# Complete integration test
./test_complete_system.sh

# Unit tests only
pytest

# Specific tests
pytest tests/unit/test_langchain_integration.py -v
```

**All tests pass:** 51/51 unit tests ✅

---

## 🏗️ Architecture

```
Latzu Platform
├── apps/
│   ├── api/          # REST API (Dynamic Entities)
│   │   ├── routers/  # Entity, Schema, Relationship endpoints
│   │   └── main.py
│   └── ai/           # AI Services
│       ├── routers/  # Chat, MCP, Cypher QA endpoints
│       ├── services/ # AI logic, LangChain integration
│       └── main.py
├── core/
│   ├── db/           # Neo4j connection
│   └── services/     # Business logic
├── shared/
│   ├── config/       # Settings management
│   └── logging/      # Structured logging
└── tests/            # Test suite
```

---

## 🚀 Features

### ✅ Working Now
- Dynamic Entity System (fully functional)
- Text-to-Cypher (natural language queries)
- Knowledge Graph Extraction (from text/files)
- Interactive Chat with Context
- MCP Tool Architecture
- Embedding Generation
- Pattern Analysis & Optimization

### 🔜 Coming Soon
- Vector Search (semantic similarity)
- RAG (Retrieval Augmented Generation)
- Advanced query validation

---

## 📊 Status

- **Tests**: 51/51 passing ✅
- **Coverage**: Core features tested
- **Production**: Ready for use
- **Neo4j**: Cloud (Aura) & Local supported
- **AI**: Gemini/Vertex AI integrated

---

## 💡 Need Help?

1. **Setup Issues**: See [COMPLETE_SYSTEM_GUIDE.md](COMPLETE_SYSTEM_GUIDE.md)
2. **API Reference**: http://localhost:8000/docs
3. **AI Features**: http://localhost:8001/docs
4. **Run Tests**: `./test_complete_system.sh`

---

**Start here:** [COMPLETE_SYSTEM_GUIDE.md](COMPLETE_SYSTEM_GUIDE.md) 🚀

---

## 🛠️ Development

```bash
# Run tests
pytest

# Specific test
pytest tests/unit/test_langchain_integration.py -v

# With coverage
pytest --cov=apps --cov=core

# Integration test
./test_complete_system.sh
```

---

## 💻 Tech Stack

- **Backend**: FastAPI + Python 3.12
- **Database**: Neo4j (Graph Database)
- **AI**: Google Gemini/Vertex AI + LangChain
- **Validation**: Pydantic
- **Async**: Python asyncio
- **Testing**: Pytest

---

## 🤝 Contributing

1. Fork the repository
2. Create feature branch: `git checkout -b feature/amazing-feature`
3. Commit changes: `git commit -m 'Add amazing feature'`
4. Push to branch: `git push origin feature/amazing-feature`
5. Open Pull Request

---

## 📝 License

MIT License - See [LICENSE](LICENSE)

---

**Production-ready AI + Dynamic Entity Platform** 🚀

**Get Started:** [COMPLETE_SYSTEM_GUIDE.md](COMPLETE_SYSTEM_GUIDE.md)
