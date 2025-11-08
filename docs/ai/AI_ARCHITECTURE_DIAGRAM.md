# 🏗️ Latzu AI System - Visual Architecture

## System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           CLIENT / USER                                     │
│              (Web App, API Client, CLI, Mobile App)                        │
└────────────────────────────────┬────────────────────────────────────────────┘
                                 │
                                 │ HTTP/REST
                                 ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                        FASTAPI APPLICATION                                  │
│                          (apps/ai/main.py)                                  │
└─────────────────────────────────────────────────────────────────────────────┘
                                 │
                ┌────────────────┼────────────────┐
                │                │                │
                ▼                ▼                ▼
┌───────────────────┐  ┌─────────────────┐  ┌────────────────┐
│  CHAT ROUTER      │  │  MCP ROUTER     │  │ CYPHER QA      │
│  /ai/chat         │  │  /ai/mcp        │  │ /ai/cypher-qa  │
└────────┬──────────┘  └────────┬────────┘  └────────┬───────┘
         │                      │                     │
         │                      │                     │
         ▼                      ▼                     ▼
┌───────────────────┐  ┌─────────────────┐  ┌────────────────┐
│  ChatService      │  │  MCPService     │  │ CypherQAService│
│                   │  │                 │  │                │
│ • Session mgmt    │  │ • Tool registry │  │ • NL to Cypher │
│ • Flow control    │  │ • Permission    │  │ • LangChain    │
│ • Context aware   │  │ • Execution     │  │ • Query gen    │
└────────┬──────────┘  └────────┬────────┘  └────────┬───────┘
         │                      │                     │
         └──────────────────────┼─────────────────────┘
                                │
                  ┌─────────────┼─────────────┐
                  │             │             │
                  ▼             ▼             ▼
        ┌──────────────┐  ┌──────────┐  ┌──────────────┐
        │ AIProvider   │  │ Embedding│  │ LangChain    │
        │              │  │ Service  │  │ Integration  │
        │ • Response   │  │          │  │              │
        │   generation │  │ • Vector │  │ • LLM wrap   │
        │ • Context    │  │   embed  │  │ • Neo4j wrap │
        └──────┬───────┘  └─────┬────┘  └──────┬───────┘
               │                │               │
               ▼                ▼               ▼
        ┌──────────────────────────────────────────┐
        │       Vertex AI Client                   │
        │   (vertex_ai_client.py)                  │
        │                                          │
        │  • Gemini API wrapper                    │
        │  • JSON parsing                          │
        │  • Simple auth (API key)                 │
        └──────────────┬───────────────────────────┘
                       │
                       │ API Calls
                       ▼
        ┌──────────────────────────────────────────┐
        │      GOOGLE VERTEX AI / GEMINI           │
        │                                          │
        │  • Gemini 2.0 Flash (LLM)                │
        │  • Text Embedding Gecko (vectors)        │
        └──────────────────────────────────────────┘


        ┌───────────────────────────────────────────────────────────┐
        │          KNOWLEDGE EXTRACTION PIPELINE                    │
        └───────────────────────────────────────────────────────────┘
                       │
                       │ Text Document
                       ▼
        ┌──────────────────────────────────────────┐
        │   DocumentClassifier                     │
        │   • LLM analysis                         │
        │   • Heuristic fallback                   │
        │   • Type detection                       │
        └──────────────┬───────────────────────────┘
                       │
        ┌──────────────┼──────────────┬─────────────────┐
        │              │              │                 │
        ▼              ▼              ▼                 ▼
