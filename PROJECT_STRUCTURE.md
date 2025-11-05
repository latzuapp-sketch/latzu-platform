# 📁 Latzu Platform - Estructura del Proyecto

## Arquitectura Limpia y Profesional

```
latzu_platform/
│
├── 📖 Documentación (5 archivos esenciales)
│   ├── README.md                      # Overview principal
│   ├── QUICK_START.md                 # Inicio en 5 min
│   ├── docs/
│   │   ├── AI_COMPLETE_GUIDE.md      # Guía AI completa
│   │   ├── OAUTH_SETUP.md            # Setup OAuth
│   │   └── OAUTH_EXAMPLE.md          # Ejemplos OAuth
│   ├── CREATE_ENTITY_API.md          # API backend
│   └── CURL_EXAMPLES.md              # Ejemplos API
│
├── 🤖 Sistema AI
│   └── apps/ai/
│       ├── models/                    # Modelos Pydantic
│       │   ├── chat.py
│       │   ├── interaction.py
│       │   ├── mcp.py
│       │   ├── knowledge_graph.py
│       │   ├── document_types.py
│       │   ├── informative_knowledge.py
│       │   ├── semantic_relationships.py
│       │   └── universal_knowledge.py
│       │
│       ├── services/                  # Lógica de negocio
│       │   ├── chat_service.py
│       │   ├── mcp_service.py
│       │   ├── interaction_service.py
│       │   ├── optimization_service.py
│       │   ├── ai_provider.py
│       │   ├── vertex_ai_client.py
│       │   ├── knowledge_extraction.py
│       │   ├── document_classifier.py
│       │   ├── narrative_extractor.py
│       │   ├── incremental_narrative_extractor.py
│       │   ├── ultra_narrative_extractor.py
│       │   ├── informative_book_extractor.py
│       │   ├── personalization_engine.py
│       │   ├── story_explorer.py
│       │   ├── two_pass_optimizer.py
│       │   └── universal_extractor.py
│       │
│       ├── routers/                   # API endpoints
│       │   ├── chat.py
│       │   ├── mcp.py
│       │   ├── optimization.py
│       │   ├── knowledge_graph.py
│       │   └── personalized_learning.py
│       │
│       ├── decorators/               # Tracking automático
│       │   └── tracking.py
│       │
│       ├── core/                     # Utilidades
│       │   └── flows.py
│       │
│       └── main.py                   # Entry point AI
│
├── 🌐 Backend API
│   └── apps/api/
│       ├── main.py                   # FastAPI principal
│       └── routers/
│           ├── auth.py
│           ├── dynamic.py
│           ├── relationships.py
│           └── schema.py
│
├── 🔧 Core Services
│   └── core/
│       ├── db/
│       │   ├── connection.py         # Neo4j connection
│       │   └── exceptions.py
│       └── services/
│           ├── dynamic_entity.py
│           ├── dynamic_relationship.py
│           └── meta_schema.py
│
├── 🛠️ Scripts Útiles
│   ├── extract_kg.sh                 # Extraer libros
│   ├── run_interactive.sh            # Chat interactivo
│   ├── explore_story.sh              # Tutor literario
│   └── scripts/
│       ├── extract_kg_from_file.py
│       ├── test_vertex_ai.py
│       └── migrate.py
│
├── 📝 Examples
│   └── examples/
│       ├── ai_demo.py
│       ├── interactive_demo.py
│       ├── interactive_story_tutor.py
│       └── knowledge_graph_demo.py
│
├── 📦 Configuración
│   ├── pyproject.toml
│   ├── pytest.ini
│   ├── Makefile
│   ├── docker-compose.yml
│   └── env.template
│
└── 🧪 Tests
    └── tests/
        ├── integration/
        └── unit/
```

## 🎯 Archivos Eliminados

**Reducción:** 57 → 5 archivos de documentación

**Eliminados (redundantes):**
- 40+ archivos de guías duplicadas
- Logs temporales
- Archivos de implementación intermedios
- Guías de setup redundantes

**Mantenidos (esenciales):**
- README.md - Overview
- QUICK_START.md - Inicio rápido
- docs/AI_COMPLETE_GUIDE.md - Guía completa
- CREATE_ENTITY_API.md - API backend
- CURL_EXAMPLES.md - Ejemplos

---

**Sistema limpio y profesional.** ✨
