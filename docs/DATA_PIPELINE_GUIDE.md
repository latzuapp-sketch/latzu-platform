# 🌟 Data Pipeline - Guía Completa

## Sistema Data-Intensive de Nivel Mundial

Basado en "Designing Data-Intensive Applications" de Martin Kleppmann.

---

## 🎯 ¿Qué Hace Este Sistema?

**Captura TODAS las interacciones** y usa ese datos para **mejorar continuamente** el knowledge graph.

```
Usuario pregunta algo
  ↓
Evento → Apache Pulsar
  ↓
Procesamiento en tiempo real
  ↓
Almacenamiento en S3/Delta Lake
  ↓
Análisis de patrones
  ↓
Detección de gaps de conocimiento
  ↓
Generación de mejoras con AI
  ↓
Aplicación al grafo en Neo4j
  ↓
Grafo mejorado → Respuestas mejores
  ↓
Ciclo se repite → Sistema aprende
```

---

## 🚀 Inicio Rápido

### 1. Iniciar Infraestructura

```bash
# Iniciar TODO (Pulsar, MinIO, Redis, Neo4j)
./START_PULSAR_SYSTEM.sh

# O manualmente:
docker-compose -f docker-compose.pulsar.yml up -d
```

### 2. Instalar Dependencias

```bash
pip install -r requirements-pulsar.txt
```

### 3. Ver Servicios

```
✓ Pulsar Manager: http://localhost:9527
✓ MinIO Console: http://localhost:9001 (admin/admin)
✓ Neo4j Browser: http://localhost:7474
✓ Metrics API: http://localhost:8000/metrics/interactions/summary
```

---

## 📊 Componentes del Sistema

### Apache Pulsar (Event Streaming)

**Topics creados:**
```
user-interactions     → Todas las acciones del usuario
model-responses       → Respuestas del AI con metadata
extraction-events     → Extracciones de libros
feedback-events       → Feedback explícito e implícito
enrichment-jobs       → Jobs de mejora del grafo
knowledge-gaps        → Gaps detectados
improvements          → Mejoras aplicadas
```

### S3 + Delta Lake (Data Lake)

**Estructura de carpetas:**
```
s3://latzu-data-lake/
  /raw/interactions/year=2024/month=11/day=02/
  /processed/categorized/
  /aggregated/daily-metrics/
  /delta/interactions/  (tabla Delta Lake)
```

**Ventajas de Delta Lake:**
- ACID transactions
- Time travel (ver datos históricos)
- Schema evolution
- Queries eficientes

### Stream Processing (Pulsar Functions)

**Funciones en tiempo real:**
1. **Categorization** - Clasifica cada interacción
2. **Feedback Extraction** - Extrae señales implícitas
3. **Gap Detection** - Detecta vacíos de conocimiento

### Enrichment Pipeline

**Pipeline multi-etapa:**
```
Hora 0: Collect signals
Hora 6: Analyze patterns → Create plan
Continuous: Execute improvements
Día 1: Measure impact
```

---

## 🔄 Feedback Loop en Acción

### Ejemplo: Arte de la Guerra

```
DÍA 1:
  Usuario: "¿Qué es el engaño estratégico?"
  → Evento a Pulsar
  → AI responde (usa grafo)
  → Respuesta guardada

  Usuario: "No entiendo, dame ejemplo"
  → Evento a Pulsar
  → Stream processor detecta: "followup rápido = respuesta unclear"
  → Knowledge Gap detectado
  → Gap guardado en data lake

HORA 6:
  Pipeline analiza gaps acumulados
  → Encuentra: "Engaño estratégico" tiene 5 gaps
  → Crea job: "Mejorar explicación + añadir ejemplo"
  → Job enviado a cola

HORA 7:
  Worker toma job
  → Usa AI para generar mejor explicación
  → Añade ejemplo de Sun Tzu
  → Actualiza Neo4j
  ✓ Concepto mejorado

DÍA 2:
  Otro usuario: "¿Qué es el engaño estratégico?"
  → AI usa explicación mejorada
  → Usuario: "Excelente, muy claro!"
  → Feedback positivo a Pulsar
  → Sistema aprendió ✅
```

---

## 📈 Métricas y Monitoreo

### APIs de Métricas