┌──────────────┐ ┌─────────────┐ ┌────────────┐ ┌────────────┐
│  NARRATIVE   │ │ INFORMATIVE │ │ TECHNICAL  │ │  STANDARD  │
│  Extractor   │ │ BOOK        │ │ Hierarchy  │ │  SPO       │
│              │ │ Extractor   │ │            │ │  Triples   │
│ • Characters │ │             │ │ • Modules  │ │            │
│ • Events     │ │ • Chapters  │ │ • APIs     │ │ • Generic  │
│ • Timeline   │ │ • Principles│ │ • Flow     │ │   triples  │
│ • Locations  │ │ • Metadata  │ │            │ │            │
│ • Semantic   │ │ • Cross-ref │ │            │ │            │
│   relations  │ │ • Clusters  │ │            │ │            │
└──────┬───────┘ └──────┬──────┘ └─────┬──────┘ └─────┬──────┘
       │                │              │              │
       └────────────────┼──────────────┴──────────────┘
                        │
                        │ Save to Neo4j
                        ▼
        ┌──────────────────────────────────────────┐
        │            NEO4J GRAPH DATABASE          │
        │                                          │
        │  Nodes:                                  │
        │  • NarrativeGraph                        │
        │    └─ Character, TimelineEvent           │
        │  • InformativeBook                       │
        │    └─ Chapter, Principle                 │
        │  • KnowledgeGraph                        │
        │    └─ KGEntity                           │
        │  • ChatSession, ChatMessage              │
        │                                          │
        │  Relationships:                          │
        │  • CHARACTER_RELATION (LOVES, HATES...)  │
        │  • EVENT_RELATION (CAUSES, TRIGGERS...)  │
        │  • SEMANTIC_LINK (BUILDS_UPON...)        │
        │  • RELATES_TO (generic)                  │
        └──────────────────────────────────────────┘


        ┌───────────────────────────────────────────────────────────┐
        │          MCP TOOL EXECUTION                               │
        └───────────────────────────────────────────────────────────┘
                       │
                       │ Tool Request
                       ▼
        ┌──────────────────────────────────────────┐
        │   MCPRegistry (Singleton)                │
        │                                          │
        │  Tools:                                  │
        │  • query_database                        │
        │  • create_entity                         │
        │  • validate_data                         │
        │  • transform_data                        │
        │  • [Custom tools via @mcp_tool]          │
        └──────────────┬───────────────────────────┘
                       │
                       ▼
        ┌──────────────────────────────────────────┐
        │   MCPService                             │
        │   • Permission check                     │
        │   • Execute handler                      │
        │   • Track duration                       │
        │   • Return MCPResponse                   │
        └──────────────────────────────────────────┘


        ┌───────────────────────────────────────────────────────────┐
        │          TEXT-TO-CYPHER QUERY                             │
        └───────────────────────────────────────────────────────────┘
                       │
                       │ "Who are the main characters?"
                       ▼
        ┌──────────────────────────────────────────┐
        │   CypherQAService                        │
        │   • Build context (graph_id, tenant_id)  │
        │   • Create GraphCypherQAChain            │
        └──────────────┬───────────────────────────┘
                       │
                       ▼
        ┌──────────────────────────────────────────┐
        │   LangChain GraphCypherQAChain           │
        │                                          │
        │  Step 1: Generate Cypher                 │
        │    LLM + CYPHER_GENERATION_TEMPLATE      │
        │    → MATCH (ng:NarrativeGraph            │
        │         {graph_id: $graph_id})           │
        │       -[:HAS_CHARACTER]->(c)             │
        │       RETURN c.name, c.role              │
        │                                          │
        │  Step 2: Execute on Neo4j                │
        │    → [{name: "X", role: "Y"}, ...]       │
        │                                          │
        │  Step 3: Synthesize Answer               │
        │    LLM transforms results to NL          │
        │    → "The main characters are..."        │
        └──────────────────────────────────────────┘
```

---

## Data Flow: Knowledge Extraction

```
┌─────────────────────────────────────────────────────────────────┐
│                     PHASE 0: Classification                     │
└─────────────────────────────────────────────────────────────────┘

TEXT INPUT
    │
    ├─ Sample first 2000 words
    │
    ▼
DocumentClassifier
    │
    ├─ Analyze with LLM: "What type is this?"
    │  OR
    └─ Heuristics: Count keywords (estrategia, personaje, función...)
    │
    ▼
DocumentType + Confidence
    │
    ├─ NARRATIVE (0.95)
    ├─ STRATEGY_GUIDE (0.92)
    ├─ TECHNICAL (0.85)
    └─ OTHER (0.50)


