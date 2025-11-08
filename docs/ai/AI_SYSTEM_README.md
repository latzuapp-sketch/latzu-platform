# 🧠 Latzu AI System - Complete Documentation

**Comprehensive AI-Powered Knowledge Management Platform**

---

## 📚 Documentation Index

This repository contains comprehensive documentation for the Latzu AI System:

### 1. **[AI_SYSTEM_ANALYSIS.md](./AI_SYSTEM_ANALYSIS.md)** ⭐ START HERE
   - **Complete system analysis** (88 pages)
   - Architecture layers and components
   - Data flow diagrams
   - Redundancy analysis
   - Optimization recommendations
   - File reference guide

   **Read this first for a complete understanding of the system.**

### 2. **[AI_ARCHITECTURE_DIAGRAM.md](./AI_ARCHITECTURE_DIAGRAM.md)**
   - **Visual architecture diagrams**
   - Component interaction flows
   - Data flow visualizations
   - Service dependency graphs
   - Design patterns used

   **Use this for visual understanding and onboarding.**

### 3. **[OPTIMIZATION_IMPLEMENTATION_GUIDE.md](./OPTIMIZATION_IMPLEMENTATION_GUIDE.md)**
   - **Concrete implementation code**
   - Priority-based roadmap
   - Quick wins (1-2 days)
   - High-impact optimizations
   - Production-ready code examples

   **Follow this to implement improvements.**

---

## 🎯 Quick Start

### What Is This System?

Latzu AI is a **multi-modal AI platform** that combines:

1. **Interactive Chat** - Conversational AI with multi-step flows
2. **Knowledge Extraction** - Automatically extract structured knowledge from text
3. **Natural Language Queries** - Ask questions in plain English, get answers from your data
4. **Tool Orchestration** - MCP (Model Context Protocol) for extensible tool execution
5. **Auto-Optimization** - Analyzes usage and suggests improvements

### Technology Stack

- **AI/LLM**: Google Gemini 2.0 Flash (via Vertex AI)
- **Database**: Neo4j (graph database)
- **Framework**: FastAPI (async Python)
- **Embeddings**: Vertex AI text-embedding-gecko
- **LangChain**: For pre-built AI chains

---

## 🏗️ System Architecture (High-Level)

```
┌──────────────────────────────────────────────────────────────┐
│                        CLIENT/USER                           │
└──────────────┬───────────────────────────────────────────────┘
               │
               ▼
┌──────────────────────────────────────────────────────────────┐
│                     FASTAPI ROUTERS                          │
│  • Chat  • MCP  • Cypher QA  • Optimization  • Metrics      │
└──────────────┬───────────────────────────────────────────────┘
               │
               ▼
┌──────────────────────────────────────────────────────────────┐
│                   BUSINESS SERVICES                          │
│  • ChatService  • KnowledgeExtraction  • CypherQA          │
│  • MCPService  • OptimizationService  • Interaction         │
└──────────────┬───────────────────────────────────────────────┘
               │
        ┌──────┴──────┬──────────────┐
        ▼             ▼              ▼
┌──────────────┐ ┌──────────┐ ┌──────────────┐
│ Vertex AI    │ │ Neo4j    │ │ LangChain    │
│ (Gemini)     │ │ Graph DB │ │ Integration  │
└──────────────┘ └──────────┘ └──────────────┘
```

---

## 🔑 Key Features

### 1. Intelligent Document Classification

The system automatically detects document types and routes to specialized extractors:

- **📖 Narrative** (stories, novels) → Timeline + characters + events
- **🎯 Strategy Guides** (Art of War, 48 Laws) → Principles + metadata + cross-references
- **🔧 Technical** (API docs, manuals) → Components + hierarchies
- **📝 Other** → Standard SPO (Subject-Predicate-Object) triples

### 2. Advanced Knowledge Extraction

**Three Specialized Extractors:**

#### A. Incremental Narrative Extractor
- **For**: Fiction, novels, stories
- **Output**: NarrativeGraph with:
  - Characters (with aliases, roles, relationships)
  - Timeline events with semantic relations (`CAUSES`, `TRIGGERS`, `LEADS_TO`)
  - Character interactions (`LOVES`, `HATES`, `HELPS`, `SUSPECTS`)
  - Locations, themes
- **Key Feature**: Uses accumulated context to avoid duplicates
  - "Raskolnikov" already known → "Rodion" becomes alias, not new character

