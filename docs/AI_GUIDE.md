# 📚 Latzu AI - Guía Completa

## Índice

1. [Sistema AI Core](#sistema-ai-core)
2. [Knowledge Graph Extractor](#knowledge-graph-extractor)
3. [Tutor Literario](#tutor-literario)
4. [Personalización](#personalización)
5. [APIs](#apis)
6. [Queries Neo4j](#queries-neo4j)

---

## Sistema AI Core

### Chat Interactivo

```bash
./run_interactive.sh
```

Características:
- Conversaciones con Gemini 2.0
- Perfil guardado en Neo4j
- Flujos multi-paso
- Respuestas personalizadas

### MCP Architecture

Herramientas modulares ejecutables:
- `query_database` - Queries a Neo4j
- `create_entity` - Crear entidades
- `validate_data` - Validación

---

## Knowledge Graph Extractor

### Para Narrativas

```bash
./extract_kg.sh crimen_castigo.txt -y
```

**Estructura creada:**
```cypher
(NarrativeGraph)
  -[:HAS_CHARACTER]-> (Character)
  -[:HAS_EVENT]-> (TimelineEvent)
  -[:HAS_THEME]-> (Theme)
```

**Relaciones semánticas:**
- CAUSES, MOTIVATES, TRIGGERS (entre eventos)
- LOVES, HATES, SUSPECTS (entre personajes)
- EMBODIES, EXPLORES (personajes/eventos con temas)

### Para Libros Informativos

```bash
./extract_kg.sh arte_guerra.txt -y
```

**Estructura híbrida:**
```cypher
(InformativeBook)
  -[:HAS_CHAPTER]-> (Chapter)
    -[:CONTAINS]-> (Principle)
      properties: {
        core_idea,
        when_to_apply,
        how_to_apply,
        difficulty,
        actionability,
        applies_to: [business, leadership, ...]
      }
```

**Metadata rica en cada principio:**
- core_idea - Esencia en 1 línea
- when_to_apply - Cuándo usarlo
- when_not_to_apply - Cuándo NO
- how_to_apply - Pasos concretos
- difficulty - 1-10
- actionability - Qué tan aplicable

---

## Tutor Literario

```bash
./explore_story.sh [graph-id]
```

**Opciones:**
1. Resumen general/detallado
2. Explorar personaje
3. Explorar tema
4. Timeline cronológico
5. Hacer preguntas
6. Modo interactivo guiado

---

## Personalización

### API de Resumen Personalizado

```bash
curl -X POST http://localhost:8000/ai/personalized-learning/personalized-summary \
  -H "Content-Type: application/json" \
  -d '{
    "graph_id": "arte-guerra-id",
    "level": "beginner",
    "focus_contexts": ["business"],
    "goals": ["liderazgo"]
  }'
```

**Response:**
```json
{
  "summary": "Resumen adaptado a nivel beginner...",
  "key_takeaways": [...],
  "learning_path": [...],
  "estimated_time_minutes": 90
}
```

---

## APIs

### Chat
- POST /ai/chat/sessions
- POST /ai/chat/messages

### Knowledge Graph
- POST /ai/knowledge-graph/extract/text
- POST /ai/knowledge-graph/extract/file

### Personalización
- POST /ai/personalized-learning/personalized-summary
- GET /ai/personalized-learning/recommend/{user}/{graph}

**Docs:** http://localhost:8000/docs

---

## Queries Neo4j

### Narrativas

```cypher
// Timeline completo
MATCH (e:TimelineEvent)-[r:EVENT_RELATION]->(next)
RETURN e.title, r.type, next.title
ORDER BY e.sequence_number

// Personajes y relaciones
MATCH (c1:Character)-[r:CHARACTER_RELATION]->(c2)
RETURN c1.name, r.type, c2.name
```

### Libros Informativos

```cypher
// Estructura híbrida
MATCH (b:InformativeBook)
-[:HAS_CHAPTER]->(c:Chapter)
-[:CONTAINS]->(p:Principle)
RETURN b, c, p LIMIT 200

// Principios para negocios
MATCH (p:Principle)
WHERE "business" IN p.applies_to
RETURN p.title, p.core_idea, p.how_to_apply

// Camino de aprendizaje
MATCH (p:Principle)
ORDER BY size(p.prerequisites), p.difficulty
RETURN p.title, p.core_idea
```

---

## 🔧 Configuración Avanzada

Ver `env.template` para todas las opciones.

Claves importantes:
- `GEMINI_API_KEY` - API key de Gemini
- `NEO4J_URI` - Conexión a Neo4j
- `AI_MODEL_NAME` - Modelo a usar

---

**Para más detalles, consulta el código en `apps/ai/`**