┌─────────────────────────────────────────────────────────────────┐
│                   PHASE 1: Structure Detection                  │
└─────────────────────────────────────────────────────────────────┘

IF NARRATIVE:
    │
    ├─ Detect chapters: "CAPÍTULO I", "Chapter 1", etc.
    ├─ OR split by size (5000 chars)
    │
    ▼
    Sections: [
        {title: "Capítulo I", text: "...", number: 1},
        {title: "Capítulo II", text: "...", number: 2},
        ...
    ]

IF INFORMATIVE:
    │
    ├─ Detect structure: Laws (LEY 1, LEY 2) or Chapters
    │
    ▼
    Chapters: [
        {title: "LEY 1", text: "...", number: 1},
        {title: "II - Táctica", text: "...", number: 2},
        ...
    ]


┌─────────────────────────────────────────────────────────────────┐
│                PHASE 2: Incremental Extraction                  │
└─────────────────────────────────────────────────────────────────┘

FOR EACH SECTION/CHAPTER:
    │
    ├─ Build context summary from previous extractions
    │  Example context:
    │     "PERSONAJES YA IDENTIFICADOS:
    │      - raskolnikov (alias: rodion): protagonist
    │      - sonya: supporting
    │
    │      ÚLTIMOS 3 EVENTOS:
    │      - Raskolnikov commits the crime
    │      - He feels guilt and paranoia
    │      - Sonya reads to him"
    │
    ├─ Build prompt with context + current section
    │
    ▼
    LLM EXTRACTION
    │
    ├─ Extract NEW characters (check against context!)
    │  "Rodion" → recognized as alias of "Raskolnikov" (already known)
    │
    ├─ Extract NEW events
    │  With semantic relations:
    │     - relation_to_previous: "MOTIVATES"
    │     - plot_function: "rising_action"
    │
    ├─ Extract character interactions
    │  interaction_type: "CONFIDES_IN" (not generic "interacts")
    │
    ├─ Extract locations, themes (only if NEW)
    │
    ▼
    SAVE TO NEO4J IMMEDIATELY
    │
    ├─ CREATE (Character) nodes
    ├─ CREATE (TimelineEvent) nodes
    ├─ CREATE (Character)-[:CHARACTER_RELATION {type: "LOVES"}]->(Character)
    ├─ CREATE (Event)-[:EVENT_RELATION {type: "CAUSES"}]->(Event)
    │
    └─ Update accumulated context for next section


┌─────────────────────────────────────────────────────────────────┐
│               PHASE 3: Post-Processing                          │
└─────────────────────────────────────────────────────────────────┘

IF INFORMATIVE:
    │
    ├─ Create cross-chapter connections
    │  (Principle)-[:BUILDS_UPON]->(Principle)
    │  (Principle)-[:REQUIRES_KNOWLEDGE]->(Principle)
    │
    ├─ Create concept clusters
    │  Group by category:
    │     ConceptCluster("Strategy") → [Principle1, Principle2, ...]
    │     ConceptCluster("Tactics") → [Principle3, Principle4, ...]
    │
    └─ Save clusters to Neo4j

Generate embeddings (if available):
    │
    ├─ Batch generate for all entities
    │  entity_names = ["raskolnikov", "sonya", ...]
    │  embeddings = await embedding_service.generate_embeddings(entity_names)
    │
    └─ UPDATE entities SET embedding = $embedding
