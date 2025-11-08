# 🧠 Latzu Platform - AI-Powered Knowledge Management System

**Advanced AI platform combining dynamic entities, knowledge graphs, natural language querying, and intelligent automation.**

---

## ⚡ Quick Start

### 1. **Read This First**
📖 **[START_HERE.md](./START_HERE.md)** - Complete documentation index and quick start guide

### 2. **Run the Complete Test**
```bash
./testing/test_puentes_grua_complete.sh
```

Creates a complete business system (Puentes Grúa VZ) with 6 entity types, 11 records, and 40+ automated tests.

### 3. **Explore the System**
- **API Docs**: http://localhost:8000/docs
- **AI Docs**: http://localhost:8001/docs
- **Neo4j Browser**: http://localhost:7474

---

## 🎯 What Is This?

Latzu is a **multi-modal AI platform** that enables:

- **Dynamic Entity System** - Create any data model without coding
- **AI-Powered Chat** - Conversational AI with multi-step flows
- **Knowledge Extraction** - Automatically extract structured knowledge from text
- **Natural Language Queries** - Ask questions in plain language, query Neo4j
- **MCP Tools** - Extensible tool orchestration system
- **Auto-Optimization** - Analyzes usage and suggests improvements

---

## 🏗️ Technology Stack

- **AI/LLM**: Google Gemini 2.0 Flash
- **Database**: Neo4j (graph database)
- **Framework**: FastAPI (async Python)
- **Embeddings**: Vertex AI text-embedding-gecko
- **LangChain**: GraphCypherQAChain for NL queries

---

## 📂 Project Structure

```
latzu_platform/
├── 📁 apps/
│   ├── api/          # Dynamic Entity API (port 8000)
│   └── ai/           # AI Services (port 8001)
│       ├── core/      # Flow builders
│       ├── models/    # Data structures
│       ├── routers/   # API endpoints
│       └── services/  # Business logic
│           ├── ai/           # AI core (LLM, embeddings)
│           ├── extraction/   # Knowledge extractors
│           ├── optimization/ # Cost & performance optimization
│           ├── interactive/  # Learning & exploration
│           ├── chat/         # Chat services
│           ├── query/        # Natural language queries
│           └── tools/        # MCP tools
│
├── 📁 core/          # Shared core services
│   ├── db/           # Neo4j connection
│   └── services/     # Dynamic entities, meta-schema
│
├── 📁 shared/        # Shared utilities
│   ├── config/       # Settings
│   ├── logging/      # Logging
│   └── utils/        # Validators, helpers
│
├── 📁 docs/          # All Documentation
│   ├── ai/           # AI system docs
│   ├── api/          # API reference
│   ├── testing/      # Test guides
│   ├── deployment/   # AWS, Azure configs
│   └── guides/       # User guides
│
├── 📁 testing/       # Test scripts
├── 📁 deployment/    # Docker, env configs
├── 📁 samples/       # Sample text files
├── 📁 scripts/       # Utility scripts
├── 📁 examples/      # Demo examples
└── 📁 tests/         # Unit & integration tests
```

---

## 🚀 Getting Started

### Prerequisites

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Set up environment
cp deployment/env.template .env
# Edit .env with your API keys

# 3. Start Neo4j
docker-compose -f deployment/docker-compose.yml up -d neo4j
```

### Start Services

```bash
# Terminal 1: API Service
uvicorn apps.api.main:app --reload

# Terminal 2: AI Service
uvicorn apps.ai.main:app --reload --port 8001
```

### Run Tests

```bash
# Complete business system test
./testing/test_puentes_grua_complete.sh

# Or run pytest
pytest tests/
```

---

## 📚 Documentation

### For Everyone
- **[START_HERE.md](./START_HERE.md)** - Master index and quick start ⭐

### For Understanding the AI System
- **[docs/ai/AI_SYSTEM_README.md](./docs/ai/AI_SYSTEM_README.md)** - AI system overview
- **[docs/ai/AI_SYSTEM_ANALYSIS.md](./docs/ai/AI_SYSTEM_ANALYSIS.md)** - Deep technical analysis (88 pages)
- **[docs/ai/AI_ARCHITECTURE_DIAGRAM.md](./docs/ai/AI_ARCHITECTURE_DIAGRAM.md)** - Visual diagrams

### For Optimization
- **[docs/ai/OPTIMIZATION_IMPLEMENTATION_GUIDE.md](./docs/ai/OPTIMIZATION_IMPLEMENTATION_GUIDE.md)** - Production-ready optimization code

### For API Development
- **[docs/api/API_ENDPOINTS_REFERENCE.md](./docs/api/API_ENDPOINTS_REFERENCE.md)** - Complete API reference

### For Testing
- **[docs/testing/PUENTES_GRUA_TEST_GUIDE.md](./docs/testing/PUENTES_GRUA_TEST_GUIDE.md)** - Business system test guide
- **[docs/testing/TEST_TROUBLESHOOTING.md](./docs/testing/TEST_TROUBLESHOOTING.md)** - Debugging guide

### Summary
- **[docs/COMPLETE_SUMMARY.md](./docs/COMPLETE_SUMMARY.md)** - Everything we accomplished
- **[docs/BUGS_FIXED.md](./docs/BUGS_FIXED.md)** - Bugs found and fixed

---

## 🎯 Key Features

### 1. Dynamic Entity System
Create any data model without code:
```python
POST /api/schema/{tenant}/entities
# Define schema once, use forever
```

### 2. Knowledge Extraction
Intelligent extraction with 3+ specialized extractors:
- **Narrative**: Stories with timeline, characters, events
- **Informative**: Strategy guides with rich metadata
- **Universal**: Works for any content type
- **Ultra**: Advanced literary analysis

### 3. Natural Language Queries
Ask in plain language, get Cypher queries automatically:
```
"Who are the main characters?" → Cypher → Answer
```

### 4. AI Chat
Conversational AI with flows and context management

### 5. MCP Tools
Extensible tool execution system with permissions

---

## 🔧 Development

### Running Locally

```bash
# Install dependencies
pip install -r requirements.txt

# Activate virtual environment
source venv/bin/activate

# Start services (see above)
```

### Environment Variables

```bash
# Required
GEMINI_API_KEY=your-key-here
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your-password

# Optional
REDIS_URL=redis://localhost:6379
```

---

## 📊 System Status

✅ **Backend**: Production-ready
✅ **AI Services**: Fully integrated
✅ **Testing**: 40+ automated tests
✅ **Documentation**: 250+ pages
⏭️ **Frontend**: Next phase

---

## 🤝 Contributing

1. Read **[START_HERE.md](./START_HERE.md)**
2. Check **[docs/ai/AI_SYSTEM_ANALYSIS.md](./docs/ai/AI_SYSTEM_ANALYSIS.md)** for architecture
3. Run tests: `pytest tests/`
4. Follow coding standards in documentation

---

## 📝 License

See [LICENSE](./LICENSE) file.

---

## 📞 Support

- **Documentation**: See `docs/` folder
- **Issues**: Found and fixed - see `docs/BUGS_FIXED.md`
- **API Reference**: See `docs/api/API_ENDPOINTS_REFERENCE.md`

---

**For complete documentation, start with [START_HERE.md](./START_HERE.md)** 🚀
