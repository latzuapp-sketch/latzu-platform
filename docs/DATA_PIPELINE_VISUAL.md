# 🎨 Data Pipeline - Explicación Visual

## 🌊 Flujo Completo del Sistema

```
┌─────────────────────────────────────────────────────────────────┐
│                     USUARIO INTERACTÚA                          │
│  (Pregunta, Chat, Extrae libro, Da feedback)                   │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                      FASTAPI APPLICATION                        │
│  • Chat Service                                                 │
│  • Knowledge Extraction                                         │
│  • Story Explorer                                               │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                    PULSAR PRODUCER                              │
│  Envía TODOS los eventos a Apache Pulsar                       │
└───────────────┬─────────────────────────────────────────────────┘
                │
                │ Eventos en tiempo real
                ▼
┌─────────────────────────────────────────────────────────────────┐
│                   APACHE PULSAR (Event Streaming)               │
│                                                                 │
│  📨 Topics (7):                                                 │
│  ├─ user-interactions      (Acciones del usuario)              │
│  ├─ model-responses        (Respuestas del AI)                 │
│  ├─ extraction-events      (Extracciones de libros)            │
│  ├─ feedback-events        (Feedback explícito/implícito)      │
│  ├─ enrichment-jobs        (Jobs de mejora)                    │
│  ├─ knowledge-gaps         (Gaps detectados)                   │
│  └─ improvements           (Mejoras aplicadas)                 │
│                                                                 │
└─────┬───────────────────────────────────┬─────────────────────┘
      │                                   │
      │ Stream Processing                 │ Data Storage
      ▼                                   ▼
┌──────────────────────┐        ┌──────────────────────────┐
│  PULSAR FUNCTIONS    │        │    DATA LAKE             │
│  (Real-time)         │        │    S3 + Delta Lake       │
│                      │        │                          │
│  1. Categorization   │        │  📁 Structure:           │
│     • Intent         │        │  /raw/                   │
│     • Sentiment      │        │    /interactions/        │
│     • Complexity     │        │      year=2024/          │
│                      │        │        month=11/         │
│  2. Feedback         │        │          day=02/         │
│     Extraction       │        │  /processed/             │
│     • Implicit       │        │    /categorized/         │
│     • Patterns       │        │  /aggregated/            │
│                      │        │    /metrics/             │
│  3. Gap Detection    │        │  /delta/                 │
│     • Missing info   │        │    /interactions/        │
│     • Unclear        │        │    (ACID tables)         │
│                      │        │                          │
└──────────┬───────────┘        └────────┬─────────────────┘
           │                             │
           │ Señales procesadas          │ Query data
           ▼                             ▼
┌─────────────────────────────────────────────────────────────────┐
│              ENRICHMENT PIPELINE (Multi-stage)                  │
│                                                                 │
│  ⏰ STAGE 1: Collect Signals (every 1h)                         │
│     ├─ Aggregate last hour signals                             │
│     ├─ Most queried concepts                                   │
│     ├─ Knowledge gaps detected                                 │
│     └─ Feedback patterns                                       │
│                                                                 │
│  📊 STAGE 2: Analyze Patterns (every 6h)                        │
│     ├─ Detect trends                                           │
│     ├─ Identify improvement opportunities                      │
│     ├─ Prioritize by impact                                    │
│     └─ Create enrichment plan                                  │
│                                                                 │
│  🔧 STAGE 3: Generate Improvements (every 6h)                   │
│     ├─ Use AI to create better explanations                    │
│     ├─ Generate new examples                                   │
│     ├─ Identify missing connections                            │
│     └─ Create enrichment jobs                                  │
│                                                                 │
│  ⚡ STAGE 4: Execute Jobs (continuous)                          │
│     ├─ Process job queue                                       │
│     ├─ Apply improvements                                      │
│     ├─ Update Neo4j                                            │
│     └─ Track changes                                           │
│                                                                 │
│  📈 STAGE 5: Measure Impact (daily)                             │
│     ├─ Calculate quality improvements                          │
│     ├─ Track user satisfaction                                 │
│     └─ Generate reports                                        │
│                                                                 │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            │ Apply improvements
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                      NEO4J GRAPH DATABASE                       │
│                                                                 │
│  Knowledge Graph (Mejorado Continuamente):                     │
│                                                                 │
│  (InformativeBook)                                             │
│    -[:HAS_CHAPTER]→ (Chapter)                                  │
│      -[:CONTAINS]→ (Principle)                                 │
│        • detailed_explanation ← Mejorado con feedback          │
│        • examples ← Enriquecido con uso real                   │
│        • connections ← Añadidas según patterns                 │
│                                                                 │
│  Relaciones semánticas:                                        │
│    -[:BUILDS_UPON]→ (Añadidas por análisis de gaps)           │
│    -[:APPLIES_TO]→ (Contextos detectados de uso)              │
│                                                                 │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            │ Respuestas mejoradas
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                    USUARIO RECIBE MEJOR RESPUESTA               │
│  Sistema aprendió → Calidad mejorada → Usuario satisfecho      │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔄 Feedback Loop Detallado

```
┌─────────────────────────────────────────────────────────────────┐
│  DÍA 1 - HORA 0: Primera Interacción                           │
└─────────────────────────────────────────────────────────────────┘