```

---

## Component Interaction: Chat Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                     CHAT INTERACTION FLOW                       │
└─────────────────────────────────────────────────────────────────┘

1. CREATE SESSION
   │
   User → POST /ai/chat/sessions {tenant_id, user_id}
   │
   ChatService.create_session()
   │
   ├─ Generate session_id (UUID)
   ├─ Create ChatSession object
   ├─ Store in memory: sessions[session_id] = session
   └─ Persist to Neo4j:
       CREATE (s:ChatSession {session_id: ...})
       MERGE (t:Tenant)-[:HAS_SESSION]->(s)
   │
   Return {session_id, tenant_id, created_at}


2. SEND MESSAGE (Regular Chat)
   │
   User → POST /ai/chat/messages {session_id, message}
   │
   ChatService.send_message()
   │
   ├─ Get session (from memory or Neo4j)
   ├─ Add user message to session
   │
   ├─ Check: Is user in a flow?
   │  NO → Continue to regular chat
   │
   ├─ _handle_regular_message()
   │  │
   │  ├─ Build context:
   │  │  {
   │  │    user_profile: session.context.user_profile,
   │  │    chat_history: last 10 messages
   │  │  }
   │  │
   │  ├─ AIProvider.generate_response(message, context)
   │  │  │
   │  │  ├─ Build full prompt with context
   │  │  ├─ VertexAIClient.generate(prompt)
   │  │  └─ Return AI response
   │  │
   │  ├─ Add assistant message to session
   │  └─ Persist messages to Neo4j
   │
   └─ Return ChatResponse {message, requires_input: false}


3. SEND MESSAGE (In Flow)
   │
   User → POST /ai/chat/messages {session_id, message: "John Doe"}
   │
   ChatService.send_message()
   │
   ├─ Get session
   ├─ Check: Is user in a flow?
   │  YES → Continue to flow handling
   │
   ├─ _handle_flow_message()
   │  │
   │  ├─ Get current_step from flow_context
   │  │  Example: step = "user_name" (from onboarding flow)
   │  │
   │  ├─ Validate input (if rules exist)
   │  │  validation_rules: {min_length: 2}
   │  │  "John Doe" → Valid ✓
   │  │
   │  ├─ Store collected data
   │  │  flow.collected_data["user_name"] = "John Doe"
   │  │
   │  ├─ Determine next step
   │  │  current_step.next_step = "user_role"
   │  │
   │  ├─ Get next_step
   │  │  next_step = FlowStep(
   │  │    step_id: "user_role",
   │  │    prompt: "What's your primary role?",
   │  │    ...
   │  │  )
   │  │
   │  ├─ Update flow context
   │  │  flow.current_step = "user_role"
   │  │
   │  ├─ Add assistant message (next question)
   │  └─ Persist messages
   │
   └─ Return ChatResponse {
       message: "What's your primary role?",
       requires_input: true,
       flow_step: next_step
     }


4. COMPLETE FLOW
   │
   User → POST /ai/chat/messages {session_id, message: "yes"}
   │  (on "confirm_creation" step)
   │
   ChatService.send_message()
   │
   ├─ _handle_flow_message()
   │  │
   │  ├─ Current step is last step (next_step = None)
   │  │
   │  ├─ Mark flow as completed
   │  │  flow.completed = true
   │  │
   │  ├─ _complete_flow(session, flow)
   │  │  │
   │  │  ├─ Check flow_id:
   │  │  │  "user_profile_collection" → _save_user_profile()
   │  │  │  "create_entity" → _save_generic_entity()
   │  │  │
   │  │  └─ Save collected data to Neo4j:
   │  │      MERGE (u:User {user_id: ...})
   │  │      SET u.name = $name,
   │  │          u.occupation = $occupation,
   │  │          u.interests = $interests,
   │  │          ...
   │  │
   │  └─ Return completion message
   │
   └─ Return ChatResponse {
       message: "Flow completed! ✓",
       requires_input: false
     }
```

---

## MCP Tool Execution Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                 MCP TOOL EXECUTION FLOW                         │
└─────────────────────────────────────────────────────────────────┘

REGISTRATION (At startup):
   │
   main.py → register_default_tools()
   │
   ├─ @mcp_tool decorator registers each tool:
   │  │
   │  ├─ query_database
   │  │  MCPRegistry.register_tool(
   │  │    tool_id="query_database",
   │  │    handler=query_database_func,
   │  │    tool_type=DATABASE_QUERY,
   │  │    required_permissions=["database.read"]
   │  │  )
   │  │
   │  ├─ create_entity
   │  ├─ validate_data
   │  └─ transform_data
   │
   └─ All tools now in global _registry


