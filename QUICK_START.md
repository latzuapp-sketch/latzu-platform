# ⚡ Quick Start - 5 Minutos

## 🚀 Inicio Rápido del Sistema AI

### 1. Configuración (1 minuto)

```bash
# Copiar template
cp env.template .env

# Editar .env y añadir:
GEMINI_API_KEY=AIzaSyBLa-VfJO3-DIOj0yVVT2Z5c0KLWJpDeiA
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=tu-password
```

### 2. Iniciar Neo4j (1 minuto)

```bash
docker-compose up -d neo4j
```

### 3. Usar el Sistema (3 minutos)

#### Chat Interactivo

```bash
./run_interactive.sh
```

#### Extraer Libro

```bash
# Cualquier libro
./extract_kg.sh arte_guerra.txt -y
./extract_kg.sh crimen_castigo.txt -y
```

#### Ver en Neo4j

```
http://localhost:7474

// Query
MATCH (n)-[r]->(p) RETURN n,r,p LIMIT 200
```

---

## 🎯 Comandos Principales

```bash
# Chat
./run_interactive.sh

# Extraer conocimiento
./extract_kg.sh libro.txt -y

# Tutor literario
./explore_story.sh [graph-id]

# API
uvicorn apps.api.main:app --reload
# → http://localhost:8000/docs

# Tests
python3.12 scripts/test_vertex_ai.py
```

---

## 📖 Siguiente Paso

Lee la guía completa: **[docs/AI_COMPLETE_GUIDE.md](docs/AI_COMPLETE_GUIDE.md)**

---

**¡Listo en 5 minutos!** 🎉