```bash
# Resumen de interacciones
curl http://localhost:8000/metrics/interactions/summary?days=7

Response:
{
  "total": 1523,
  "by_type": {
    "chat_message": 892,
    "question_asked": 421,
    "feedback_given": 210
  },
  "unique_users": 47,
  "period_days": 7
}

# Calidad de un grafo
curl http://localhost:8000/metrics/graph-quality/arte-guerra-id

Response:
{
  "graph_id": "...",
  "quality_score": 0.85,
  "improvement_trend": "+12%",
  "enrichments_applied": 23
}
```

### Query del Data Lake

```python
from apps.ai.services.data_lake import get_data_lake
from datetime import datetime, timedelta

data_lake = get_data_lake()

# Obtener interacciones de última semana
interactions = await data_lake.query_interactions(
    start_date=datetime.utcnow() - timedelta(days=7),
    end_date=datetime.utcnow(),
    filters={
        'graph_id': 'arte-guerra-id',
        'user_id': 'sam'
    }
)

# Ver qué preguntó Sam sobre Arte de la Guerra
for interaction in interactions:
    print(f"{interaction['timestamp']}: {interaction['content']}")
```

---

## 🎯 Casos de Uso

### 1. Detectar Conceptos Confusos

```
Sistema detecta:
- Concepto X tiene 10 preguntas de clarificación
- 70% de usuarios pidieron más ejemplos
- Feedback: "confuso", "no entiendo"

Pipeline automáticamente:
→ Genera mejor explicación con AI
→ Añade 3 ejemplos prácticos
→ Simplifica lenguaje técnico
→ Actualiza Neo4j
```

### 2. Detectar Conexiones Faltantes

```
Sistema detecta:
- Usuarios preguntan relación entre concepto A y B
- AI no pudo responder bien (no hay conexión en grafo)
- Gap reportado 5 veces

Pipeline automáticamente:
→ Usa AI para analizar si deben conectarse
→ Crea relación BUILDS_UPON entre A y B
→ Añade explicación de la conexión
→ Actualiza Neo4j
```

### 3. Optimización de Aprendizaje

```
Sistema detecta:
- Concepto X siempre se aprende antes que Y
- Pero grafo no marca X como prerequisito de Y

Pipeline automáticamente:
→ Añade X a prerequisites de Y
→ Ajusta camino de aprendizaje óptimo
→ Próximo usuario sigue orden correcto
```

---

## 📊 Arquitectura Data-Intensive

### Patrones Implementados

✅ **Event Sourcing** - Eventos inmutables
✅ **Lambda Architecture** - Batch + Speed layer
✅ **Stream Processing** - Procesamiento real-time
✅ **Data Lake** - S3 con ACID (Delta Lake)
✅ **Feedback Loop** - Mejora continua
✅ **Multi-tenancy** - Aislamiento por tenant
✅ **Observability** - Métricas completas

### Inspiración de DDIA

- **Chapter 3:** Storage and Retrieval → Delta Lake
- **Chapter 10:** Batch Processing → Enrichment pipeline
- **Chapter 11:** Stream Processing → Pulsar Functions
- **Chapter 12:** Data Systems → Feedback loop

---

## 🔧 Configuración

### Variables de Entorno

```bash
# Pulsar
PULSAR_URL=pulsar://localhost:6650

# S3/MinIO
S3_ENDPOINT=http://localhost:9000
S3_BUCKET=latzu-data-lake
S3_ACCESS_KEY=minioadmin
S3_SECRET_KEY=minioadmin

# Redis
REDIS_URL=redis://localhost:6379

# Neo4j
NEO4J_URI=bolt://localhost:7687
```

---

## 🚀 Ejecutar Sistema Completo

```bash
# 1. Iniciar infraestructura
./START_PULSAR_SYSTEM.sh

# 2. Instalar deps
pip install -r requirements-pulsar.txt

# 3. Iniciar API
uvicorn apps.api.main:app --reload

# 4. Usar sistema (eventos automáticamente a Pulsar)
./extract_kg.sh arte_guerra.txt -y
./run_interactive.sh

# 5. Ver métricas
curl http://localhost:8000/metrics/interactions/summary
```

---

## ✅ Sistema Completo

**Implementado:**
- ✅ Apache Pulsar event streaming
- ✅ Stream processing en tiempo real
- ✅ Data Lake (S3 + Delta Lake)
- ✅ Pipeline de enriquecimiento
- ✅ Feedback loop continuo
- ✅ Métricas y monitoreo
- ✅ Todo integrado

**Resultado:**
- Sistema que aprende de cada interacción
- Mejora automática del knowledge graph
- Escalable a millones de eventos
- Observabilidad completa
- Arquitectura de nivel mundial

---

**Sistema data-intensive completo implementado.** 🌟✨