EXECUTION:
   │
   User → POST /ai/mcp/execute {
       tool_id: "query_database",
       tenant_id: "demo",
       parameters: {
           query: "MATCH (c:Character) RETURN c LIMIT 5"
       },
       permissions: ["database.read"]
   }
   │
   MCPService.execute_tool(MCPRequest)
   │
   ├─ Start timer
   │
   ├─ Get tool from registry
   │  tool = _registry.get_tool("query_database")
   │  If not found → Return error
   │
   ├─ Check if tool enabled
   │  If disabled → Return error
   │
   ├─ Check permissions
   │  required: ["database.read"]
   │  user has: ["database.read"] ✓
   │  If insufficient → Return error
   │
   ├─ Get handler
   │  handler = _registry.get_handler("query_database")
   │
   ├─ Execute handler
   │  result = await handler(context, parameters)
   │  │
   │  │ (Inside query_database handler)
   │  ├─ Add tenant filtering
   │  │  params["tenant_id"] = context.tenant_id
   │  │
   │  ├─ Execute on Neo4j
   │  │  result = await db.execute_query(query, params)
   │  │
   │  └─ Return {status: "success", records: [...], count: 5}
   │
   ├─ Calculate duration
   │  duration_ms = (time.time() - start_time) * 1000
   │
   └─ Return MCPResponse {
       tool_id: "query_database",
       success: true,
       result: {records: [...], count: 5},
       duration_ms: 123
     }


CUSTOM TOOL REGISTRATION:
   │
   # In your code:
   from apps.ai.services.mcp_service import mcp_tool

   @mcp_tool(
       tool_id="send_email",
       name="Send Email",
       description="Send email to user",
       tool_type=MCPToolType.API_CALL,
       required_permissions=["email.send"]
   )
   async def send_email(context: MCPContext, parameters: dict):
       recipient = parameters["recipient"]
       subject = parameters["subject"]
       body = parameters["body"]

       # Send email logic
       await email_service.send(recipient, subject, body)

       return {"status": "sent", "message_id": "..."}
   │
   # Tool automatically registered in global registry
   # Available at /ai/mcp/tools and /ai/mcp/execute
```

---

## Caching Strategy (Current vs Recommended)

```
┌─────────────────────────────────────────────────────────────────┐
│                    CURRENT STATE                                │
└─────────────────────────────────────────────────────────────────┘

EmbeddingService:
   ├─ In-memory cache (dict)
   ├─ LRU eviction (manual)
   └─ Max 1000 items

CypherQAService:
   └─ NO CACHING (every query → LLM call)

ChatService:
   ├─ Sessions in memory
   └─ Loaded from Neo4j on miss

MCPService:
   └─ No caching (tools executed fresh each time)


┌─────────────────────────────────────────────────────────────────┐
│                    RECOMMENDED STATE                            │
└─────────────────────────────────────────────────────────────────┘

           ┌─────────────────┐
           │  REDIS CACHE    │
           │  (Distributed)  │
           └────────┬────────┘
                    │
        ┌───────────┼───────────┐
        │           │           │
        ▼           ▼           ▼
┌──────────┐ ┌──────────┐ ┌──────────┐
│Embeddings│ │CypherQA  │ │Sessions  │
│          │ │          │ │          │
│TTL: 24h  │ │TTL: 1h   │ │TTL: 30m  │
└──────────┘ └──────────┘ └──────────┘

Cache Keys:
   embeddings:{hash(text)}
   cypher_qa:{graph_id}:{hash(question)}
   session:{session_id}

Benefits:
   ✓ Shared across instances
   ✓ Persistent across restarts
   ✓ Configurable TTL
   ✓ Automatic eviction
```

---

## Service Dependencies Graph

```
                    ChatService
                        │
        ┌───────────────┼───────────────┐
        │               │               │
        ▼               ▼               ▼
   MCPService     AIProvider        Neo4j
        │               │
        │               └─────────┐
        │                         │
        ▼                         ▼
   MCPRegistry            VertexAIClient
                                  │
                                  ▼
                          Google Vertex AI


         KnowledgeExtractionService
                     │
     ┌───────────────┼────────────────┬─────────────┐
     │               │                │             │
     ▼               ▼                ▼             ▼