Usuario: "¿Qué es el engaño estratégico?"
   ↓
FastAPI recibe query
   ↓
┌──────────────────────────┐
│ Pulsar Producer          │
│ send_interaction()       │
└─────────┬────────────────┘
          │
          ▼
┌──────────────────────────────────────┐
│ Pulsar Topic:                        │
│ user-interactions                    │
│                                      │
│ Event: {                             │
│   user_id: "sam",                    │
│   query: "¿Qué es el engaño...",    │
│   timestamp: "2024-11-02T10:00:00"  │
│ }                                    │
└─────────┬────────────────────────────┘
          │
          ▼
AI genera respuesta usando grafo
   ↓
Respuesta: "El engaño estratégico es..." (vaga)
   ↓
┌──────────────────────────┐
│ Pulsar Producer          │
│ send_model_response()    │
└─────────┬────────────────┘
          │
          ▼
┌──────────────────────────────────────┐
│ Pulsar Topic:                        │
│ model-responses                      │
│                                      │
│ Event: {                             │
│   response: "El engaño...",          │
│   used_graph_context: true,          │
│   confidence: 0.6                    │
│ }                                    │
└─────────┬────────────────────────────┘
          │
          ▼
┌─────────────────────────────────────────────────────────────────┐
│  DÍA 1 - HORA 0: Usuario da feedback implícito                 │
└─────────────────────────────────────────────────────────────────┘

Usuario: "No entiendo bien, ¿puedes dar ejemplo?"
   ↓
┌──────────────────────────────────────┐
│ Stream Processor                     │
│ (Pulsar Function)                    │
│                                      │
│ Detecta:                             │
│ • Followup rápido (30 seg)           │
│ • Palabras: "no entiendo"            │
│ • Pide ejemplo                       │
│                                      │
│ Conclusión:                          │
│ → Respuesta anterior UNCLEAR         │
│ → Falta EJEMPLO                      │
│ → KNOWLEDGE GAP                      │
└─────────┬────────────────────────────┘
          │
          ▼
┌──────────────────────────────────────┐
│ Pulsar Topic:                        │
│ knowledge-gaps                       │
│                                      │
│ Event: {                             │
│   concept: "engaño estratégico",     │
│   gap_type: "missing_example",       │
│   severity: 8,                       │
│   user_query: "¿puedes dar ejemplo?" │
│ }                                    │
└─────────┬────────────────────────────┘
          │
          │ Stream to S3/Delta Lake
          ▼
┌──────────────────────────────────────────┐
│ Data Lake                                │
│ s3://latzu/raw/knowledge-gaps/           │
│   2024-11-02-10-00-gap-123.json          │
└──────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│  DÍA 1 - HORA 6: Análisis y Planificación                      │
└─────────────────────────────────────────────────────────────────┘

Enrichment Pipeline (scheduled job)
   ↓
Query Data Lake: gaps de últimas 6 horas
   ↓
Encuentra:
  • "engaño estratégico" → 5 gaps
  • "victoria sin batalla" → 3 gaps
  • "5 factores" → 2 gaps
   ↓