#### B. Informative Book Extractor
- **For**: Strategy guides, self-help, practical manuals
- **Output**: InformativeBookGraph with:
  - Hierarchical structure (Book → Chapter → Principle)
  - Rich metadata per principle:
    - `difficulty`: 1-10
    - `actionability`: 1-10
    - `when_to_apply` / `when_not_to_apply`
    - `how_to_apply` (step-by-step)
    - Historical examples
    - Modern applications
    - Psychological basis
  - Cross-chapter semantic connections
  - Concept clusters
- **Key Feature**: Hybrid structure (hierarchy + semantic network)

#### C. Standard Extractor
- **For**: Generic documents
- **Output**: KnowledgeGraph with SPO triples

### 3. Natural Language to Cypher (Text-to-Query)

Ask questions in plain English, get answers from your Neo4j database:

```
Question: "Who are the main characters in the story?"
    ↓
LLM generates Cypher:
    MATCH (ng:NarrativeGraph {graph_id: $graph_id})
    -[:HAS_CHARACTER]->(c:Character)
    RETURN c.name, c.role
    ↓
Execute on Neo4j
    ↓
LLM synthesizes answer:
    "The main characters are Raskolnikov (protagonist),
     Sonya (supporting character), ..."
```

**Features**:
- 15 pre-built example queries in prompt
- Automatic tenant isolation (`tenant_id`, `graph_id`)
- Safety rules (LIMIT, no embedding returns)
- Handles narrative, informative, and generic graphs

### 4. Interactive Chat with Flows

**Conversational flows** for multi-step interactions:

```python
flow = FlowBuilder("user_onboarding")
    .add_question("user_name", "What's your name?")
    .add_decision("user_role", "What's your role?", {
        "developer": "technical_preferences",
        "manager": "business_preferences"
    })
    .add_question("technical_preferences", "Which languages?")
    .build()
```

**Features**:
- Session management (in-memory + Neo4j)
- Flow state tracking
- Input validation
- Context-aware responses
- Automatic data persistence

### 5. MCP (Model Context Protocol) - Tool System

**Extensible tool orchestration**:

```python
@mcp_tool(
    tool_id="send_email",
    name="Send Email",
    description="Send email to user",
    tool_type=MCPToolType.API_CALL,
    required_permissions=["email.send"]
)
async def send_email(context: MCPContext, parameters: dict):
    recipient = parameters["recipient"]
    # ... send email
    return {"status": "sent"}
```

**Default Tools**:
- `query_database` - Execute Cypher queries
- `create_entity` - Create dynamic entities
- `validate_data` - JSON schema validation
- `transform_data` - Data transformations

---

## 📊 System Statistics

### Code Metrics
- **Total Services**: 23
- **API Routers**: 6
- **AI Models**: 3 (Gemini 2.0, Text Embedding, GraphCypher)
- **Document Types**: 11 supported
- **Extraction Strategies**: 3 specialized + 1 fallback
- **Lines of Prompt Engineering**: 800+

### Complexity Analysis

| Component | Lines | Complexity | Notes |
|-----------|-------|------------|-------|
| **Cypher QA** | 486 | High | 280 lines for prompt template |
| **Incremental Narrative** | 643 | High | Context management |
| **Informative Book** | 727 | Very High | Richest metadata |
| **Knowledge Extraction** | 423 | Medium | Orchestrator |
| **Chat Service** | 496 | Medium | Flow management |
| **MCP Service** | 229 | Low | Clean registry |

---

## 🎓 How the System Works

### Example 1: Extract Knowledge from "The Art of War"

```
1. User uploads text via API
      ↓
2. DocumentClassifier analyzes
      "Contains strategic principles, war tactics..."
      → Type: STRATEGY_GUIDE
      ↓
3. Routes to InformativeBookExtractor
      ↓
4. Detector finds structure: "I - Laying Plans", "II - Waging War"
      ↓
5. Process each chapter:
      For "I - Laying Plans":
         Extract principles:
            - "All warfare is based on deception"
            - difficulty: 3/10
            - actionability: 8/10
            - applies_to: [strategy, business, personal]
            - when_to_apply: ["competitive situations", ...]
            - how_to_apply: ["Step 1: ...", "Step 2: ..."]
      ↓
6. Create cross-chapter connections:
      (Principle in Ch.2)-[:BUILDS_UPON]->(Principle in Ch.1)
      ↓
7. Save to Neo4j with embeddings
      ↓
8. Return InformativeBookGraph
```