Document      Incremental    Informative    Standard
Classifier    Narrative      Book           Extractor
     │        Extractor       Extractor          │
     │            │               │              │
     └────────────┼───────────────┼──────────────┘
                  │               │
          ┌───────┼───────────────┼────────┐
          │       │               │        │
          ▼       ▼               ▼        ▼
   VertexAI  EmbeddingService  Neo4j  AIProvider


              CypherQAService
                     │
          ┌──────────┼──────────┐
          │          │          │
          ▼          ▼          ▼
    LangChain   Neo4jGraph  VertexAI
    Integration              (via LangChain)
          │
          └─────────┐
                    │
                    ▼
          GraphCypherQAChain
```

---

## Deployment Architecture (Recommended)

```
┌─────────────────────────────────────────────────────────────────┐
│                         LOAD BALANCER                           │
│                          (nginx/ALB)                            │
└─────────────────────────────────────────────────────────────────┘
                                │
                ┌───────────────┼───────────────┐
                │               │               │
                ▼               ▼               ▼
        ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
        │ FastAPI      │ │ FastAPI      │ │ FastAPI      │
        │ Instance 1   │ │ Instance 2   │ │ Instance 3   │
        └──────┬───────┘ └──────┬───────┘ └──────┬───────┘
               │                │                │
               └────────────────┼────────────────┘
                                │
                ┌───────────────┼───────────────┐
                │               │               │
                ▼               ▼               ▼
        ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
        │    Neo4j     │ │    Redis     │ │   Celery     │
        │   Cluster    │ │    Cache     │ │  Workers     │
        └──────────────┘ └──────────────┘ └──────────────┘
                                                │
                                                │
                                                ▼
                                        ┌──────────────┐
                                        │    Rabbit    │
                                        │     MQ       │
                                        └──────────────┘


External Services:
   ├─ Google Vertex AI (LLM + Embeddings)
   ├─ Prometheus (Metrics)
   └─ ELK Stack (Logs)
```

---

## Key Design Patterns Used

### 1. **Singleton Pattern**
```python
_vertex_client = None

def get_vertex_client():
    global _vertex_client
    if _vertex_client is None:
        _vertex_client = VertexAIClient()
    return _vertex_client
```
**Used in**: All services (6+ times)

---

### 2. **Decorator Pattern**
```python
@mcp_tool(tool_id="...", name="...", ...)
async def my_tool(context, parameters):
    ...
```
**Used in**: MCP tool registration

---

### 3. **Builder Pattern**
```python
flow = FlowBuilder("onboarding")
    .add_question("name", "What's your name?")
    .add_question("role", "What's your role?")
    .build()
```
**Used in**: Flow construction

---

### 4. **Strategy Pattern**
```python
if doc_type == NARRATIVE:
    extractor = IncrementalNarrativeExtractor()
elif doc_type == INFORMATIVE:
    extractor = InformativeBookExtractor()
else:
    extractor = StandardExtractor()
```
**Used in**: Knowledge extraction routing

---

### 5. **Template Method Pattern**
```python
class BaseExtractor:
    async def extract(self, text):
        sections = self._split_into_sections(text)
        for section in sections:
            await self._process_section(section)
        return self._finalize()

    # Subclasses override these
    def _process_section(self, section): ...
    def _finalize(self): ...
```
**Used in**: Extractor base classes

---

### 6. **Registry Pattern**
```python
class MCPRegistry:
    _tools = {}

    def register_tool(self, tool_id, handler):
        self._tools[tool_id] = handler

    def get_tool(self, tool_id):
        return self._tools.get(tool_id)
```
**Used in**: MCP tool management

---

This diagram provides a complete visual understanding of the Latzu AI system architecture, data flows, and interactions. Use it alongside the main analysis document for a comprehensive view.