┌──────────────────────────────────────┐
│ AI Analyzer                          │
│ (usando Gemini)                      │
│                                      │
│ Analiza gaps y crea plan:            │
│                                      │
│ Plan de Mejora:                      │
│ 1. Engaño estratégico (Priority 10)  │
│    • Add mejor explicación           │
│    • Add 2 ejemplos históricos       │
│    • Add ejemplo moderno business    │
│                                      │
│ 2. Victoria sin batalla (Priority 8) │
│    • Simplificar lenguaje            │
│    • Add pasos accionables           │
└─────────┬────────────────────────────┘
          │
          │ Crea jobs
          ▼
┌──────────────────────────────────────┐
│ Pulsar Topic:                        │
│ enrichment-jobs                      │
│                                      │
│ Job 1: {                             │
│   type: "improve_explanation",       │
│   concept: "engaño estratégico",     │
│   action: "Add ejemplos",            │
│   priority: 10                       │
│ }                                    │
└─────────┬────────────────────────────┘
          │
          │ Continuous processing
          ▼

┌─────────────────────────────────────────────────────────────────┐
│  DÍA 1 - HORA 7: Ejecución de Mejoras                          │
└─────────────────────────────────────────────────────────────────┘

Enrichment Worker (consume jobs)
   ↓
Toma Job 1 de la cola
   ↓
┌──────────────────────────────────────┐
│ AI Generator (Gemini Pro)            │
│                                      │
│ Genera mejor contenido:              │
│                                      │
│ Nuevo: {                             │
│   explanation: "El engaño            │
│     estratégico consiste en...",     │
│   examples: [                        │
│     {                                │
│       historical: "Sun Tzu usó...",  │
│       modern: "En negocios..."       │
│     }                                │
│   ]                                  │
│ }                                    │
└─────────┬────────────────────────────┘
          │
          │ Apply to graph
          ▼
┌──────────────────────────────────────┐
│ Neo4j Update                         │
│                                      │
│ MATCH (p:Principle {                 │
│   title: "engaño estratégico"        │
│ })                                   │
│ SET p.detailed_explanation = $new    │
│ SET p.examples = $examples           │
│ SET p.enriched_at = datetime()       │
│ SET p.enrichment_version = 2         │
└─────────┬────────────────────────────┘
          │
          │ Track improvement
          ▼
┌──────────────────────────────────────┐
│ Pulsar Topic: improvements           │
│                                      │
│ {                                    │
│   concept: "engaño estratégico",     │
│   improvement_type: "added_examples",│
│   quality_before: 0.6,               │
│   quality_after: 0.85,               │
│   executed_at: "..."                 │
│ }                                    │
└──────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│  DÍA 2 - HORA 10: Nueva Interacción                            │
└─────────────────────────────────────────────────────────────────┘

Otro usuario: "¿Qué es el engaño estratégico?"
   ↓
AI consulta Neo4j → Encuentra explicación MEJORADA
   ↓
Responde con:
  • Explicación clara
  • 2 ejemplos históricos
  • 1 ejemplo de negocios
   ↓
Usuario: "¡Perfecto! Muy claro, gracias"
   ↓
Feedback positivo → Pulsar
   ↓
System metrics: Quality improved ✅
   ↓
Sistema aprendió → Respuestas mejores en el futuro
```

---

## 📊 Arquitectura de Capas

```
┌─────────────────────────────────────────────────────────────────┐
│                    PRESENTATION LAYER                           │
│  FastAPI Endpoints, Chat UI, APIs                              │
└───────────────────────────┬─────────────────────────────────────┘
                            │
┌───────────────────────────┴─────────────────────────────────────┐
│                    APPLICATION LAYER                            │
│  • Chat Service                                                 │
│  • Knowledge Extraction                                         │
│  • Personalization Engine                                       │
│  • Story Explorer                                               │
└───────────────────────────┬─────────────────────────────────────┘
                            │
┌───────────────────────────┴─────────────────────────────────────┐
│                    EVENT STREAMING LAYER                        │
│  Apache Pulsar: Event bus para TODO                            │
│  • Multi-tenant                                                 │
│  • Durable storage                                              │
│  • Guaranteed delivery                                          │
└─────────────┬─────────────────────┬─────────────────────────────┘
              │                     │