**Result in Neo4j**:
```cypher
(InformativeBook {title: "The Art of War"})
  -[:HAS_CHAPTER]->(Chapter {number: 1, title: "I - Laying Plans"})
    -[:CONTAINS]->(Principle {
        title: "All warfare is based on deception",
        core_idea: "Hide your true intentions",
        difficulty: 3,
        actionability: 8,
        applies_to: ["strategy", "business"],
        ...
    })
```

**Query with Natural Language**:
```
Question: "What are the key principles about deception?"
    ↓
Generated Cypher:
    MATCH (p:Principle)
    WHERE p.graph_id = $graph_id
      AND p.tenant_id = $tenant_id
      AND toLower(p.title) CONTAINS "deception"
    RETURN p.title, p.core_idea, p.how_to_apply
    ↓
Answer: "The key principle about deception is..."
```

---

### Example 2: Chat with Flow

```
User: "I want to create a user profile"
    ↓
ChatService detects intent, starts onboarding_flow
    ↓
Bot: "Welcome! What's your name?"
User: "John Doe"
    ↓
Bot: "What's your primary role? (developer/manager/analyst)"
User: "developer"
    ↓
Bot: "Great! Which programming languages do you work with?"
User: "Python, JavaScript"
    ↓
Flow complete → Save to Neo4j:
    CREATE (u:User {
        name: "John Doe",
        role: "developer",
        languages: ["Python", "JavaScript"]
    })
    ↓
Bot: "Perfect! Your profile is set up. ✓"
```

---

## ✅ Strengths of the System

1. **Intelligent & Adaptive**
   - Auto-detects document types
   - Uses specialized extractors
   - Context-aware processing

2. **Rich Knowledge Extraction**
   - Semantic relationships (not generic)
   - Comprehensive metadata
   - Cross-references and clustering

3. **Natural Language Interface**
   - Text-to-Cypher translation
   - 15 example queries
   - Safe execution (tenant isolation)

4. **Modular & Extensible**
   - Clear separation of concerns
   - MCP tool system for extensions
   - Easy to add new extractors

5. **Production-Ready Features**
   - Multi-tenancy built-in
   - Error handling
   - Interaction tracking
   - Auto-optimization suggestions

---

## ⚠️ Areas for Improvement (See Optimization Guide)

### 1. Performance
- **Issue**: No LLM query caching
- **Impact**: Repeated queries → expensive LLM calls
- **Solution**: Add Redis cache (see optimization guide)
- **Expected**: 30-50% cost reduction

### 2. Scalability
- **Issue**: Synchronous extraction (blocks)
- **Impact**: Large documents timeout
- **Solution**: Background jobs (Celery)
- **Expected**: Handle 10x larger documents

### 3. Code Quality
- **Issue**: JSON parsing duplicated 6+ times
- **Impact**: Maintenance burden
- **Solution**: Extract to shared utility
- **Expected**: 20% code reduction

### 4. Monitoring
- **Issue**: Basic logging only
- **Impact**: Hard to debug in production
- **Solution**: Add Prometheus metrics
- **Expected**: Production observability

---

## 🚀 Getting Started

### 1. Read the Documentation

1. **[AI_SYSTEM_ANALYSIS.md](./AI_SYSTEM_ANALYSIS.md)** - Complete understanding
2. **[AI_ARCHITECTURE_DIAGRAM.md](./AI_ARCHITECTURE_DIAGRAM.md)** - Visual reference
3. **[OPTIMIZATION_IMPLEMENTATION_GUIDE.md](./OPTIMIZATION_IMPLEMENTATION_GUIDE.md)** - Implement improvements

### 2. Set Up Environment

```bash
# Install dependencies
pip install -r requirements.txt

# Set up .env
cp env.template .env

# Add your API key
GEMINI_API_KEY=your-key-here
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your-password
```

### 3. Start Services

```bash
# Start Neo4j
docker-compose up -d neo4j

# Start FastAPI
uvicorn apps.ai.main:app --reload --port 8001

# (Optional) Start Redis
docker run -d -p 6379:6379 redis:alpine

# (Optional) Start Celery worker
celery -A apps.ai.tasks.celery_app worker --loglevel=info
```