┌─────────────┴──────┐    ┌─────────┴──────────┐
│  PROCESSING LAYER  │    │   STORAGE LAYER     │
│  • Stream Process  │    │   • S3/MinIO        │
│  • Categorization  │    │   • Delta Lake      │
│  • Gap Detection   │    │   • Neo4j           │
└─────────────┬──────┘    └─────────┬───────────┘
              │                     │
┌─────────────┴─────────────────────┴─────────────────────────────┐
│                    INTELLIGENCE LAYER                           │
│  • Enrichment Pipeline                                          │
│  • Feedback Loop                                                │
│  • Continuous Improvement                                       │
│  • ML/AI Analysis                                               │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔁 Ciclo de Vida de un Evento

```
FASE 1: CAPTURA
═══════════════════════════════════════════════════════════════

User Action → FastAPI → Pulsar Producer
                             ↓
                        Pulsar Broker
                             ↓
                        Persisted to BookKeeper
                             ↓
                        Event stored (durable)


FASE 2: PROCESSING
═══════════════════════════════════════════════════════════════

Pulsar Function subscribes
     ↓
Receives event
     ↓
┌──────────────────┐
│ Categorize       │ → Intent, Sentiment, Complexity
├──────────────────┤
│ Extract Signals  │ → Implicit feedback
├──────────────────┤
│ Detect Gaps      │ → Missing knowledge
└────────┬─────────┘
         │
         ▼
Send to next topics


FASE 3: STORAGE
═══════════════════════════════════════════════════════════════

                  ┌─────────────┐
                  │ Raw Events  │
                  │ (Immutable) │
                  └──────┬──────┘
                         │
        ┌────────────────┼────────────────┐
        ▼                ▼                ▼
┌─────────────┐  ┌─────────────┐  ┌─────────────┐
│ S3 Raw      │  │ Delta Lake  │  │ Redis Cache │
│ JSON Lines  │  │ ACID Tables │  │ Hot data    │
└─────────────┘  └─────────────┘  └─────────────┘


FASE 4: ANALYSIS
═══════════════════════════════════════════════════════════════

Every 6 hours:
     ↓
Query Delta Lake
     ↓
┌────────────────────────────┐
│ Aggregate last 6h:         │
│ • 150 interactions         │
│ • 45 questions             │
│ • 12 knowledge gaps        │
│ • 8 negative feedbacks     │
└────────┬───────────────────┘
         │
         ▼
┌────────────────────────────┐
│ Pattern Detection:         │
│ • Concept X: 5 gaps        │
│ • Concept Y: 3 unclear     │
│ • Missing: X→Y connection  │
└────────┬───────────────────┘
         │
         ▼
┌────────────────────────────┐
│ AI Planning:               │
│ Create improvement plan    │
│ Priority by impact         │
└────────┬───────────────────┘
         │
         ▼
Send jobs to enrichment queue


FASE 5: ENRICHMENT
═══════════════════════════════════════════════════════════════

Worker picks job from queue
     ↓
┌────────────────────────────┐
│ Job: Improve "Concept X"   │
│ Priority: 10/10            │
│ Action: Add examples       │
└────────┬───────────────────┘
         │
         ▼
Use AI to generate improvements
     ↓
┌────────────────────────────┐
│ Generated:                 │
│ • Better explanation       │
│ • 2 historical examples    │
│ • 1 modern application     │
└────────┬───────────────────┘
         │
         ▼
Update Neo4j
     ↓
┌────────────────────────────┐
│ Neo4j:                     │
│ Concept X now has:         │
│ ✓ Clearer explanation      │
│ ✓ Rich examples            │
│ ✓ Quality: 0.6 → 0.9       │
└────────┬───────────────────┘
         │
         ▼
Track improvement → Pulsar (improvements topic)


FASE 6: MEASUREMENT
═══════════════════════════════════════════════════════════════

Next day (24h later):
     ↓
Query interactions with Concept X
     ↓
┌────────────────────────────┐
│ Metrics:                   │
│ • Questions: 10            │
│ • Positive feedback: 9     │
│ • Negative feedback: 1     │
│ • Satisfaction: 90%        │
│                            │
│ Before enrichment: 40%     │
│ After enrichment: 90%      │
│                            │
│ Improvement: +50% ✅       │
└────────────────────────────┘
     ↓
Quality improved → Continue cycle
```

---

## 🏢 Infraestructura Completa

```
┌─────────────────────────────────────────────────────────────────┐
│                    DOCKER COMPOSE STACK                         │
└─────────────────────────────────────────────────────────────────┘

┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│   Pulsar     │  │  Pulsar      │  │    MinIO     │  │    Redis     │
│  Standalone  │  │   Manager    │  │  (S3 local)  │  │   (Cache)    │
│              │  │              │  │              │  │              │
│ Port: 6650   │  │ Port: 9527   │  │ Port: 9000   │  │ Port: 6379   │
│ Port: 8080   │  │              │  │ Port: 9001   │  │              │
└──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘

┌──────────────┐  ┌──────────────┐
│    Neo4j     │  │  PostgreSQL  │
│   (Graph)    │  │  (Pulsar Mgr)│
│              │  │              │
│ Port: 7474   │  │ Port: 5432   │
│ Port: 7687   │  │              │
└──────────────┘  └──────────────┘

All connected via: latzu-network (Docker bridge)
```

---

## 📈 Data Flow - Ejemplo Completo

```
SEMANA 1:
  100 usuarios usan Arte de la Guerra
  1,500 interacciones capturadas
  280 preguntas
  45 knowledge gaps detectados
     ↓
  Pipeline analiza → Detecta top 10 conceptos confusos
     ↓
  Genera 25 trabajos de mejora
     ↓
  Ejecuta mejoras en Neo4j
     ↓
  Conceptos mejorados: 18/25

SEMANA 2:
  120 usuarios (20% más)
  1,800 interacciones
  220 preguntas (menos, respuestas mejores)
  25 knowledge gaps (44% reducción)
     ↓
  Satisfacción de usuario: 65% → 82%
     ↓
  Sistema aprendió y mejoró ✅

SEMANA 3:
  150 usuarios (25% más)
  2,100 interacciones
  180 preguntas (aún menos)
  15 knowledge gaps (66% reducción vs semana 1)
     ↓
  Satisfacción: 82% → 91%
     ↓
  Sistema continúa aprendiendo →
```

---

## 💾 Persistencia y Durabilidad

```
┌─────────────────────────────────────────────────────────────────┐
│  NIVEL 1: In-Memory (Fastest)                                   │
│  Redis Cache                                                    │
│  • Hot data (última hora)                                       │
│  • TTL: 1 hora                                                  │
└─────────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────────┐
│  NIVEL 2: Pulsar BookKeeper (Durable)                          │
│  Event Log                                                      │
│  • Todos los eventos                                            │
│  • Retention: 7 días                                            │
│  • Replayable                                                   │
└─────────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────────┐
│  NIVEL 3: S3 + Delta Lake (Long-term)                          │
│  Data Lake                                                      │
│  • Eventos crudos: Infinito                                     │
│  • Delta tables: ACID                                           │
│  • Time travel: 30 días                                         │
│  • Archival: Glacier después de 1 año                           │
└─────────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────────┐
│  NIVEL 4: Neo4j (Operational)                                   │
│  Knowledge Graph                                                │
│  • Estado actual mejorado                                       │
│  • Optimizado para queries                                      │
│  • Sirve requests en tiempo real                                │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🎯 Ventajas Visualizadas

```
SISTEMA TRADICIONAL:
═══════════════════════════════════════════════════════════════
User → AI → Response
       ↓
    (fin)

✗ No captura nada
✗ No aprende
✗ Calidad estática


NUESTRO SISTEMA:
═══════════════════════════════════════════════════════════════
User → AI → Response
  ↓         ↓      ↓
Pulsar  Pulsar  Feedback
  ↓         ↓      ↓
Process Analyze Learn
  ↓         ↓      ↓
Store   Improve  Neo4j
  ↓         ↓      ↓
Query   Apply   Better Response next time

✓ Captura TODO
✓ Aprende continuamente
✓ Calidad mejora con uso
✓ Auto-optimización
✓ Escalable
✓ Observable
```

---

**Sistema data-intensive visualizado completamente.** 🎨✨