### 4. Test the System

```bash
# Health check
curl http://localhost:8001/health

# Create chat session
curl -X POST http://localhost:8001/ai/chat/sessions \
  -H "Content-Type: application/json" \
  -d '{"tenant_id": "demo"}'

# Send message
curl -X POST http://localhost:8001/ai/chat/messages \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "<session_id>",
    "tenant_id": "demo",
    "message": "Hello!"
  }'

# Extract knowledge (example in examples/knowledge_graph_demo.py)
python examples/knowledge_graph_demo.py

# Query with natural language
curl -X POST http://localhost:8001/ai/cypher-qa/query \
  -H "Content-Type: application/json" \
  -d '{
    "question": "Who are the main characters?",
    "graph_id": "<graph_id>",
    "tenant_id": "demo"
  }'
```

---

## 📈 Next Steps

### Immediate (This Week)
1. ✅ Read complete documentation
2. ✅ Understand system architecture
3. ⏭️ Implement Quick Wins from optimization guide
4. ⏭️ Test cache performance

### Short-Term (This Month)
1. ⏭️ Deploy Redis caching
2. ⏭️ Add background job processing
3. ⏭️ Implement Prometheus metrics
4. ⏭️ Load testing

### Long-Term (Next Quarter)
1. ⏭️ Advanced caching strategies
2. ⏭️ A/B testing for prompts
3. ⏭️ Auto-scaling infrastructure
4. ⏭️ Multi-region deployment

---

## 📞 Support & Resources

### Documentation Files
- `AI_SYSTEM_ANALYSIS.md` - Complete system analysis
- `AI_ARCHITECTURE_DIAGRAM.md` - Visual diagrams
- `OPTIMIZATION_IMPLEMENTATION_GUIDE.md` - Implementation code
- `AI_SYSTEM_README.md` - This file (overview)

### Code Locations
```
apps/ai/
├─ main.py                    # Entry point
├─ routers/                   # API endpoints
├─ services/                  # Business logic
├─ models/                    # Data structures
└─ tasks/                     # Background jobs

core/
├─ db/                        # Neo4j connection
└─ services/                  # Core services

shared/
├─ config/                    # Settings
├─ logging/                   # Logging
└─ utils/                     # Utilities
```

### Key Files by Feature

**Chat System**:
- `apps/ai/routers/chat.py`
- `apps/ai/services/chat_service.py`
- `apps/ai/models/chat.py`

**Knowledge Extraction**:
- `apps/ai/services/knowledge_extraction.py` (orchestrator)
- `apps/ai/services/document_classifier.py` (type detection)
- `apps/ai/services/incremental_narrative_extractor.py` (narratives)
- `apps/ai/services/informative_book_extractor.py` (guides)

**Natural Language Queries**:
- `apps/ai/services/cypher_qa_service.py`
- `apps/ai/routers/cypher_qa.py`

**AI Integration**:
- `apps/ai/services/vertex_ai_client.py` (Gemini API)
- `apps/ai/services/langchain_integration.py` (LangChain)
- `apps/ai/services/ai_provider.py` (unified interface)

---

## 🎯 Summary

The Latzu AI System is a **sophisticated, production-ready AI platform** with:

✅ **Intelligent document processing** (3 specialized extractors)
✅ **Natural language queries** (Text-to-Cypher)
✅ **Interactive chat** (with flows)
✅ **Tool orchestration** (MCP)
✅ **Multi-tenancy** (built-in)
✅ **Rich knowledge graphs** (semantic relations + metadata)

The system is **well-architected** with clear separation of concerns and modular design. The main opportunities for improvement are:

1. **Caching** (30-50% cost savings)
2. **Background processing** (scalability)
3. **Code deduplication** (maintenance)
4. **Monitoring** (observability)

All improvements are documented with **production-ready code** in the optimization guide.

---

**Start with**: [AI_SYSTEM_ANALYSIS.md](./AI_SYSTEM_ANALYSIS.md)
**Then read**: [AI_ARCHITECTURE_DIAGRAM.md](./AI_ARCHITECTURE_DIAGRAM.md)
**Implement**: [OPTIMIZATION_IMPLEMENTATION_GUIDE.md](./OPTIMIZATION_IMPLEMENTATION_GUIDE.md)

---

**Happy coding! 🚀**

