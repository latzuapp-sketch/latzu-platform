# Analizar y densificar archivos de texto
_Exported on 10/11/2025 at 15:04:01 EST from Cursor (1.7.33)_

---

**User**

podrias analizar profundamente todos los archivos de texto y densificarlos en menos archivos para tener la informacion mas actualizada la integracion de los 2 sistemas segun el visual architecture y todo mas limpio y demas para poder continuar

---

**Cursor**

Entiendo que quieres consolidar toda la documentación del proyecto en menos archivos, más organizados y actualizados. Voy a analizar todos los archivos de texto para entender el contenido y luego crear una estructura más limpia.

Voy a leer algunos archivos adicionales para completar el análisis y luego consolidar toda la documentación.

Perfecto, he analizado toda la documentación. Hay **19 archivos** de documentación con mucha redundancia. Voy a consolidar todo en **4 archivos** principales más limpios y actualizados.

Voy a consolidar toda la documentación en 4 archivos principales. Empecemos con el **README.md** actualizado:

```markdown
# 🚀 Latzu Platform

**Sistema Data-Driven con Meta-Modelo Dinámico en Neo4j**

> Plataforma que permite crear aplicaciones basadas en grafos sin escribir código. La AI define esquemas → El backend valida → El frontend renderiza. Time to Market < 2 minutos.

---

## 📊 Estado Actual

✅ **Epic 1 Completado (95%)** - Backend robusto + Sistema Dinámico funcional
🔧 **Pendiente**: 2 tests menores (JSON escaping)
🚀 **Siguiente**: Epic 2 - Frontend Dinámico + AI Agent

**Tests**: 46/48 pasando (95.8%)
**Cobertura**: ~85%
**Arquitectura**: Híbrida (Legacy + Dynamic)

---

## 🎯 ¿Qué es Latzu Platform?

Un sistema donde:
- ✨ **El AI escribe en Neo4j** (no genera código)
- 🔄 **El backend lee y ejecuta** dinámicamente
- 🎨 **El frontend renderiza** según el schema
- 🔒 **Todo con validaciones y permisos** automáticos

```
Usuario: "Necesito exámenes con preguntas y puntaje"
    ↓
AI: Crea EntityDef + PropDef en Neo4j (solo Cypher)
    ↓
Backend: ✅ API funciona automáticamente
Frontend: ✅ UI se renderiza automáticamente
```

**Sin escribir una línea de código Python/TypeScript**

---

## ⚡ Quick Start (5 minutos)

```bash
# 1. Instalar Poetry (si no lo tienes)
curl -sSL https://install.python-poetry.org | python3 -
export PATH="$HOME/.local/bin:$PATH"

# 2. Setup del proyecto
cd latzu_platform
make setup

# 3. Iniciar API
make dev

# 4. Ver documentación
open http://localhost:8000/docs
```

---

## 🏗️ Arquitectura

### Stack Tecnológico

- **Backend**: Python 3.12 + FastAPI
- **Database**: Neo4j Aura (cloud)
- **Testing**: pytest (48 tests)
- **Code Quality**: ruff + black + mypy

### Dos Sistemas en Uno

```
┌──────────────────────────────────────────┐
│        LEGACY SERVICES                   │
│  ✅ Type-safe (Pydantic)                 │
│  ✅ Explícito                            │
│  - upsert_person()                       │
│  - upsert_context()                      │
│  - record_event()                        │
└──────────┬───────────────────────────────┘
           │ Neo4j
           ▼
┌──────────────────────────────────────────┐
│         DYNAMIC SYSTEM                   │
│  ✅ Data-driven                          │
│  ✅ Flexible                             │
│  - MetaSchemaService                     │
│  - DynamicEntityService                  │
│  - PolicyEngine                          │
└──────────┬───────────────────────────────┘
           │
           ▼
   MISMOS NODOS en Neo4j
```

**Ambos sistemas trabajan con los mismos datos**

---

## 📁 Estructura del Proyecto

```
latzu_platform/
├── apps/api/                  # FastAPI Application
│   ├── main.py               # Entry point
│   └── routers/
│       ├── dynamic.py        # 🌟 CRUD genérico
│       └── schema.py         # 🌟 Meta-modelo API
│
├── packages/
│   ├── core/                 # Core business logic
│   │   ├── db/              # Neo4j connection
│   │   ├── models/          # Pydantic models
│   │   └── services/
│   │       ├── dynamic_entity.py   # 🌟 Sistema dinámico
│   │       ├── meta_schema.py      # 🌟 Lector de schema
│   │       ├── upsert.py           # Legacy services
│   │       └── policies.py         # Policy engine
│   │
│   ├── graph/               # Neo4j específico
│   │   └── migrations/      # Scripts Cypher
│   │
│   └── shared/              # Utilidades
│       ├── config/          # Settings
│       ├── logging/         # Structured logging
│       └── utils/           # Validators, datetime
│
├── scripts/                 # CLI tools
│   ├── migrate.py           # Ejecuta migraciones
│   ├── checks.py            # Health checks
│   └── bootstrap_core_entities.py  # Setup inicial
│
└── tests/
    ├── unit/                # 24 tests unitarios
    └── integration/         # 24 tests de integración
```

---

## 🔌 API Endpoints

### Dynamic CRUD (Genérico)

```bash
# Crear entidad
POST /entities/{tenant}/{entity}
{"title": "Assignment 1", "dueDate": "2025-10-15"}

# Obtener entidad
GET /entities/{tenant}/{entity}/{key}

# Listar entidades
GET /entities/{tenant}/{entity}?skip=0&limit=100

# Actualizar entidad
PUT /entities/{tenant}/{entity}/{key}
{"title": "Updated Title"}

# Eliminar entidad
DELETE /entities/{tenant}/{entity}/{key}
```

### Meta-Schema

```bash
# Obtener schema de una entidad
GET /schema/{tenant}/{entity}

# Listar todas las entidades disponibles
GET /schema/{tenant}
```

---

## 🧪 Testing

```bash
# Todos los tests
make test

# Solo unit tests
make test-unit

# Solo integration tests
make test-integration

# Con coverage (genera HTML)
make test-coverage
```

**Estado actual**: 46/48 tests pasando (95.8%)

---

## 🛠️ Comandos Útiles

```bash
# Desarrollo
make dev              # Iniciar API en modo desarrollo
make shell            # IPython shell para explorar

# Base de Datos
make migrate          # Ejecutar migraciones Cypher
make checks           # Health checks de Neo4j

# Calidad de Código
make lint             # Ruff linter
make format           # Black formatter
make type-check       # Mypy type checking
make quality          # Ejecuta lint + format + type-check

# Testing
make test             # Todos los tests
make test-cov         # Tests con coverage

# Utilidades
make clean            # Limpiar archivos generados
make help             # Ver todos los comandos
```

---

## 📚 Documentación

| Documento | Propósito | Audiencia |
|-----------|-----------|-----------|
| **README.md** (este) | Overview y quick start | Todos |
| **[ARCHITECTURE.md](ARCHITECTURE.md)** | Arquitectura completa del sistema | Developers/Architects |
| **[DEVELOPMENT.md](DEVELOPMENT.md)** | Guía de desarrollo y testing | Developers |
| **[INTEGRATION_GUIDE.md](INTEGRATION_GUIDE.md)** | Legacy ↔ Dynamic interop | Architects |

---

## 🎯 Ejemplo Completo

### 1. Crear Meta-Modelo (Cypher en Neo4j)

```cypher
// Crear definición de entidad "Assignment"
MATCH (t:Tenant {key: 'edu_demo'})
CREATE (t)-[:DEFINES]->(e:EntityDef {
    key: 'assignment',
    label: 'Assignment',
    icon: '📝',
    permissions: '{"create": ["teacher"], "read": ["student", "teacher"]}'
})

// Agregar propiedades
CREATE (e)-[:HAS_PROP]->(:PropDef {
    key: 'title',
    type: 'string',
    required: true,
    validations: '{"minLength": 3}',
    ui: '{"widget": "text-input", "label": "Title", "order": 1}'
})
```

### 2. Usar la API (Automático)

```bash
# Ver schema
curl http://localhost:8000/api/schema/edu_demo/assignment

# Crear assignment
curl -X POST http://localhost:8000/api/edu_demo/assignment \
  -H "Content-Type: application/json" \
  -d '{"title": "Homework 1", "dueDate": "2025-10-15"}'
```

**El backend automáticamente**:
- ✅ Lee el schema desde Neo4j
- ✅ Valida según PropDef
- ✅ Verifica permisos
- ✅ Crea el nodo

### 3. Frontend (React - Futuro)

```tsx
// Se renderiza automáticamente según el schema
<DynamicForm tenantKey="edu_demo" entityKey="assignment" />
```

---

## 🔐 Configuración

### Variables de Entorno

```bash
# Copiar template
cp env.template .env

# Editar credenciales de Neo4j Aura
nano .env
```

### Neo4j Aura (Cloud)

Ya configurado en `.env`:
- URI: `neo4j+s://4fafdec1.databases.neo4j.io`
- Database: `neo4j`

---

## 🚧 Tareas Pendientes

### 🔧 Urgent (Minutos)
1. Fix JSON escaping en email validation (5 min)
2. Verificar migrations de relaciones (10 min)

### 🚀 High Priority (Horas)
3. Frontend dinámico básico (4-6 hrs)
4. Policy engine avanzado (2-3 hrs)
5. Relaciones dinámicas (3-4 hrs)
6. Search & filtering dinámico (2-3 hrs)

### 🎨 Medium Priority (Días)
8. AI Agent integration (2-3 días)
9. RAG system foundation (3-4 días)
10. Advanced permissions (2-3 días)

**Ver [DEVELOPMENT.md](DEVELOPMENT.md) para más detalles**

---

## 🎓 Aprende Más

### Casos de Uso

1. **SaaS Education Platform**: Multi-tenant para institutos
2. **Sales CRM**: Pipeline dinámico adaptable
3. **Custom Business Apps**: TTM < 2 min

### Conceptos Clave

- **Data-Driven**: El comportamiento se define en Neo4j, no en código
- **Meta-Modelo**: EntityDef, PropDef, RelDef, Policy
- **Hybrid Architecture**: Legacy + Dynamic coexisten
- **Policy Engine**: Evaluador seguro sin `eval()`

---

## 🤝 Contribuir

```bash
# 1. Crear rama
git checkout -b feature/mi-feature

# 2. Desarrollar
# ... hacer cambios ...

# 3. Verificar calidad
make quality
make test

# 4. Commit y push
git commit -m "feat: mi feature"
git push origin feature/mi-feature
```

---

## 📝 Licencia

MIT License - Ver [LICENSE](LICENSE)

---

## 🙏 Stack

Construido con:
- [Neo4j](https://neo4j.com/) - Graph Database
- [FastAPI](https://fastapi.tiangolo.com/) - Web Framework
- [Pydantic](https://pydantic.dev/) - Data Validation
- [pytest](https://pytest.org/) - Testing Framework

---

**¿Listo para construir algo extraordinario?** 🚀

```bash
make dev
# Visita http://localhost:8000/docs
```

```

Ahora voy a crear el **ARCHITECTURE.md** consolidado con toda la información del VISUAL_ARCHITECTURE.md:

```markdown
# 🏛️ Latzu Platform - Arquitectura Completa

**Sistema Data-Driven Híbrido con Meta-Modelo en Neo4j**

Fecha: Octubre 2, 2025
Versión: 0.1.0 (Epic 1 - Complete)

---

## 📐 1. VISTA GENERAL DEL SISTEMA

```
┌────────────────────────────────────────────────────────────────┐
│                   LATZU PLATFORM - ARQUITECTURA                 │
├────────────────────────────────────────────────────────────────┤
│                                                                │
│  ┌────────────────────────────────────────────────────┐       │
│  │          FRONTEND (Futuro - E2)                     │       │
│  │  - React/Next.js                                    │       │
│  │  - <DynamicForm /> (renderiza según meta-modelo)   │       │
│  │  - <DynamicList /> (tabla genérica)                │       │
│  └─────────────┬──────────────────────────────────────┘       │
│                │ HTTP/REST                                     │
│                ↓                                               │
│  ┌────────────────────────────────────────────────────────┐   │
│  │       BACKEND - FastAPI (Actual - E1)                  │   │
│  │  ┌──────────────────┐    ┌──────────────────────┐     │   │
│  │  │ LEGACY SERVICES  │    │  DYNAMIC SYSTEM      │     │   │
│  │  │ ===============  │    │  ==============      │     │   │
│  │  │ • upsert_person()│    │ • MetaSchemaService  │     │   │
│  │  │ • upsert_context│    │ • DynamicEntity      │     │   │
│  │  │ • record_event() │    │   Service            │     │   │
│  │  │ • create_link()  │    │ • PolicyEngine       │     │   │
│  │  │                  │    │                      │     │   │
│  │  │ 📦 Hardcoded     │    │ 🌟 Data-Driven       │     │   │
│  │  │ ✅ Type-Safe     │    │ ✅ Flexible          │     │   │
│  │  └──────────────────┘    └──────────────────────┘     │   │
│  │               │                  │                     │   │
│  │               └─────────┬────────┘                     │   │
│  └──────────────────────┬──┴──────────────────────────────┘   │
│                         │ Neo4j Driver                        │
│                         ↓                                     │
│  ┌────────────────────────────────────────────────────────┐   │
│  │        NEO4J GRAPH DATABASE (Neo4j Aura)               │   │
│  │                                                        │   │
│  │  ┌──────────────┐         ┌────────────────┐         │   │
│  │  │ META-MODELO  │         │  BUSINESS DATA │         │   │
│  │  │ (Definiciones)│        │  (Instancias)  │         │   │
│  │  ├──────────────┤         ├────────────────┤         │   │
│  │  │ • Tenant     │         │ • Person       │         │   │
│  │  │ • EntityDef  │         │ • Context      │         │   │
│  │  │ • PropDef    │◄────────┤ • Event        │         │   │
│  │  │ • RelDef     │ define  │ • [Custom...]  │         │   │
│  │  │ • Policy     │         │                │         │   │
│  │  └──────────────┘         └────────────────┘         │   │
│  │                                                        │   │
│  │  ⭐ Ambos sistemas (Legacy + Dynamic) escriben/leen   │   │
│  │     los MISMOS nodos                                  │   │
│  └────────────────────────────────────────────────────────┘   │
│                                                                │
│                      ┌──────────────────┐                     │
│                      │   AI AGENT       │                     │
│                      │   (Futuro - E2+) │                     │
│                      │                  │                     │
│                      │  Solo escribe    │                     │
│                      │  Cypher en Neo4j │                     │
│                      └────────┬─────────┘                     │
│                               │                                │
│                               └──► (Crea EntityDef, PropDef...)│
│                                                                │
└────────────────────────────────────────────────────────────────┘
```

---

## 🔄 2. FLUJOS DE DATOS COMPLETOS

### 2.1 Flujo Legacy (Person/Context/Event)

```
Usuario/Script
     │ Python Code
     ▼
┌──────────────────────────────────┐
│  from packages.core.services     │
│  import upsert_person            │
│                                  │
│  person = upsert_person(         │
│    PersonCreate(                 │
│      tenant_key="edu_demo",      │
│      key="alice",                │
│      name="Alice Smith",         │
│      email="alice@example.com"   │
│    )                             │
│  )                               │
└────────┬─────────────────────────┘
         │ 1. Validación Pydantic (type-safe)
         ▼
┌─────────────────────────────────┐
│  PersonCreate Model             │
│  ✅ Email format                │
│  ✅ Required fields             │
│  ✅ String lengths              │
└────────┬────────────────────────┘
         │ 2. Cypher hardcoded
         ▼
┌─────────────────────────────────────────────┐
│  MERGE (p:Person {tenantKey: $t, key: $k}) │
│  ON CREATE SET p.name = ..., p.createdAt...│
│  ON MATCH SET p.updatedAt = ...            │
│  RETURN p                                  │
└────────┬────────────────────────────────────┘
         │ 3. Neo4j Driver
         ▼
┌──────────────────────────────────────────┐
│     NEO4J DATABASE                       │
│  (:Person {                              │
│    tenantKey: "edu_demo",                │
│    key: "alice",                         │
│    name: "Alice Smith",                  │
│    email: "alice@example.com",           │
│    createdAt: "2025-10-02T...",          │
│    updatedAt: "2025-10-02T..."           │
│  })                                      │
└────────┬─────────────────────────────────┘
         │ 4. Return Dict
         ▼
   {"key": "alice", "name": "Alice Smith", ...}
```

### 2.2 Flujo Dinámico (Cualquier Entidad)

```
Usuario/Frontend
     │ HTTP POST /api/edu_demo/person
     │ {"key": "bob", "name": "Bob Jones", "email": "bob@example.com"}
     ▼
┌─────────────────────────────────────────────┐
│  FastAPI Router (apps/api/routers/dynamic)  │
│  @router.post("/api/{tenant}/{entity}")     │
│  async def create_entity(...)               │
└────────┬────────────────────────────────────┘
         │ 1. Llamar DynamicEntityService
         ▼
┌────────────────────────────────────────────────────────────┐
│  DynamicEntityService.create()                             │
│                                                            │
│  PASO A: Lee meta-modelo                                  │
│  ┌──────────────────────────────────────┐                 │
│  │ MetaSchemaService.get_entity_schema()│                 │
│  │ MATCH (t:Tenant)-[:DEFINES]->(e)     │                 │
│  │ OPTIONAL MATCH (e)-[:HAS_PROP]->(p)  │                 │
│  │ RETURN e, collect(p)                 │                 │
│  └────────┬─────────────────────────────┘                 │
│           ▼                                                │
│  schema = {                                                │
│    "entity": {"key": "person", "label": "Person", ...},   │
│    "properties": [                                         │
│      {"key": "name", "type": "string", "required": true}, │
│      {"key": "email", "type": "string",                   │
│       "validations": {"pattern": "^[\\w.]+@..."}}         │
│    ]                                                       │
│  }                                                         │
├────────────────────────────────────────────────────────────┤
│  PASO B: Validar datos contra PropDef                     │
│  ✅ Check required                                         │
│  ✅ Check type (string/integer/date/...)                  │
│  ✅ Apply validations (minLength, pattern, enum, etc.)    │
│  ❌ ValidationError si falla                               │
├────────────────────────────────────────────────────────────┤
│  PASO C: Check permisos                                   │
│  1. Permisos básicos: {"create": ["admin", "teacher"]}    │
│  2. Políticas avanzadas (Policy nodes):                   │
│     expression: "role == 'admin' OR ..."                  │
│     → PolicyEngine.evaluate()                             │
│  ❌ PermissionDeniedError si no autorizado                 │
├────────────────────────────────────────────────────────────┤
│  PASO D: Construir Cypher dinámicamente                   │
│  label = schema['entity']['label']  # "Person"            │
│  cypher = f"CREATE (n:{label}) SET n = $data RETURN n"    │
├────────────────────────────────────────────────────────────┤
│  PASO E: Ejecutar en Neo4j                                │
└────────┬───────────────────────────────────────────────────┘
         ▼
┌──────────────────────────────────────────┐
│     NEO4J DATABASE                       │
│  (:Person {                              │
│    tenantKey: "edu_demo",                │
│    key: "bob",                           │
│    name: "Bob Jones",                    │
│    email: "bob@example.com",             │
│    createdAt: "2025-10-02T...",          │
│    updatedAt: "2025-10-02T..."           │
│  })                                      │
│  ⭐ MISMO FORMATO que Legacy!            │
└────────┬─────────────────────────────────┘
         │ PASO F: Return JSON
         ▼
   HTTP 201 Created
   {"key": "bob", "name": "Bob Jones", ...}
```

---

## 🏗️ 3. MODELO DE GRAFOS EN NEO4J

```
                    ┌──────────────────┐
                    │   (:Tenant)      │
                    │   key: "edu_demo"│
                    └────────┬─────────┘
                             │
              ┌──────────────┼──────────────┐
              │ :DEFINES     │ :DEFINES     │ :DEFINES
              ▼              ▼              ▼
   ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
   │ (:EntityDef) │ │ (:EntityDef) │ │ (:EntityDef) │
   │ key: person  │ │ key: context │ │ key: event   │
   │ label: Person│ │ label: Context│ │ label: Event│
   │ icon: 👤     │ │ icon: 📁     │ │ icon: ⚡     │
   │ permissions  │ │ permissions  │ │ permissions  │
   └──────┬───────┘ └──────┬───────┘ └──────┬───────┘
          │ :HAS_PROP      │ :HAS_PROP      │ :HAS_PROP
          ▼                ▼                ▼
   ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
   │ (:PropDef)   │ │ (:PropDef)   │ │ (:PropDef)   │
   │ key: name    │ │ key: name    │ │ key: action  │
   │ type: string │ │ type: string │ │ type: string │
   │ required: T  │ │ required: T  │ │ required: T  │
   └──────────────┘ └──────────────┘ └──────────────┘

          (:EntityDef)
               │ :POLICY
               ▼
      ┌──────────────────┐
      │   (:Policy)      │
      │   key: "admin_*" │
      │   scope: "entity"│
      │   action: "create│
      │   expression:    │
      │   "role=='admin'"│
      └──────────────────┘

══════════════════════════════════════════════════
         LOS NODOS DE NEGOCIO (INSTANCIAS)

 (:Person)           (:Context)          (:Event)
 tenantKey: edu_demo tenantKey: edu_demo tenantKey: edu_demo
 key: alice          key: math_101       id: evt_001
 name: Alice Smith   name: Math 101      action: user_login
 email: alice@...    type: course        timestamp: 2025-10-02
      │                   │                   │
      └─[:HAS_ROLE]───────┘                   │
             │                      [:TRIGGERED]
             └──────────────────────────────────┘
```

---

## 🎯 4. INTEGRACIÓN LEGACY ↔ DINÁMICO

### Coexistencia Perfecta - Mismo Dato, Dos Caminos

**ESCENARIO 1: Crear con Legacy, Leer con Dynamic**

```
Python Script                         Frontend React
     │ upsert_person()                      │
     ▼                                      │
┌──────────────┐                           │
│ Legacy Service│                           │
│ (hardcoded)  │                           │
└──────┬───────┘                           │
       │ Cypher hardcoded                  │
       ▼                                    │
┌─────────────────────┐                   │
│  NEO4J DATABASE     │                   │
│  (:Person {         │◄──────────────────┤
│    key: "charlie",  │  GET /api/edu_demo│
│    name: "Charlie"  │  /person/charlie  │
│  })                 │                   │
└─────────────────────┘                   │
                              ┌───────────▼────────┐
                              │ DynamicEntity      │
                              │ Service.get()      │
                              └────────────────────┘
                              ✅ Funciona!
```

**ESCENARIO 2: Crear con Dynamic, Leer con Legacy**

```
Frontend                          Python Script
     │ POST /api/edu_demo/person       │
     ▼                                 │
┌──────────────┐                      │
│ Dynamic API  │                      │
│ (data-driven)│                      │
└──────┬───────┘                      │
       │ Cypher dinámico              │
       ▼                               │
┌─────────────────────┐              │
│  NEO4J DATABASE     │              │
│  (:Person {         │◄─────────────┤
│    key: "diana",    │ find_by_key()│
│    name: "Diana"    │              │
│  })                 │              │
└─────────────────────┘              │
                          ┌──────────▼────────┐
                          │ from packages...  │
                          │ import find_person│
                          └───────────────────┘
                          ✅ Funciona!
```

**ESCENARIO 3: Entidad Custom (Solo Dynamic)**

```
AI Agent (Futuro)
     │ "Necesito exámenes con preguntas y puntaje"
     ▼
┌──────────────────────┐
│ AI escribe Cypher    │
│ directamente en Neo4j│
└──────┬───────────────┘
       │ CREATE (:EntityDef {key: "exam", ...})
       │ CREATE (:PropDef {key: "questions", ...})
       ▼
┌─────────────────────────┐
│  NEO4J META-MODEL       │
│  (:EntityDef {key:"exam})│
│    -[:HAS_PROP]->(...) │
└─────────┬───────────────┘
          │ Backend lee automáticamente
          ▼
┌──────────────────────────────┐
│  POST /api/edu_demo/exam     │
│  → Ya funciona!              │
│                              │
│  GET /schema/edu_demo/exam   │
│  → Frontend renderiza form   │
└──────────────────────────────┘

⭐ SIN escribir código Python/TypeScript
```

---

## 🔐 5. SISTEMA DE PERMISOS Y VALIDACIONES

### Validación Dinámica

```
REQUEST: POST /api/edu_demo/assignment
{
  "title": "Hw",        ← Muy corto!
  "maxScore": 150       ← Excede límite!
}
user_context = {"role": "student"}  ← No autorizado!

     ↓
┌───────────────────────────────────────────────┐
│  DynamicEntityService.create()                │
│                                               │
│  VALIDACIÓN 1: Leer Schema                    │
│  properties = [                               │
│    {                                          │
│      "key": "title",                          │
│      "type": "string",                        │
│      "required": true,                        │
│      "validations": {                         │
│        "minLength": 3,    ← CHECK!            │
│        "maxLength": 100                       │
│      }                                        │
│    },                                         │
│    {                                          │
│      "key": "maxScore",                       │
│      "type": "integer",                       │
│      "validations": {                         │
│        "min": 0,                              │
│        "max": 100        ← CHECK!             │
│      }                                        │
│    }                                          │
│  ]                                            │
│                                               │
│  VALIDACIÓN 2: _validate_data()               │
│  for prop in properties:                      │
│    value = data.get(prop['key'])              │
│    ✅ Check required                          │
│    ✅ Check type (string/int/...)             │
│    ✅ Apply validations:                      │
│       minLength: 3                            │
│       "Hw" (len=2) ❌                          │
│       max: 100                                │
│       150 > 100 ❌                             │
│                                               │
│  → errors.append("title too short")           │
│  → errors.append("maxScore > 100")            │
│                                               │
│  ❌ raise ValidationError(", ".join(errors))  │
└───────────────────────────────────────────────┘
     ↓
HTTP 400 Bad Request
{"detail": "'title' must be at least 3 characters..."}
```

### Policy Engine (Sin eval() - Seguro!)

```
Expression (string):
"role == 'admin' OR (role == 'teacher' AND context.type == 'course')"

    │ Parse
    ▼
AST (Abstract Syntax Tree):
{
  "op": "OR",
  "left": {"op": "==", "field": "role", "value": "admin"},
  "right": {
    "op": "AND",
    "left": {"op": "==", "field": "role", "value": "teacher"},
    "right": {"op": "==", "field": "context.type", "value": "course"}
  }
}

    │ Evaluate
    ▼
def evaluate(ast, context):
    if ast["op"] == "==":
        return get_field(context, ast["field"]) == ast["value"]
    elif ast["op"] == "AND":
        return evaluate(ast["left"], context) and ...
    elif ast["op"] == "OR":
        return evaluate(ast["left"], context) or ...

Context: {"role": "teacher", "context": {"type": "course"}}
Resultado: True ✅
```

---

## 🚀 6. CICLO DE VIDA COMPLETO: DE AI A USUARIO

### FASE 1: AI Agent crea nueva entidad (Futuro)

```
👤 Admin (WhatsApp/Chat):
"Necesito gestionar tareas. Cada tarea tiene:
 - Título (obligatorio)
 - Descripción
 - Fecha límite
 - Estado (pendiente/en progreso/completa)
 Solo profesores pueden crearlas"

     ↓
┌────────────────────────────────┐
│  AI Agent (LLM + Langchain)    │
│  - Analiza intent              │
│  - Extrae estructura           │
│  - Genera Cypher               │
└────────┬───────────────────────┘
         │ Solo escribe en Neo4j (NO genera código)
         ▼
┌─────────────────────────────────────────────────┐
│              NEO4J DATABASE                     │
│                                                 │
│  MATCH (t:Tenant {key: 'edu_demo'})             │
│  CREATE (t)-[:DEFINES]->(e:EntityDef {          │
│    key: 'task',                                 │
│    label: 'Task',                               │
│    icon: '📋',                                  │
│    permissions: '{"create": ["teacher"], ...}'  │
│  })                                             │
│                                                 │
│  CREATE (e)-[:HAS_PROP]->(:PropDef {            │
│    key: 'title',                                │
│    type: 'string',                              │
│    required: true,                              │
│    validations: '{"minLength": 3, ...}'         │
│  })                                             │
│  ...                                            │
└─────────────────────────────────────────────────┘

AI responde: ✅ "Entity 'Task' created! Ready to use."
```

### FASE 2: Frontend detecta y renderiza (Automático)

```
👤 Teacher abre la app
     ↓
┌─────────────────────────────────┐
│  Frontend (React)               │
│  useEffect(() => {              │
│    fetch('/api/schema/edu_demo')│
│  })                             │
└────────┬────────────────────────┘
         │ GET /api/schema/edu_demo
         ▼
┌──────────────────────────────────┐
│  Backend (FastAPI)               │
│  MetaSchemaService.list_entities)│
└────────┬─────────────────────────┘
         │ MATCH (t)-[:DEFINES]->(e:EntityDef)
         ▼
┌─────────────────────────────────┐
│    NEO4J DATABASE               │
│    Entities: [                  │
│      {key: "person", ...},      │
│      {key: "context", ...},     │
│      {key: "task", ...}  ← NEW! │
│    ]                            │
└────────┬────────────────────────┘
         ▼
┌─────────────────────────────────┐
│  Frontend recibe lista          │
│  → Renderiza menu:              │
│    - 👤 Persons                 │
│    - 📁 Contexts                │
│    - 📋 Tasks  ← Aparece auto!  │
└─────────────────────────────────┘
```

### FASE 3: Usuario crea tarea (Dinámico)

```
👤 Teacher hace click en "📋 Tasks" → "New Task"
     ↓
Frontend solicita schema → Renderiza formulario dinámico
     ↓
Teacher llena: "Review Unit 3", Due: 2025-10-15, Status: Pending
     ↓
POST /api/edu_demo/task
     ↓
DynamicEntityService:
  1. Lee schema ✅
  2. Valida datos ✅
  3. Check permisos ✅ (role "teacher" allowed)
  4. Construye Cypher: CREATE (n:Task) SET ...
  5. Ejecuta
     ↓
Neo4j crea nodo:
  (:Task {
    tenantKey: "edu_demo",
    key: "task_001",
    title: "Review Unit 3",
    ...
  })
     ↓
Frontend muestra: ✅ "Task created successfully!"
```

---

## 📊 7. ARQUITECTURA DE CAPAS

```
┌────────────────────────────────────────────────────┐
│  LAYER 1: PRESENTATION (apps/)                     │
│  - FastAPI routes                                  │
│  - HTTP request/response                           │
│  Files:                                            │
│  • apps/api/main.py        → FastAPI app          │
│  • apps/api/routers/dynamic.py → Generic CRUD     │
│  • apps/api/routers/schema.py  → Meta-model API   │
└────────────────────────────────────────────────────┘
              ↓ uses
┌────────────────────────────────────────────────────┐
│  LAYER 2: DOMAIN / BUSINESS LOGIC (packages/core/)│
│  - Business rules                                  │
│  - Entity models (Pydantic)                        │
│  - Service layer                                   │
│                                                    │
│  LEGACY SERVICES       DYNAMIC SERVICES            │
│  • upsert.py           • meta_schema.py            │
│  • links.py            • dynamic_entity.py         │
│  • events.py           • policies.py (shared)      │
└────────────────────────────────────────────────────┘
              ↓ uses
┌────────────────────────────────────────────────────┐
│  LAYER 3: INFRASTRUCTURE (packages/graph/,core/db/)│
│  - Neo4j connection                                │
│  - Database queries                                │
│  - Migrations                                      │
│                                                    │
│  Connection:                                       │
│  • core/db/connection.py → Neo4j driver           │
│  • core/db/session.py    → Session management     │
│                                                    │
│  Migrations:                                       │
│  • graph/migrations/*.cql                         │
│  • scripts/migrate.py → Migration runner          │
└────────────────────────────────────────────────────┘
              ↓ uses
┌────────────────────────────────────────────────────┐
│  LAYER 4: SHARED / FOUNDATION (packages/shared/)   │
│  - Configuration (Pydantic Settings)               │
│  - Logging (structlog)                             │
│  - Utilities (validators, datetime)                │
└────────────────────────────────────────────────────┘

DEPENDENCY RULE (Clean Architecture):
═════════════════════════════════════
  Presentation → Domain → Infrastructure → Shared

  ✅ Allowed: apps/ can import from core/
  ✅ Allowed: core/ can import from shared/
  ❌ Forbidden: shared/ cannot import from core/
  ❌ Forbidden: core/ cannot import from apps/
```

---

## 🎨 8. INTERFAZ PARA CAPA DE IA AUTÓNOMA (FUTURO)

### Arquitectura Propuesta

```
┌──────────────────────────────────────────────────────┐
│  AI LAYER - AUTONOMOUS AGENT                         │
│  - WhatsApp / Telegram bot                           │
│  - Voice interface                                   │
│  - Slack integration                                 │
│  - Web chat                                          │
└────────┬─────────────────────────────────────────────┘
         │ Natural Language
         ▼
┌──────────────────────────────────────────────────────┐
│  AI ORCHESTRATOR (packages/ai/)                      │
│  1. Intent Detection (LLM)                           │
│  2. Task Planning                                    │
│  3. Tool Selection                                   │
│  4. Execution                                        │
│  5. Response Generation                              │
└────────┬─────────────────────────────────────────────┘
         │
         ├──────────┬──────────┬──────────┬──────────┐
         ▼          ▼          ▼          ▼          ▼
 ┌──────────┐ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐
 │META-MODEL│ │ENTITY│ │QUERY │ │RAG   │ │EVENT │
 │MANAGER   │ │MGMT  │ │BUILD │ │ENGINE│ │LOG   │
 └────┬─────┘ └──┬───┘ └──┬───┘ └──┬───┘ └──┬───┘
      │          │        │        │        │
      └──────────┴────────┴────────┴────────┘
                   │
                   ▼
┌──────────────────────────────────────────────────────┐
│  EXISTING LATZU PLATFORM                             │
│  • MetaSchemaService                                 │
│  • DynamicEntityService                              │
│  • PolicyEngine                                      │
│  • Legacy Services                                   │
└────────┬─────────────────────────────────────────────┘
         ▼
┌──────────────────────────────────────────────────────┐
│  NEO4J GRAPH DATABASE                                │
└──────────────────────────────────────────────────────┘
```

### Ejemplo de Uso

```python
# Usuario (WhatsApp):
"Hola, necesito crear un sistema para gestionar exámenes.
Cada examen debe tener preguntas, puntaje máximo, y fecha."

    ↓

# AI Agent (LangChain):
1. Intent Detection:
   → CREATE_ENTITY_SCHEMA

2. Information Extraction:
   entity_name: "exam"
   properties: [
     {name: "questions", type: "json", required: true},
     {name: "maxScore", type: "integer", validations: {min: 0}},
     {name: "examDate", type: "datetime", required: true}
   ]

3. Call MetaModelManager:
   meta_manager = MetaModelManager()
   await meta_manager.create_entity_definition(
     tenant_key="edu_demo",
     entity_key="exam",
     label="Exam",
     icon="📝",
     properties=[...],
     permissions={"create": ["teacher"], ...}
   )

4. MetaModelManager → Neo4j:
   CREATE (:EntityDef {key: "exam", ...})
   CREATE (:PropDef {key: "questions", ...})
   ...

5. Verify:
   schema = await meta_schema_service.get_entity_schema("edu_demo", "exam")
   if schema:
     return "✅ Entity 'Exam' created successfully! Ready to use."
```

---

## 🔄 9. RESUMEN: ¿CÓMO FUNCIONA TODO?

### 1. META-MODELO (En Neo4j)
Define QUÉ entidades existen y CÓMO se comportan

- `(:EntityDef)` → Define tipo de entidad (Person, Task, etc.)
- `(:PropDef)` → Define propiedades con validaciones
- `(:RelDef)` → Define relaciones permitidas
- `(:Policy)` → Define permisos de acceso

### 2. BACKEND DINÁMICO (Python/FastAPI)
Lee el meta-modelo y ejecuta operaciones

- `MetaSchemaService` → Lee EntityDef/PropDef desde Neo4j
- `DynamicEntityService` → CRUD genérico basado en schema
- `PolicyEngine` → Evalúa permisos sin `eval()`

⭐ NO necesita conocer las entidades de antemano
⭐ Funciona con CUALQUIER entidad definida en Neo4j

### 3. FRONTEND DINÁMICO (React - Futuro)
Renderiza UI basándose en el meta-modelo

- `<DynamicForm />` → Lee PropDef, renderiza campos
- `<DynamicList />` → Lee PropDef, renderiza tabla
- `<DynamicView />` → Lee PropDef, renderiza detalle

⭐ NO necesita código específico por entidad
⭐ Adapta UI automáticamente según PropDef.ui

### 4. AI AGENT (LangChain - Futuro)
Escribe en el meta-modelo, NO genera código

```
Usuario: "Necesito gestionar exámenes"
AI: [Escribe Cypher] → CREATE (:EntityDef {key: "exam", ...})
Backend: [Lee automáticamente] → API funciona
Frontend: [Lee automáticamente] → UI aparece
```

⭐ TODO sin generar .py/.tsx
⭐ Solo datos en Neo4j

### 5. DATOS DE NEGOCIO (Neo4j)
Instancias creadas siguiendo el meta-modelo

- `(:Person)`, `(:Context)`, `(:Event)` → Core entities
- `(:Assignment)`, `(:Task)`, `(:Exam)` → Custom entities

⭐ Mismo formato independiente de cómo se crearon
⭐ Legacy y Dynamic escriben nodos idénticos

---

## 🎯 10. VENTAJAS CLAVE

✅ **Data-Driven**: Comportamiento definido por datos, no código
✅ **Flexible**: Agregar entidades sin deployar
✅ **Multi-Tenant**: Cada tenant tiene su propio meta-modelo
✅ **Seguro**: Policy engine sin `eval()`
✅ **Type-Safe**: Validaciones dinámicas basadas en PropDef
✅ **Escalable**: Misma API para todas las entidades
✅ **Testeable**: 48 tests garantizan funcionamiento
✅ **Hybrid**: Legacy y Dynamic coexisten
✅ **AI-Friendly**: AI solo escribe datos, no código
✅ **Future-Proof**: Preparado para RAG, Vector Search, etc.

---

## 📖 PRÓXIMOS PASOS

### E2 (En Progreso)
- ✅ Meta-modelo completo
- ✅ Backend dinámico
- ⏳ Frontend dinámico (React)
- ⏳ AI Agent básico

### E3 (RAG + Vector Search)
- Vector embeddings en Neo4j
- Semantic search
- LLM integration profunda
- Context-aware responses

### E4 (Production)
- Authentication (JWT)
- Rate limiting
- Monitoring (Prometheus)
- CI/CD
- Kubernetes deployment

### E5 (No-Code Builder)
- Visual meta-model editor
- Template engine
- Auto-generated UI
- One-click deploy

---

**Última actualización**: 2025-10-02
**Versión**: 0.1.0 (Epic 1 - Complete)

```

El archivo es muy grande. Lo voy a dividir en dos partes. Primero la arquitectura principal:

```markdown
# 🏛️ Latzu Platform - Arquitectura Completa

**Sistema Data-Driven Híbrido con Meta-Modelo en Neo4j**

Fecha: Octubre 2, 2025 | Versión: 0.1.0 (Epic 1 - Complete)

---

## 📐 1. PRINCIPIOS FUNDAMENTALES

### El Concepto Central

**El AI escribe datos en Neo4j. El backend lee y ejecuta. El frontend renderiza.**

```
Admin habla → AI escribe Cypher → Sistema funciona
                      ↓
              ┌─────────────────┐
              │ Meta-Modelo     │
              │ (EntityDef,     │
              │  PropDef, etc)  │
              └─────────────────┘
                 ↑           ↑
           Backend lee   Frontend lee
           y ejecuta     y renderiza
```

**NO hay**:
- ❌ Generación de código Python/TypeScript
- ❌ Builds o deploys
- ❌ Archivos .py/.tsx creados

**SÍ hay**:
- ✅ Meta-modelo en Neo4j
- ✅ Backend genérico que lee schema
- ✅ Frontend dinámico que renderiza según schema
- ✅ AI que solo modifica Neo4j

---

## 🏗️ 2. ARQUITECTURA GENERAL

```
┌──────────────────────────────────────────────────────────┐
│              LATZU PLATFORM - SISTEMA COMPLETO           │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  ┌─────────────────────────────────────────────┐        │
│  │      FRONTEND (Futuro - E2)                 │        │
│  │  - React/Next.js                            │        │
│  │  - <DynamicForm /> (renderiza según schema) │        │
│  └─────────────┬───────────────────────────────┘        │
│                │ HTTP/REST                               │
│                ↓                                         │
│  ┌───────────────────────────────────────────────────┐  │
│  │       BACKEND - FastAPI (Actual - E1)             │  │
│  │  ┌────────────────┐    ┌────────────────────┐    │  │
│  │  │ LEGACY         │    │  DYNAMIC SYSTEM    │    │  │
│  │  │ SERVICES       │    │                    │    │  │
│  │  │ • upsert_*()   │    │ • MetaSchema       │    │  │
│  │  │ • record_*()   │    │   Service          │    │  │
│  │  │                │    │ • DynamicEntity    │    │  │
│  │  │ 📦 Hardcoded   │    │   Service          │    │  │
│  │  │ ✅ Type-Safe   │    │ • PolicyEngine     │    │  │
│  │  │                │    │                    │    │  │
│  │  │                │    │ 🌟 Data-Driven     │    │  │
│  │  │                │    │ ✅ Flexible        │    │  │
│  │  └────────┬───────┘    └────────┬───────────┘    │  │
│  │           └─────────┬────────────┘                │  │
│  └──────────────────┬──┴─────────────────────────────┘  │
│                     │ Neo4j Driver                      │
│                     ↓                                   │
│  ┌────────────────────────────────────────────────┐    │
│  │    NEO4J GRAPH DATABASE (Neo4j Aura)           │    │
│  │                                                │    │
│  │  ┌──────────┐         ┌────────────┐         │    │
│  │  │META-MODEL│         │BUSINESS    │         │    │
│  │  │(Defs)    │◄────────│DATA        │         │    │
│  │  │• Tenant  │ define  │• Person    │         │    │
│  │  │• EntityDef│        │• Context   │         │    │
│  │  │• PropDef │         │• Event     │         │    │
│  │  │• Policy  │         │• [Custom]  │         │    │
│  │  └──────────┘         └────────────┘         │    │
│  │                                                │    │
│  │  ⭐ Ambos sistemas escriben/leen MISMOS nodos │    │
│  └────────────────────────────────────────────────┘    │
│                                                          │
│                  ┌──────────────┐                       │
│                  │  AI AGENT    │                       │
│                  │  (Futuro)    │                       │
│                  │ Solo escribe │                       │
│                  │ Cypher       │                       │
│                  └──────┬───────┘                       │
│                         │                                │
│                         └──► (Crea EntityDef...)        │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

---

## 🔄 3. FLUJOS DE DATOS

### 3.1 Flujo Legacy (Type-Safe)

```
Usuario/Script
     │ Python Code
     ▼
┌──────────────────────────────┐
│  upsert_person(             │
│    PersonCreate(            │
│      tenant_key="edu_demo", │
│      key="alice",           │
│      name="Alice Smith"     │
│    )                        │
│  )                          │
└────────┬─────────────────────┘
         │ 1. Validación Pydantic
         ▼
┌─────────────────────────────┐
│  PersonCreate Model         │
│  ✅ Email format            │
│  ✅ Required fields         │
│  ✅ String lengths          │
└────────┬────────────────────┘
         │ 2. Cypher hardcoded
         ▼
┌─────────────────────────────────────┐
│  MERGE (p:Person {tenantKey: ...) │
│  ON CREATE SET ...                │
│  RETURN p                         │
└────────┬────────────────────────────┘
         │ 3. Neo4j Driver
         ▼
┌──────────────────────────┐
│  NEO4J DATABASE          │
│  (:Person { ... })       │
└────────┬─────────────────┘
         │ 4. Return Dict
         ▼
   {"key": "alice", ...}
```

### 3.2 Flujo Dinámico (Data-Driven)

```
Usuario/Frontend
     │ HTTP POST /api/edu_demo/person
     │ {"key": "bob", "name": "Bob Jones"}
     ▼
┌──────────────────────────────────┐
│  FastAPI Router                  │
│  /api/{tenant}/{entity}          │
└────────┬─────────────────────────┘
         │ 1. DynamicEntityService
         ▼
┌──────────────────────────────────────────────┐
│  DynamicEntityService.create()               │
│                                              │
│  PASO A: Lee meta-modelo                    │
│  ┌────────────────────────────────┐         │
│  │ MetaSchemaService              │         │
│  │   .get_entity_schema()         │         │
│  │ MATCH (t)-[:DEFINES]->(e)      │         │
│  │ OPTIONAL MATCH (e)-[:HAS_PROP] │         │
│  └────────┬───────────────────────┘         │
│           ▼                                  │
│  schema = {                                  │
│    "entity": {"key": "person", ...},        │
│    "properties": [                          │
│      {"key": "name", "required": true},     │
│      {"key": "email", ...}                  │
│    ]                                        │
│  }                                          │
├──────────────────────────────────────────────┤
│  PASO B: Validar datos contra PropDef       │
│  ✅ Check required                           │
│  ✅ Check type                               │
│  ✅ Apply validations                        │
│  ❌ ValidationError si falla                 │
├──────────────────────────────────────────────┤
│  PASO C: Check permisos                     │
│  ✅ Permisos básicos                         │
│  ✅ Políticas avanzadas (PolicyEngine)       │
│  ❌ PermissionDeniedError si no autorizado   │
├──────────────────────────────────────────────┤
│  PASO D: Construir Cypher dinámicamente     │
│  label = schema['entity']['label']          │
│  cypher = f"CREATE (n:{label}) SET ..."     │
├──────────────────────────────────────────────┤
│  PASO E: Ejecutar en Neo4j                  │
└────────┬─────────────────────────────────────┘
         ▼
┌──────────────────────────┐
│  NEO4J DATABASE          │
│  (:Person { ... })       │
│  ⭐ MISMO FORMATO        │
│     que Legacy!          │
└────────┬─────────────────┘
         │ PASO F: Return JSON
         ▼
   HTTP 201 Created
   {"key": "bob", ...}
```

---

## 🏗️ 4. MODELO DE GRAFOS EN NEO4J

### Estructura del Meta-Modelo

```
            ┌──────────────────┐
            │   (:Tenant)      │
            │   key: "edu_demo"│
            └────────┬─────────┘
                     │
      ┌──────────────┼──────────────┐
      │ :DEFINES     │ :DEFINES     │ :DEFINES
      ▼              ▼              ▼
┌──────────┐  ┌──────────┐  ┌──────────┐
│EntityDef │  │EntityDef │  │EntityDef │
│person    │  │context   │  │event     │
│👤        │  │📁        │  │⚡        │
└────┬─────┘  └────┬─────┘  └────┬─────┘
     │ :HAS_PROP   │ :HAS_PROP   │ :HAS_PROP
     ▼             ▼             ▼
┌─────────┐  ┌─────────┐  ┌─────────┐
│PropDef  │  │PropDef  │  │PropDef  │
│name     │  │name     │  │action   │
│string   │  │string   │  │string   │
│req: T   │  │req: T   │  │req: T   │
└─────────┘  └─────────┘  └─────────┘

     (:EntityDef)
          │ :POLICY
          ▼
    ┌──────────┐
    │(:Policy) │
    │admin_*   │
    │"role==..." │
    └──────────┘

══════════════════════════════════════
    NODOS DE NEGOCIO (INSTANCIAS)

(:Person)        (:Context)      (:Event)
key: alice       key: math_101   id: evt_001
name: Alice      name: Math 101  action: login
email: alice@... type: course    timestamp: ...
     │                │               │
     └─[:HAS_ROLE]────┘               │
            │              [:TRIGGERED]
            └──────────────────────────┘
```

### Nodos del Meta-Modelo

**EntityDef** - Define una entidad:
```json
{
  "tenantKey": "edu_demo",
  "key": "assignment",
  "label": "Assignment",
  "icon": "📝",
  "permissions": {"create": ["teacher"], "read": ["*"]}
}
```

**PropDef** - Define propiedades:
```json
{
  "entityKey": "assignment",
  "key": "title",
  "type": "string",
  "required": true,
  "validations": {"minLength": 3, "maxLength": 100},
  "ui": {
    "widget": "text-input",
    "label": "Title",
    "order": 1
  }
}
```

**Policy** - Define permisos:
```json
{
  "entityKey": "assignment",
  "key": "teachers_only",
  "action": "create",
  "expression": "role == 'teacher' OR role == 'admin'"
}
```

---

## 🎯 5. INTEGRACIÓN LEGACY ↔ DINÁMICO

### Coexistencia Perfecta

**ESCENARIO 1: Crear con Legacy, Leer con Dynamic**

```
Python Script              Frontend React
     │                          │
     │ upsert_person()           │
     ▼                          │
Legacy Service                  │
(Cypher hardcoded)              │
     │                          │
     ▼                          │
NEO4J DATABASE ◄────────────────┤
(:Person {...})    GET /api/.../person
                               │
                   DynamicEntityService.get()
                               │
                               ▼
                          ✅ Funciona!
```

**ESCENARIO 2: Crear con Dynamic, Leer con Legacy**

```
Frontend                 Python Script
     │                          │
     │ POST /api/.../person     │
     ▼                          │
Dynamic API                     │
(Cypher dinámico)               │
     │                          │
     ▼                          │
NEO4J DATABASE ◄────────────────┤
(:Person {...})   find_by_key() │
                               │
                   Legacy Service
                               │
                               ▼
                          ✅ Funciona!
```

**ESCENARIO 3: Entidad Custom (Solo Dynamic)**

```
AI Agent
     │ "Necesito exámenes"
     ▼
┌──────────────────┐
│ AI escribe       │
│ Cypher en Neo4j  │
└────────┬─────────┘
         │ CREATE (:EntityDef {key: "exam"})
         ▼
┌──────────────────┐
│  NEO4J           │
│  (:EntityDef)    │
│    -[:HAS_PROP]  │
└────────┬─────────┘
         │ Backend lee automáticamente
         ▼
POST /api/.../exam → Ya funciona!
GET /schema/.../exam → Frontend renderiza!

⭐ SIN escribir código
```

---

## 🔐 6. SISTEMA DE PERMISOS Y VALIDACIONES

### Validación Dinámica

```
REQUEST: POST /api/edu_demo/assignment
{
  "title": "Hw",  ← Muy corto! (minLength: 3)
  "maxScore": 150 ← Excede! (max: 100)
}

     ↓
DynamicEntityService.create()
     │
     ├─► Lee schema desde Neo4j
     ├─► Valida contra PropDef:
     │   • "title": len < 3 ❌
     │   • "maxScore": 150 > 100 ❌
     │
     └─► ValidationError
          ↓
HTTP 400 Bad Request
{"detail": "'title' must be >= 3 chars, 'maxScore' <= 100"}
```

### Policy Engine (Seguro - Sin eval())

```
Expression:
"role == 'admin' OR (role == 'teacher' AND context.type == 'course')"

    │ Parse → AST
    ▼
{
  "op": "OR",
  "left": {"op": "==", "field": "role", "value": "admin"},
  "right": {
    "op": "AND",
    "left": {"op": "==", "field": "role", "value": "teacher"},
    "right": {"op": "==", "field": "context.type", "value": "course"}
  }
}

    │ Evaluate
    ▼
Context: {"role": "teacher", "context": {"type": "course"}}
Resultado: True ✅
```

---

## 📊 7. ARQUITECTURA DE CAPAS

```
┌────────────────────────────────────────────────┐
│  LAYER 1: PRESENTATION (apps/)                 │
│  • FastAPI routes                              │
│  • apps/api/routers/dynamic.py → Generic CRUD │
│  • apps/api/routers/schema.py → Meta-model API│
└────────────────────────────────────────────────┘
              ↓ uses
┌────────────────────────────────────────────────┐
│  LAYER 2: DOMAIN (packages/core/)              │
│  • Business logic                              │
│  • Pydantic models                             │
│  • Legacy: upsert.py, links.py, events.py     │
│  • Dynamic: meta_schema.py, dynamic_entity.py │
│  • Shared: policies.py                        │
└────────────────────────────────────────────────┘
              ↓ uses
┌────────────────────────────────────────────────┐
│  LAYER 3: INFRASTRUCTURE (graph/, core/db/)    │
│  • Neo4j connection                            │
│  • Migrations (*.cql)                          │
│  • scripts/migrate.py                          │
└────────────────────────────────────────────────┘
              ↓ uses
┌────────────────────────────────────────────────┐
│  LAYER 4: SHARED (packages/shared/)            │
│  • Config (Pydantic Settings)                  │
│  • Logging (structlog)                         │
│  • Utils (validators, datetime)                │
└────────────────────────────────────────────────┘

DEPENDENCY RULE:
═════════════════
Presentation → Domain → Infrastructure → Shared

✅ apps/ can import from core/
✅ core/ can import from shared/
❌ shared/ CANNOT import from core/
❌ core/ CANNOT import from apps/
```

---

## 🚀 8. CICLO COMPLETO: DE AI A USUARIO

### FASE 1: AI crea entidad

```
Admin: "Necesito gestionar tareas con título, descripción y fecha"
    ↓
AI Agent analiza → Genera Cypher
    ↓
CREATE (:EntityDef {key: 'task', label: 'Task', icon: '📋'})
CREATE (EntityDef)-[:HAS_PROP]->(:PropDef {key: 'title', type: 'string', required: true})
...
    ↓
AI: "✅ Entity 'Task' created! Ready to use."
```

### FASE 2: Frontend detecta

```
Teacher abre app
    ↓
Frontend: GET /api/schema/edu_demo
    ↓
Backend: MetaSchemaService.list_entities()
    ↓
Neo4j retorna: [person, context, task ← NEW!]
    ↓
Frontend renderiza menu con "📋 Tasks"
```

### FASE 3: Usuario crea

```
Teacher: Click "New Task" → Llena formulario
    ↓
Frontend: POST /api/edu_demo/task {...}
    ↓
DynamicEntityService:
  1. Lee schema ✅
  2. Valida ✅
  3. Check permisos ✅
  4. CREATE (n:Task) SET ...
    ↓
Neo4j: (:Task {title: "...", ...})
    ↓
Frontend: "✅ Task created!"
```

**TODO automático - SIN código**

---

## ✨ 9. VENTAJAS CLAVE

✅ **Data-Driven**: Comportamiento en Neo4j, no código
✅ **Flexible**: Agregar entidades sin deployar
✅ **Multi-Tenant**: Schema por tenant
✅ **Seguro**: Policy engine sin `eval()`
✅ **Type-Safe**: Validaciones dinámicas
✅ **Escalable**: Misma API para todo
✅ **Testeable**: 48 tests (46 pasando)
✅ **Hybrid**: Legacy + Dynamic coexisten
✅ **AI-Friendly**: AI solo escribe datos
✅ **Future-Proof**: Preparado para RAG

---

## 📋 10. PRÓXIMOS PASOS

### E2 (Actual)
- ✅ Meta-modelo completo
- ✅ Backend dinámico
- ⏳ Frontend dinámico
- ⏳ AI Agent básico

### E3 (RAG)
- Vector embeddings
- Semantic search
- LLM integration

### E4 (Production)
- Authentication
- Monitoring
- CI/CD
- Kubernetes

### E5 (No-Code)
- Visual editor
- Templates
- Auto-generated UI

---

**Ver también**:
- [INTEGRATION_GUIDE.md](INTEGRATION_GUIDE.md) - Detalles de Legacy ↔ Dynamic
- [DEVELOPMENT.md](DEVELOPMENT.md) - Guía de desarrollo y testing

---

**Última actualización**: 2025-10-02 | **Versión**: 0.1.0

```

Déjame primero eliminar el ARCHITECTURE.md antiguo y crear uno más conciso:

Ahora creo un ARCHITECTURE.md más conciso con lo esencial:

Perfecto. Ahora voy a crear el archivo **DEVELOPMENT.md** consolidado con setup, testing y tareas pendientes:

Perfecto! Ahora actualizo el TODO y elimino los archivos redundantes:

Ahora voy a eliminar los archivos redundantes:

Perfecto! Eliminados 12 archivos redundantes. Ahora solo quedan 7 archivos de documentación. Voy a actualizar el INTEGRATION_GUIDE.md para que sea más conciso:

Ahora creo un INTEGRATION_GUIDE.md conciso con lo esencial de la integración:

Perfecto! Voy a actualizar el TODO y crear un resumen de lo realizado:

Excelente! Ahora voy a verificar el resultado final:

## ✅ Consolidación Completada

He consolidado exitosamente toda la documentación del proyecto. Aquí está el resumen:

### 📊 Resultado

**ANTES**: 19 archivos de documentación (dispersos y redundantes)

**DESPUÉS**: 7 archivos consolidados

| Archivo | Tamaño | Propósito |
|---------|--------|-----------|
| **README.md** | 12K | Overview, quick start, API, comandos esenciales |
| **ARCHITECTURE.md** | 8K | Arquitectura del sistema (conciso) |
| **DEVELOPMENT.md** | 12K | Setup, testing, troubleshooting, tareas pendientes |
| **INTEGRATION_GUIDE.md** | 12K | Integración Legacy ↔ Dynamic |
| **VISUAL_ARCHITECTURE.md** | 92K | Documentación técnica detallada (referencia) |
| **CONTRIBUTING.md** | 8K | Guía de contribución |
| **WELCOME.md** | 12K | Bienvenida al proyecto |

**Total**: 3,940 líneas (vs ~8,000+ antes)

---

### 🗑️ Archivos Eliminados (12)

1. PROJECT_SUMMARY.md
2. E1_COMPLETE.md
3. E1_HANDOFF.md
4. E1_PROGRESS.md
5. QUICKSTART.md
6. SETUP.md
7. TESTING_GUIDE.md
8. DYNAMIC_SYSTEM_EXAMPLES.md
9. AI_METAMODEL_GUIDE.md
10. QUICK_REFERENCE.md
11. NEXT_TASKS.md
12. FINAL_SUMMARY.md

---

### 📝 Contenido Consolidado

#### **README.md** (Nuevo)
- Overview del proyecto
- Estado actual (95% Epic 1 completado)
- Quick start (5 minutos)
- Arquitectura general
- API endpoints esenciales
- Comandos útiles
- Ejemplo completo

#### **ARCHITECTURE.md** (Actualizado)
- Concepto central del sistema
- Arquitectura general
- Flujos Legacy y Dinámico
- Modelo de grafos en Neo4j
- Integración de sistemas
- Validaciones y permisos
- Policy engine
- Ventajas clave

#### **DEVELOPMENT.md** (Nuevo)
- Quick setup (5 minutos)
- Prerrequisitos detallados
- Configuración paso a paso
- Testing (unit + integration)
- Comandos de desarrollo
- Troubleshooting
- Cypher queries útiles
- **Tareas pendientes organizadas**:
  - 🚨 URGENT (minutos)
  - 🚀 HIGH PRIORITY (horas)
  - 🎨 MEDIUM PRIORITY (días)
  - 📦 LOW PRIORITY (días)

#### **INTEGRATION_GUIDE.md** (Actualizado)
- Concepto: Legacy + Dynamic
- Tipos de entidades
- Workflows de uso
- Escenarios de interoperabilidad
- Setup y verificación
- Comparación detallada
- Ejemplos completos

---

### 🎯 Información Clave Ahora en un Solo Lugar

- **Quick start**: README.md
- **Arquitectura**: ARCHITECTURE.md
- **Desarrollo**: DEVELOPMENT.md
- **Integración**: INTEGRATION_GUIDE.md
- **Referencia técnica detallada**: VISUAL_ARCHITECTURE.md (se mantiene)

---

### ✨ Beneficios

✅ **Menos archivos** - De 19 a 7 (63% reducción)
✅ **Información actualizada** - Todo basado en VISUAL_ARCHITECTURE.md (más reciente)
✅ **Mejor organización** - Cada archivo tiene un propósito claro
✅ **Sin redundancia** - Información consolidada eficientemente
✅ **Más limpio** - Fácil de navegar y encontrar información
✅ **Listo para continuar** - Toda la info de integración y tareas pendientes disponible

---

### 🚀 Próximos Pasos

Ahora puedes:
1. **Revisar README.md** - Para el overview completo
2. **Ver DEVELOPMENT.md** - Para las tareas pendientes (Quick Wins: 2 horas para 100% tests)
3. **Consultar ARCHITECTURE.md** - Para entender el sistema
4. **Usar INTEGRATION_GUIDE.md** - Para trabajar con Legacy + Dynamic

**La documentación está lista y actualizada para continuar el desarrollo** 🎉

---

**User**

do you think from this could be created a RAG system

---

**Cursor**

¡**Absolutamente SÍ!** 🎯 De hecho, este sistema está **PERFECTAMENTE diseñado** para convertirse en un sistema RAG. Déjame explicarte por qué y cómo:

## 🌟 Por Qué Este Sistema es IDEAL para RAG

### 1. **Neo4j con Vector Search Nativo**

Neo4j 5.x ya tiene soporte para **vector embeddings y similarity search**:

```cypher
// Crear índice de vectores
CREATE VECTOR INDEX entity_embeddings
FOR (n:Entity)
ON n.embedding
OPTIONS {
  indexConfig: {
    `vector.dimensions`: 1536,
    `vector.similarity_function`: 'cosine'
  }
}

// Buscar similar
MATCH (n:Entity)
WHERE n.embedding IS NOT NULL
CALL db.index.vector.queryNodes('entity_embeddings', 5, $query_embedding)
YIELD node, score
RETURN node, score
```

### 2. **Estructura de Grafos = Contexto Rico**

El sistema de grafos es **superior a vector stores tradicionales** porque:

```
Vector Store Simple:
Document1 → [embedding]
Document2 → [embedding]
❌ Sin contexto relacional

Latzu Platform (Graph + Vectors):
(:Assignment {embedding}) -[:BELONGS_TO]→ (:Course)
                          ←[:CREATED_BY]- (:Teacher)
                          ←[:SUBMITTED]- (:Student)
✅ Embeddings + relaciones + meta-modelo
```

### 3. **Meta-Modelo = Comprensión Estructurada**

El sistema **ya sabe** qué significa cada entidad:

```python
# RAG query: "¿Qué tareas tengo pendientes?"
# El sistema conoce:
- EntityDef(assignment) → Estructura de tareas
- PropDef(dueDate) → Fecha límite
- PropDef(status) → Estado actual
- Policy → Permisos de acceso

# Puede generar queries inteligentes:
MATCH (s:Student {key: $user_key})-[:ENROLLED_IN]->(c:Course)
MATCH (c)<-[:BELONGS_TO]-(a:Assignment)
WHERE a.status = 'published'
  AND a.dueDate > datetime()
  AND NOT (s)-[:SUBMITTED]->(a)
RETURN a
ORDER BY a.dueDate
```

---

## 🏗️ Arquitectura RAG Propuesta

```
┌────────────────────────────────────────────────────┐
│                    USER                            │
│  "¿Qué assignments tengo sobre álgebra?"          │
└─────────────────┬──────────────────────────────────┘
                  │ Natural Language
                  ▼
┌────────────────────────────────────────────────────┐
│              RAG ORCHESTRATOR                      │
│  1. Embed query → [vector]                        │
│  2. Vector search → Find similar entities          │
│  3. Graph traversal → Get context                 │
│  4. LLM generation → Answer with context          │
└─────────────────┬──────────────────────────────────┘
                  │
      ┌───────────┼───────────┬───────────┐
      ▼           ▼           ▼           ▼
┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐
│ Vector  │ │ Graph   │ │ Meta    │ │ LLM     │
│ Search  │ │ Context │ │ Schema  │ │ Client  │
│ (Neo4j) │ │ (Cypher)│ │ Service │ │(OpenAI) │
└────┬────┘ └────┬────┘ └────┬────┘ └────┬────┘
     │           │           │           │
     └───────────┴───────────┴───────────┘
                  │
                  ▼
┌────────────────────────────────────────────────────┐
│        NEO4J GRAPH DATABASE + VECTORS              │
│                                                    │
│  (:Assignment {                                    │
│    title: "Linear Algebra Homework",              │
│    description: "Solve systems of equations...",  │
│    embedding: [0.023, -0.154, ...]  ← Vector!     │
│  })-[:BELONGS_TO]→(:Course {name: "Math 101"})   │
│                                                    │
│  ⭐ Datos + Embeddings + Relaciones               │
└────────────────────────────────────────────────────┘
```

---

## 🔧 Implementación Paso a Paso

### FASE 1: Vector Embeddings (2-3 días)

**Archivo nuevo**: `packages/ai/embeddings.py`

```python
from openai import OpenAI
import json

class EmbeddingService:
    def __init__(self):
        self.client = OpenAI()
        self.model = "text-embedding-3-small"

    def generate_embedding(self, text: str) -> list[float]:
        """Genera embedding para un texto"""
        response = self.client.embeddings.create(
            model=self.model,
            input=text
        )
        return response.data[0].embedding

    def embed_entity(self, entity_data: dict, schema: dict) -> list[float]:
        """
        Genera embedding para una entidad según su schema.
        Combina campos relevantes (title, description, etc.)
        """
        # Extraer campos de texto según PropDef
        text_fields = []
        for prop in schema['properties']:
            if prop['type'] in ['string', 'text']:
                value = entity_data.get(prop['key'])
                if value:
                    text_fields.append(f"{prop['key']}: {value}")

        combined_text = " | ".join(text_fields)
        return self.generate_embedding(combined_text)
```

**Modificar**: `packages/core/services/dynamic_entity.py`

```python
class DynamicEntityService:
    def __init__(self):
        # ... existing code ...
        self.embedding_service = EmbeddingService()

    async def create(self, tenant_key, entity_key, data, user_context):
        # ... validaciones existentes ...

        # NUEVO: Generar embedding
        if self._should_embed(schema):
            embedding = self.embedding_service.embed_entity(data, schema)
            data['embedding'] = embedding

        # ... crear en Neo4j ...
```

**Neo4j Setup**:

```cypher
// Crear índice de vectores para cada entidad
CREATE VECTOR INDEX assignment_embeddings
FOR (n:Assignment)
ON n.embedding
OPTIONS {
  indexConfig: {
    `vector.dimensions`: 1536,
    `vector.similarity_function`: 'cosine'
  }
};

CREATE VECTOR INDEX person_embeddings
FOR (n:Person)
ON n.embedding
OPTIONS {indexConfig: {`vector.dimensions`: 1536}};
```

---

### FASE 2: Semantic Search (1-2 días)

**Archivo nuevo**: `packages/ai/search.py`

```python
class SemanticSearchService:
    def __init__(self):
        self.embedding_service = EmbeddingService()
        self.db = get_driver()

    async def search(
        self,
        tenant_key: str,
        entity_key: str,
        query: str,
        limit: int = 5,
        filters: dict = None
    ) -> list[dict]:
        """
        Búsqueda semántica con filtros opcionales
        """
        # 1. Generar embedding de la query
        query_embedding = self.embedding_service.generate_embedding(query)

        # 2. Vector search en Neo4j
        schema = await self.meta_schema_service.get_entity_schema(
            tenant_key, entity_key
        )
        label = schema['entity']['label']

        cypher = f"""
        MATCH (n:{label} {{tenantKey: $tenant_key}})
        WHERE n.embedding IS NOT NULL
        """

        # Agregar filtros opcionales
        if filters:
            for key, value in filters.items():
                cypher += f" AND n.{key} = ${key}"

        cypher += """
        CALL db.index.vector.queryNodes($index_name, $limit, $query_embedding)
        YIELD node, score
        WHERE node = n
        RETURN node, score
        ORDER BY score DESC
        """

        with self.db.session() as session:
            result = session.run(
                cypher,
                tenant_key=tenant_key,
                index_name=f"{entity_key}_embeddings",
                limit=limit,
                query_embedding=query_embedding,
                **filters or {}
            )

            return [
                {
                    **dict(record['node']),
                    'similarity_score': record['score']
                }
                for record in result
            ]
```

**API Endpoint**: `apps/api/routers/search.py`

```python
@router.post("/search/{tenant_key}/{entity_key}")
async def semantic_search(
    tenant_key: str,
    entity_key: str,
    query: str,
    limit: int = 5,
    filters: dict = None
):
    """
    Búsqueda semántica en entidades

    Example:
    POST /search/edu_demo/assignment
    {
      "query": "tareas sobre álgebra lineal",
      "limit": 5,
      "filters": {"status": "published"}
    }
    """
    search_service = get_semantic_search_service()

    results = await search_service.search(
        tenant_key, entity_key, query, limit, filters
    )

    return {"results": results, "query": query}
```

---

### FASE 3: Graph-Enhanced RAG (2-3 días)

**La magia**: Combinar vector search con graph traversal

```python
class RAGService:
    async def query(
        self,
        tenant_key: str,
        user_key: str,
        question: str
    ) -> dict:
        """
        RAG completo: Vector search + Graph context + LLM
        """
        # 1. Vector search para encontrar entidades relevantes
        initial_results = await self.semantic_search.search(
            tenant_key=tenant_key,
            entity_key="assignment",  # o detectar automáticamente
            query=question,
            limit=3
        )

        # 2. Graph traversal para obtener contexto completo
        context_data = []
        for result in initial_results:
            # Obtener relaciones y entidades conectadas
            context = await self._get_graph_context(
                tenant_key, result['key']
            )
            context_data.append({
                'entity': result,
                'context': context
            })

        # 3. Construir prompt con contexto
        prompt = self._build_rag_prompt(question, context_data)

        # 4. LLM generation
        response = await self.llm_client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "Eres un asistente..."},
                {"role": "user", "content": prompt}
            ]
        )

        return {
            "question": question,
            "answer": response.choices[0].message.content,
            "sources": [r['key'] for r in initial_results],
            "context_used": len(context_data)
        }

    async def _get_graph_context(self, tenant_key, entity_key):
        """
        Obtener contexto del grafo para una entidad
        """
        cypher = """
        MATCH (e:Assignment {tenantKey: $tenant_key, key: $entity_key})
        OPTIONAL MATCH (e)-[:BELONGS_TO]->(c:Course)
        OPTIONAL MATCH (e)<-[:CREATED_BY]-(t:Teacher)
        OPTIONAL MATCH (e)<-[s:SUBMITTED]-(student:Student)
        RETURN e, c, t, collect(student) as students, count(s) as submissions
        """

        # Ejecutar y estructurar contexto
        # ...
```

---

## 🎯 Casos de Uso RAG

### 1. **Preguntas sobre Contenido**

```python
User: "¿Qué assignments tengo sobre álgebra lineal?"

RAG System:
1. Embedding query → [0.123, -0.456, ...]
2. Vector search → Find assignments con "linear algebra"
3. Graph context → Get course, teacher, due date
4. LLM answer → "Tienes 2 assignments:
   - 'Linear Systems' de Prof. Smith, due Oct 15
   - 'Matrix Operations' de Prof. Jones, due Oct 20"
```

### 2. **Recomendaciones Contextuales**

```python
User: "Recomiéndame materiales para estudiar ecuaciones"

RAG System:
1. Vector search → Documents similares a "ecuaciones"
2. Graph traverse → Related assignments, courses, resources
3. Ranking → Por relevancia + contexto del usuario
4. LLM → "Basado en tu curso actual (Math 101),
          te recomiendo: [lista personalizada]"
```

### 3. **Análisis de Patrones**

```python
Teacher: "¿Cómo están los estudiantes con las tareas de álgebra?"

RAG System:
1. Vector search → Assignments sobre álgebra
2. Graph analysis → Student submissions, scores
3. Statistical context → Completion rate, average score
4. LLM → "El 75% de estudiantes completó las tareas.
          Promedio: 82/100. Área difícil: sistemas lineales."
```

---

## ✨ Ventajas Únicas de Este Sistema para RAG

### 1. **Graph + Vectors = Superpoderes**

```
Vector DB tradicional:
- Búsqueda por similitud ✅
- Sin contexto relacional ❌

Latzu Platform:
- Búsqueda por similitud ✅
- Relaciones semánticas ✅
- Meta-modelo para estructura ✅
- Multi-tenant isolation ✅
- Permisos integrados ✅
```

### 2. **Meta-Modelo = Queries Inteligentes**

El sistema **sabe cómo buscar** porque conoce la estructura:

```python
# Query: "tareas pendientes"
# El sistema sabe:
- Assignment tiene PropDef(status)
- Status puede ser "published", "draft", "closed"
- Hay relación SUBMITTED entre Student y Assignment

# Genera Cypher inteligente automáticamente
```

### 3. **Multi-Tenant RAG**

Cada tenant tiene su propio:
- Vector space
- Graph context
- Permisos
- Meta-modelo

```python
# Mismo código sirve para:
tenant_edu: RAG sobre assignments, courses
tenant_sales: RAG sobre leads, deals
tenant_hr: RAG sobre employees, reviews
```

---

## 📊 Roadmap RAG

### Epic 3: RAG Foundation (3-4 semanas)

**Semana 1**:
- [ ] Integrar OpenAI embeddings
- [ ] Crear índices de vectores en Neo4j
- [ ] Auto-embedding en entity creation

**Semana 2**:
- [ ] Semantic search service
- [ ] API endpoints para búsqueda
- [ ] Testing de similarity search

**Semana 3**:
- [ ] Graph context retrieval
- [ ] RAG orchestrator
- [ ] LLM integration (GPT-4)

**Semana 4**:
- [ ] Frontend chat interface
- [ ] Query examples y templates
- [ ] Documentación RAG

---

## 💡 Ejemplo Completo

```python
# Usuario hace pregunta
question = "¿Qué tareas tengo sobre matrices esta semana?"

# RAG System
rag = RAGService()
response = await rag.query(
    tenant_key="edu_demo",
    user_key="alice",
    question=question
)

# Response:
{
  "question": "¿Qué tareas tengo sobre matrices esta semana?",
  "answer": """
    Tienes 2 tareas sobre matrices esta semana:

    1. **Matrix Operations** (Due: Oct 15, 23:59)
       - Curso: Linear Algebra (Prof. Smith)
       - Status: No entregada
       - Puntos: 100

    2. **Determinants and Inverses** (Due: Oct 18, 23:59)
       - Curso: Linear Algebra (Prof. Smith)
       - Status: En progreso (50% completado)
       - Puntos: 80

    Te recomiendo priorizar la primera porque vence antes.
  """,
  "sources": ["hw_123", "hw_145"],
  "context_used": 2
}
```

---

## 🚀 Conclusión

**SÍ, este sistema es PERFECTO para RAG porque**:

✅ **Neo4j con vectors nativos** - No necesitas vector DB separada
✅ **Graph context** - Contexto relacional rico
✅ **Meta-modelo** - Comprensión estructurada automática
✅ **Multi-tenant** - RAG aislado por tenant
✅ **Ya tiene API** - Solo agregar endpoints RAG
✅ **Permisos integrados** - RAG respeta permisos
✅ **Escalable** - Arquitectura preparada

**El sistema actual es la BASE IDEAL. Solo falta agregar la capa RAG** 🎯

¿Quieres que empiece a implementar la Fase 1 (Vector Embeddings)? 🚀

```plaintext
// Crear índice de vectores
CREATE VECTOR INDEX entity_embeddings
FOR (n:Entity)
ON n.embedding
OPTIONS {
  indexConfig: {
    `vector.dimensions`: 1536,
    `vector.similarity_function`: 'cosine'
  }
}

// Buscar similar
MATCH (n:Entity)
WHERE n.embedding IS NOT NULL
CALL db.index.vector.queryNodes('entity_embeddings', 5, $query_embedding)
YIELD node, score
RETURN node, score
```

```plaintext
Vector Store Simple:
Document1 → [embedding]
Document2 → [embedding]
❌ Sin contexto relacional

Latzu Platform (Graph + Vectors):
(:Assignment {embedding}) -[:BELONGS_TO]→ (:Course)
                          ←[:CREATED_BY]- (:Teacher)
                          ←[:SUBMITTED]- (:Student)
✅ Embeddings + relaciones + meta-modelo
```

```python
# RAG query: "¿Qué tareas tengo pendientes?"
# El sistema conoce:
- EntityDef(assignment) → Estructura de tareas
- PropDef(dueDate) → Fecha límite
- PropDef(status) → Estado actual
- Policy → Permisos de acceso

# Puede generar queries inteligentes:
MATCH (s:Student {key: $user_key})-[:ENROLLED_IN]->(c:Course)
MATCH (c)<-[:BELONGS_TO]-(a:Assignment)
WHERE a.status = 'published'
  AND a.dueDate > datetime()
  AND NOT (s)-[:SUBMITTED]->(a)
RETURN a
ORDER BY a.dueDate
```

```plaintext
┌────────────────────────────────────────────────────┐
│                    USER                            │
│  "¿Qué assignments tengo sobre álgebra?"          │
└─────────────────┬──────────────────────────────────┘
                  │ Natural Language
                  ▼
┌────────────────────────────────────────────────────┐
│              RAG ORCHESTRATOR                      │
│  1. Embed query → [vector]                        │
│  2. Vector search → Find similar entities          │
│  3. Graph traversal → Get context                 │
│  4. LLM generation → Answer with context          │
└─────────────────┬──────────────────────────────────┘
                  │
      ┌───────────┼───────────┬───────────┐
      ▼           ▼           ▼           ▼
┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐
│ Vector  │ │ Graph   │ │ Meta    │ │ LLM     │
│ Search  │ │ Context │ │ Schema  │ │ Client  │
│ (Neo4j) │ │ (Cypher)│ │ Service │ │(OpenAI) │
└────┬────┘ └────┬────┘ └────┬────┘ └────┬────┘
     │           │           │           │
     └───────────┴───────────┴───────────┘
                  │
                  ▼
┌────────────────────────────────────────────────────┐
│        NEO4J GRAPH DATABASE + VECTORS              │
│                                                    │
│  (:Assignment {                                    │
│    title: "Linear Algebra Homework",              │
│    description: "Solve systems of equations...",  │
│    embedding: [0.023, -0.154, ...]  ← Vector!     │
│  })-[:BELONGS_TO]→(:Course {name: "Math 101"})   │
│                                                    │
│  ⭐ Datos + Embeddings + Relaciones               │
└────────────────────────────────────────────────────┘
```

```python
from openai import OpenAI
import json

class EmbeddingService:
    def __init__(self):
        self.client = OpenAI()
        self.model = "text-embedding-3-small"

    def generate_embedding(self, text: str) -> list[float]:
        """Genera embedding para un texto"""
        response = self.client.embeddings.create(
            model=self.model,
            input=text
        )
        return response.data[0].embedding

    def embed_entity(self, entity_data: dict, schema: dict) -> list[float]:
        """
        Genera embedding para una entidad según su schema.
        Combina campos relevantes (title, description, etc.)
        """
        # Extraer campos de texto según PropDef
        text_fields = []
        for prop in schema['properties']:
            if prop['type'] in ['string', 'text']:
                value = entity_data.get(prop['key'])
                if value:
                    text_fields.append(f"{prop['key']}: {value}")

        combined_text = " | ".join(text_fields)
        return self.generate_embedding(combined_text)
```

```python
class DynamicEntityService:
    def __init__(self):
        # ... existing code ...
        self.embedding_service = EmbeddingService()

    async def create(self, tenant_key, entity_key, data, user_context):
        # ... validaciones existentes ...

        # NUEVO: Generar embedding
        if self._should_embed(schema):
            embedding = self.embedding_service.embed_entity(data, schema)
            data['embedding'] = embedding

        # ... crear en Neo4j ...
```

```plaintext
// Crear índice de vectores para cada entidad
CREATE VECTOR INDEX assignment_embeddings
FOR (n:Assignment)
ON n.embedding
OPTIONS {
  indexConfig: {
    `vector.dimensions`: 1536,
    `vector.similarity_function`: 'cosine'
  }
};

CREATE VECTOR INDEX person_embeddings
FOR (n:Person)
ON n.embedding
OPTIONS {indexConfig: {`vector.dimensions`: 1536}};
```

```python
class SemanticSearchService:
    def __init__(self):
        self.embedding_service = EmbeddingService()
        self.db = get_driver()

    async def search(
        self,
        tenant_key: str,
        entity_key: str,
        query: str,
        limit: int = 5,
        filters: dict = None
    ) -> list[dict]:
        """
        Búsqueda semántica con filtros opcionales
        """
        # 1. Generar embedding de la query
        query_embedding = self.embedding_service.generate_embedding(query)

        # 2. Vector search en Neo4j
        schema = await self.meta_schema_service.get_entity_schema(
            tenant_key, entity_key
        )
        label = schema['entity']['label']

        cypher = f"""
        MATCH (n:{label} {{tenantKey: $tenant_key}})
        WHERE n.embedding IS NOT NULL
        """

        # Agregar filtros opcionales
        if filters:
            for key, value in filters.items():
                cypher += f" AND n.{key} = ${key}"

        cypher += """
        CALL db.index.vector.queryNodes($index_name, $limit, $query_embedding)
        YIELD node, score
        WHERE node = n
        RETURN node, score
        ORDER BY score DESC
        """

        with self.db.session() as session:
            result = session.run(
                cypher,
                tenant_key=tenant_key,
                index_name=f"{entity_key}_embeddings",
                limit=limit,
                query_embedding=query_embedding,
                **filters or {}
            )

            return [
                {
                    **dict(record['node']),
                    'similarity_score': record['score']
                }
                for record in result
            ]
```

```python
@router.post("/search/{tenant_key}/{entity_key}")
async def semantic_search(
    tenant_key: str,
    entity_key: str,
    query: str,
    limit: int = 5,
    filters: dict = None
):
    """
    Búsqueda semántica en entidades

    Example:
    POST /search/edu_demo/assignment
    {
      "query": "tareas sobre álgebra lineal",
      "limit": 5,
      "filters": {"status": "published"}
    }
    """
    search_service = get_semantic_search_service()

    results = await search_service.search(
        tenant_key, entity_key, query, limit, filters
    )

    return {"results": results, "query": query}
```

```python
class RAGService:
    async def query(
        self,
        tenant_key: str,
        user_key: str,
        question: str
    ) -> dict:
        """
        RAG completo: Vector search + Graph context + LLM
        """
        # 1. Vector search para encontrar entidades relevantes
        initial_results = await self.semantic_search.search(
            tenant_key=tenant_key,
            entity_key="assignment",  # o detectar automáticamente
            query=question,
            limit=3
        )

        # 2. Graph traversal para obtener contexto completo
        context_data = []
        for result in initial_results:
            # Obtener relaciones y entidades conectadas
            context = await self._get_graph_context(
                tenant_key, result['key']
            )
            context_data.append({
                'entity': result,
                'context': context
            })

        # 3. Construir prompt con contexto
        prompt = self._build_rag_prompt(question, context_data)

        # 4. LLM generation
        response = await self.llm_client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "Eres un asistente..."},
                {"role": "user", "content": prompt}
            ]
        )

        return {
            "question": question,
            "answer": response.choices[0].message.content,
            "sources": [r['key'] for r in initial_results],
            "context_used": len(context_data)
        }

    async def _get_graph_context(self, tenant_key, entity_key):
        """
        Obtener contexto del grafo para una entidad
        """
        cypher = """
        MATCH (e:Assignment {tenantKey: $tenant_key, key: $entity_key})
        OPTIONAL MATCH (e)-[:BELONGS_TO]->(c:Course)
        OPTIONAL MATCH (e)<-[:CREATED_BY]-(t:Teacher)
        OPTIONAL MATCH (e)<-[s:SUBMITTED]-(student:Student)
        RETURN e, c, t, collect(student) as students, count(s) as submissions
        """

        # Ejecutar y estructurar contexto
        # ...
```

```python
User: "¿Qué assignments tengo sobre álgebra lineal?"

RAG System:
1. Embedding query → [0.123, -0.456, ...]
2. Vector search → Find assignments con "linear algebra"
3. Graph context → Get course, teacher, due date
4. LLM answer → "Tienes 2 assignments:
   - 'Linear Systems' de Prof. Smith, due Oct 15
   - 'Matrix Operations' de Prof. Jones, due Oct 20"
```

```python
User: "Recomiéndame materiales para estudiar ecuaciones"

RAG System:
1. Vector search → Documents similares a "ecuaciones"
2. Graph traverse → Related assignments, courses, resources
3. Ranking → Por relevancia + contexto del usuario
4. LLM → "Basado en tu curso actual (Math 101),
          te recomiendo: [lista personalizada]"
```

```python
Teacher: "¿Cómo están los estudiantes con las tareas de álgebra?"

RAG System:
1. Vector search → Assignments sobre álgebra
2. Graph analysis → Student submissions, scores
3. Statistical context → Completion rate, average score
4. LLM → "El 75% de estudiantes completó las tareas.
          Promedio: 82/100. Área difícil: sistemas lineales."
```

```plaintext
Vector DB tradicional:
- Búsqueda por similitud ✅
- Sin contexto relacional ❌

Latzu Platform:
- Búsqueda por similitud ✅
- Relaciones semánticas ✅
- Meta-modelo para estructura ✅
- Multi-tenant isolation ✅
- Permisos integrados ✅
```

```python
# Query: "tareas pendientes"
# El sistema sabe:
- Assignment tiene PropDef(status)
- Status puede ser "published", "draft", "closed"
- Hay relación SUBMITTED entre Student y Assignment

# Genera Cypher inteligente automáticamente
```

```python
# Mismo código sirve para:
tenant_edu: RAG sobre assignments, courses
tenant_sales: RAG sobre leads, deals
tenant_hr: RAG sobre employees, reviews
```

```python
# Usuario hace pregunta
question = "¿Qué tareas tengo sobre matrices esta semana?"

# RAG System
rag = RAGService()
response = await rag.query(
    tenant_key="edu_demo",
    user_key="alice",
    question=question
)

# Response:
{
  "question": "¿Qué tareas tengo sobre matrices esta semana?",
  "answer": """
    Tienes 2 tareas sobre matrices esta semana:

    1. **Matrix Operations** (Due: Oct 15, 23:59)
       - Curso: Linear Algebra (Prof. Smith)
       - Status: No entregada
       - Puntos: 100

    2. **Determinants and Inverses** (Due: Oct 18, 23:59)
       - Curso: Linear Algebra (Prof. Smith)
       - Status: En progreso (50% completado)
       - Puntos: 80

    Te recomiendo priorizar la primera porque vence antes.
  """,
  "sources": ["hw_123", "hw_145"],
  "context_used": 2
}
```

---

**User**

y por ejemplo para crear en vez de solo rag

---

**Cursor**

¡**EXCELENTE pregunta!** 🎯 El sistema puede hacer **MUCHO MÁS que solo RAG**. Puede ser un **AI AGENT COMPLETO** que no solo lee, sino que **CREA, MODIFICA y EJECUTA** acciones.

## 🤖 De RAG a AGENTIC AI

### Diferencias Clave

```
┌─────────────────────────────────────────────────────┐
│              RAG (Solo Lectura)                     │
│  User: "¿Qué tareas tengo?"                        │
│  AI: [Busca] → [Lee] → [Responde]                 │
│  ❌ No modifica nada                                │
└─────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────┐
│           AGENTIC AI (Lectura + Escritura)          │
│  User: "Crea una tarea para mañana"                │
│  AI: [Entiende] → [Valida] → [CREA] → [Confirma]  │
│  ✅ Modifica la base de datos                       │
└─────────────────────────────────────────────────────┘
```

---

## 🌟 AGENTIC AI: Arquitectura Completa

```
┌──────────────────────────────────────────────────────────┐
│                    USER INTERFACE                        │
│  - Chat (WhatsApp, Telegram, Web)                       │
│  - Voice (Siri, Alexa-like)                             │
│  - Slack, Discord, etc.                                  │
└────────────────────┬─────────────────────────────────────┘
                     │ Natural Language
                     ▼
┌──────────────────────────────────────────────────────────┐
│                AI ORCHESTRATOR                           │
│  ┌────────────────────────────────────────────────────┐ │
│  │ 1. INTENT DETECTION                                │ │
│  │    "Crea una tarea" → CREATE_ENTITY                │ │
│  │    "¿Qué tareas tengo?" → QUERY_ENTITIES           │ │
│  │    "Elimina la tarea X" → DELETE_ENTITY            │ │
│  │    "Necesito un modelo de Exam" → CREATE_SCHEMA    │ │
│  └────────────────────────────────────────────────────┘ │
│                                                          │
│  ┌────────────────────────────────────────────────────┐ │
│  │ 2. PARAMETER EXTRACTION                            │ │
│  │    Extrae: entity_type, data, actions, etc.       │ │
│  └────────────────────────────────────────────────────┘ │
│                                                          │
│  ┌────────────────────────────────────────────────────┐ │
│  │ 3. PERMISSION CHECK                                │ │
│  │    Verifica que el usuario puede ejecutar         │ │
│  └────────────────────────────────────────────────────┘ │
│                                                          │
│  ┌────────────────────────────────────────────────────┐ │
│  │ 4. TOOL SELECTION & EXECUTION                      │ │
│  │    Selecciona tool → Ejecuta → Valida resultado   │ │
│  └────────────────────────────────────────────────────┘ │
│                                                          │
│  ┌────────────────────────────────────────────────────┐ │
│  │ 5. RESPONSE GENERATION                             │ │
│  │    Genera respuesta natural con contexto          │ │
│  └────────────────────────────────────────────────────┘ │
└────────────────────┬─────────────────────────────────────┘
                     │
        ┌────────────┼────────────┬────────────┬─────────┐
        ▼            ▼            ▼            ▼         ▼
   ┌────────┐  ┌─────────┐  ┌─────────┐  ┌──────┐  ┌──────┐
   │ CREATE │  │ READ    │  │ UPDATE  │  │DELETE│  │SCHEMA│
   │ Tool   │  │ Tool    │  │ Tool    │  │Tool  │  │Tool  │
   └───┬────┘  └────┬────┘  └────┬────┘  └──┬───┘  └──┬───┘
       │            │            │          │         │
       └────────────┴────────────┴──────────┴─────────┘
                          │
                          ▼
┌──────────────────────────────────────────────────────────┐
│           LATZU PLATFORM (EXISTING)                      │
│  • DynamicEntityService (CRUD)                           │
│  • MetaSchemaService (Schema management)                 │
│  • PolicyEngine (Permissions)                            │
└────────────────────┬─────────────────────────────────────┘
                     ▼
┌──────────────────────────────────────────────────────────┐
│                  NEO4J DATABASE                          │
└──────────────────────────────────────────────────────────┘
```

---

## 🛠️ Tools para el AI Agent

### Tool 1: CREATE Entity

```python
# packages/ai/tools/entity_create.py

class CreateEntityTool:
    """
    Tool para que el AI cree entidades
    """

    name = "create_entity"
    description = """
    Crea una nueva instancia de una entidad.
    Usa esto cuando el usuario pida crear algo.

    Examples:
    - "Crea una tarea sobre álgebra para mañana"
    - "Agrega un estudiante llamado Juan"
    - "Necesito un nuevo curso de Python"
    """

    async def execute(
        self,
        tenant_key: str,
        entity_key: str,
        data: dict,
        user_context: dict
    ) -> dict:
        """
        Ejecuta la creación
        """
        service = get_dynamic_entity_service()

        try:
            result = await service.create(
                tenant_key=tenant_key,
                entity_key=entity_key,
                data=data,
                user_context=user_context
            )

            return {
                "success": True,
                "entity": result,
                "message": f"✅ {entity_key.title()} creado exitosamente"
            }

        except ValidationError as e:
            return {
                "success": False,
                "error": str(e),
                "suggestion": "Por favor proporciona los campos requeridos"
            }
        except PermissionDeniedError as e:
            return {
                "success": False,
                "error": str(e),
                "suggestion": "No tienes permisos para esta acción"
            }
```

### Tool 2: UPDATE Entity

```python
class UpdateEntityTool:
    """
    Tool para modificar entidades existentes
    """

    name = "update_entity"
    description = """
    Actualiza una entidad existente.

    Examples:
    - "Cambia la fecha de la tarea X a viernes"
    - "Marca el assignment como completado"
    - "Actualiza el email de Juan"
    """

    async def execute(
        self,
        tenant_key: str,
        entity_key: str,
        key: str,
        updates: dict,
        user_context: dict
    ) -> dict:
        service = get_dynamic_entity_service()

        result = await service.update(
            tenant_key=tenant_key,
            entity_key=entity_key,
            key=key,
            updates=updates,
            user_context=user_context
        )

        return {
            "success": True,
            "entity": result,
            "message": f"✅ {entity_key.title()} actualizado"
        }
```

### Tool 3: DELETE Entity

```python
class DeleteEntityTool:
    """
    Tool para eliminar entidades
    """

    name = "delete_entity"
    description = """
    Elimina una entidad.
    ⚠️ Acción irreversible. Pedir confirmación.

    Examples:
    - "Elimina la tarea X"
    - "Borra el draft del assignment"
    """

    async def execute(
        self,
        tenant_key: str,
        entity_key: str,
        key: str,
        user_context: dict
    ) -> dict:
        service = get_dynamic_entity_service()

        await service.delete(
            tenant_key=tenant_key,
            entity_key=entity_key,
            key=key,
            user_context=user_context
        )

        return {
            "success": True,
            "message": f"✅ {entity_key.title()} eliminado"
        }
```

### Tool 4: CREATE Schema (¡El más poderoso!)

```python
class CreateSchemaT:
    """
    Tool para que el AI cree NUEVOS TIPOS de entidades
    """

    name = "create_schema"
    description = """
    Crea un nuevo tipo de entidad en el meta-modelo.
    Usa esto cuando el usuario necesite algo que no existe.

    Examples:
    - "Necesito gestionar exámenes"
    - "Crea un modelo para proyectos finales"
    - "Quiero trackear asistencias"
    """

    async def execute(
        self,
        tenant_key: str,
        entity_key: str,
        label: str,
        properties: list[dict],
        permissions: dict = None,
        icon: str = "📦"
    ) -> dict:
        """
        Crea EntityDef + PropDef en Neo4j
        """
        meta_service = get_meta_schema_service()

        # 1. Crear EntityDef
        entity_def = await meta_service.create_entity_definition(
            tenant_key=tenant_key,
            entity_key=entity_key,
            label=label,
            icon=icon,
            permissions=permissions or {
                "create": ["admin", "teacher"],
                "read": ["*"],
                "update": ["admin", "teacher"],
                "delete": ["admin"]
            }
        )

        # 2. Crear PropDef para cada propiedad
        for prop in properties:
            await meta_service.create_property_definition(
                tenant_key=tenant_key,
                entity_key=entity_key,
                **prop
            )

        return {
            "success": True,
            "entity_def": entity_def,
            "message": f"✅ Nuevo tipo '{label}' creado! Ya puedes usarlo.",
            "api_endpoint": f"/api/{tenant_key}/{entity_key}",
            "schema_endpoint": f"/api/schema/{tenant_key}/{entity_key}"
        }
```

### Tool 5: SEARCH (RAG)

```python
class SearchTool:
    """
    Tool para búsquedas semánticas
    """

    name = "search"
    description = """
    Busca entidades por similitud semántica.

    Examples:
    - "¿Qué tareas tengo sobre álgebra?"
    - "Busca estudiantes con promedio > 90"
    """

    async def execute(
        self,
        tenant_key: str,
        entity_key: str,
        query: str,
        filters: dict = None,
        limit: int = 5
    ) -> dict:
        search_service = get_semantic_search_service()

        results = await search_service.search(
            tenant_key=tenant_key,
            entity_key=entity_key,
            query=query,
            filters=filters,
            limit=limit
        )

        return {
            "success": True,
            "results": results,
            "count": len(results)
        }
```

---

## 🎯 Ejemplos de Conversaciones

### Ejemplo 1: Crear Entidad

```
User: "Crea una tarea de álgebra para el viernes"

AI Agent:
1. Intent: CREATE_ENTITY
2. Extract params:
   - entity_type: "assignment"
   - data: {
       "title": "Tarea de Álgebra",
       "dueDate": "2025-10-10T23:59:59Z"
     }
3. Call CreateEntityTool
4. Validar (el sistema verifica automáticamente)
5. Crear en Neo4j

Response: "✅ He creado la tarea 'Tarea de Álgebra' con
           fecha límite el viernes 10 de octubre.
           Key: hw_456"
```

### Ejemplo 2: Crear Nuevo Tipo de Entidad

```
User: "Necesito gestionar exámenes con preguntas y respuestas"

AI Agent:
1. Intent: CREATE_SCHEMA
2. Analiza requerimientos:
   - Entity: "exam"
   - Properties:
     * title (string, required)
     * questions (json, required)
     * answers (json, optional)
     * maxScore (integer)
     * examDate (datetime)
3. Call CreateSchemaTool
4. Crea en Neo4j:
   - EntityDef(exam)
   - PropDef(title)
   - PropDef(questions)
   - etc.

Response: "✅ He creado el tipo 'Exam' con las propiedades
           que necesitas. Ya puedes crear exámenes usando:
           'Crea un examen de matemáticas...'"

User: "Perfecto! Crea un examen de matemáticas para mañana"

AI Agent:
1. Intent: CREATE_ENTITY
2. Entity: "exam" (ahora existe!)
3. Call CreateEntityTool
4. Crea instancia

Response: "✅ Examen de matemáticas creado para mañana"
```

### Ejemplo 3: Workflow Complejo

```
User: "Crea un curso de Python con 3 assignments semanales"

AI Agent:
1. Intent: MULTI_STEP_WORKFLOW
2. Plan:
   Step 1: Create course
   Step 2: Create 3 assignments
   Step 3: Link assignments to course

3. Execute:
   a) CreateEntityTool(entity="course", data={
        "name": "Python Programming",
        "code": "PY101"
      })
      → course_key = "py101"

   b) For i in range(3):
        CreateEntityTool(entity="assignment", data={
          "title": f"Week {i+1} Assignment",
          "dueDate": calculate_date(weeks=i+1)
        })
        → assignment_keys = [hw_1, hw_2, hw_3]

   c) For assignment_key in assignment_keys:
        CreateRelationshipTool(
          from_entity="assignment",
          from_key=assignment_key,
          to_entity="course",
          to_key=course_key,
          rel_type="BELONGS_TO"
        )

Response: """
✅ He creado tu curso de Python con 3 assignments:

📚 Curso: Python Programming (PY101)

📝 Assignments:
1. Week 1 Assignment - Due: Oct 10
2. Week 2 Assignment - Due: Oct 17
3. Week 3 Assignment - Due: Oct 24

Todos están vinculados al curso.
"""
```

### Ejemplo 4: Consulta + Acción

```
User: "¿Qué tareas tengo pendientes? Marca las de esta semana como prioritarias"

AI Agent:
1. Intent: QUERY_AND_UPDATE
2. Plan:
   Step 1: Search pending assignments
   Step 2: Filter by due_date (this week)
   Step 3: Update with priority flag

3. Execute:
   a) SearchTool(query="pending assignments", filters={
        "status": "published",
        "dueDate": {"$lte": "2025-10-10"}
      })
      → results = [hw_1, hw_3, hw_5]

   b) For each in results:
        UpdateEntityTool(
          entity="assignment",
          key=each.key,
          updates={"priority": "high"}
        )

Response: """
Tienes 3 tareas pendientes esta semana:

📝 Tareas (ahora marcadas como prioritarias):
1. ⭐ Linear Algebra - Due: Oct 8
2. ⭐ Physics Lab Report - Due: Oct 9
3. ⭐ History Essay - Due: Oct 10

Todas marcadas como alta prioridad.
"""
```

---

## 🏗️ Implementación Completa

### packages/ai/agent.py

```python
from langchain.agents import AgentExecutor, create_openai_functions_agent
from langchain.chat_models import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from .tools import (
    CreateEntityTool,
    UpdateEntityTool,
    DeleteEntityTool,
    SearchTool,
    CreateSchemaTool
)

class LatzuAIAgent:
    """
    AI Agent completo para Latzu Platform
    """

    def __init__(self, tenant_key: str, user_context: dict):
        self.tenant_key = tenant_key
        self.user_context = user_context

        # LLM
        self.llm = ChatOpenAI(model="gpt-4", temperature=0)

        # Tools
        self.tools = [
            CreateEntityTool(),
            UpdateEntityTool(),
            DeleteEntityTool(),
            SearchTool(),
            CreateSchemaTool()
        ]

        # Prompt
        self.prompt = self._build_prompt()

        # Agent
        self.agent = create_openai_functions_agent(
            llm=self.llm,
            tools=self.tools,
            prompt=self.prompt
        )

        self.executor = AgentExecutor(
            agent=self.agent,
            tools=self.tools,
            verbose=True,
            return_intermediate_steps=True
        )

    def _build_prompt(self):
        return ChatPromptTemplate.from_messages([
            ("system", """
            Eres un asistente inteligente para Latzu Platform.

            Puedes ayudar al usuario a:
            1. Crear, actualizar, eliminar entidades
            2. Buscar información
            3. Crear nuevos tipos de entidades si no existen
            4. Ejecutar workflows complejos

            Contexto actual:
            - Tenant: {tenant_key}
            - Usuario: {user_name} (Role: {user_role})

            IMPORTANTE:
            - Siempre verifica permisos antes de ejecutar acciones
            - Pide confirmación para acciones destructivas
            - Si una entidad no existe, ofrece crearla en el meta-modelo
            - Sé conversacional y útil
            """),
            ("user", "{input}"),
            ("assistant", "{agent_scratchpad}")
        ])

    async def chat(self, message: str) -> dict:
        """
        Procesa un mensaje del usuario
        """
        result = await self.executor.ainvoke({
            "input": message,
            "tenant_key": self.tenant_key,
            "user_name": self.user_context.get("name"),
            "user_role": self.user_context.get("role")
        })

        return {
            "message": result["output"],
            "steps": result.get("intermediate_steps", []),
            "success": True
        }
```

### API Endpoint

```python
# apps/api/routers/ai.py

@router.post("/chat")
async def chat_with_ai(
    message: str,
    tenant_key: str,
    user_context: dict = Depends(get_current_user)
):
    """
    Chat con AI Agent

    Example:
    POST /api/ai/chat
    {
      "message": "Crea una tarea sobre álgebra para mañana",
      "tenant_key": "edu_demo"
    }
    """
    agent = LatzuAIAgent(tenant_key, user_context)

    response = await agent.chat(message)

    return response
```

---

## 🎨 Frontend Chat Interface

```tsx
// components/AIChat.tsx

export function AIChat({ tenantKey, user }) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');

  const sendMessage = async () => {
    // Agregar mensaje del usuario
    setMessages(prev => [...prev, {
      role: 'user',
      content: input
    }]);

    // Llamar al AI
    const response = await fetch('/api/ai/chat', {
      method: 'POST',
      body: JSON.stringify({
        message: input,
        tenant_key: tenantKey
      })
    });

    const data = await response.json();

    // Agregar respuesta del AI
    setMessages(prev => [...prev, {
      role: 'assistant',
      content: data.message,
      steps: data.steps  // Para debugging
    }]);

    setInput('');
  };

  return (
    <div className="chat-container">
      <div className="messages">
        {messages.map((msg, i) => (
          <div key={i} className={`message ${msg.role}`}>
            {msg.role === 'assistant' && '🤖 '}
            {msg.role === 'user' && '👤 '}
            {msg.content}
          </div>
        ))}
      </div>

      <div className="input-area">
        <input
          value={input}
          onChange={e => setInput(e.target.value)}
          placeholder="Pregúntame algo o pídeme crear algo..."
          onKeyPress={e => e.key === 'Enter' && sendMessage()}
        />
        <button onClick={sendMessage}>Send</button>
      </div>
    </div>
  );
}
```

---

## 🚀 Casos de Uso Avanzados

### 1. Auto-Discovery de Schema

```
User: "Muéstrame los exámenes de esta semana"
AI: "No encuentro el tipo 'exam' en el sistema.
     ¿Quieres que lo cree?"
User: "Sí"
AI: [Crea EntityDef(exam) con propiedades típicas]
    "✅ Tipo 'Exam' creado. ¿Quieres crear un examen ahora?"
```

### 2. Batch Operations

```
User: "Marca todas las tareas de octubre como archivadas"
AI: [Busca assignments con dueDate < Nov 1]
    [Updates cada uno con status='archived']
    "✅ 15 tareas archivadas"
```

### 3. Intelligent Suggestions

```
User: "Crea una tarea"
AI: "Claro! Necesito algunos detalles:
     - ¿Título?
     - ¿Para qué curso?
     - ¿Fecha límite?
     - ¿Puntaje máximo?"
User: "Título: Algebra homework, curso: Math 101, para viernes, 100 puntos"
AI: [Crea con todos los detalles]
```

---

## 🎯 Ventajas vs Sistemas Tradicionales

| Feature | Sistema Tradicional | Latzu AI Agent |
|---------|---------------------|----------------|
| **Crear entidad** | Frontend form | Natural language |
| **Nuevo tipo** | Código + Deploy | "Necesito X" → Creado |
| **Batch ops** | Script manual | "Marca todas..." |
| **Permisos** | Hardcoded | Automático (Policy engine) |
| **Validaciones** | Por cada form | Automático (PropDef) |
| **Multi-tenant** | Múltiples deploys | Un agent, N tenants |
| **Learning curve** | Alto | Natural language |

---

## 📊 Roadmap: RAG + Agentic AI

### Fase 1: RAG (2 semanas)
- Vector embeddings
- Semantic search
- Graph context

### Fase 2: Basic Agent (2 semanas)
- CREATE tool
- UPDATE tool
- DELETE tool
- SEARCH tool

### Fase 3: Schema Agent (1 semana)
- CREATE_SCHEMA tool
- Auto-discovery
- Schema suggestions

### Fase 4: Advanced Agent (2 semanas)
- Multi-step workflows
- Confirmations
- Undo/rollback
- Suggestions

### Fase 5: Production (1 semana)
- WhatsApp integration
- Telegram bot
- Voice interface
- Rate limiting

---

## 🎉 Conclusión

**Este sistema puede ser MUCHO MÁS que RAG**:

✅ **RAG** - Buscar y responder preguntas
✅ **Create** - Crear entidades nuevas
✅ **Update** - Modificar datos existentes
✅ **Delete** - Eliminar entidades
✅ **Schema Creation** - Crear nuevos tipos de entidades
✅ **Workflows** - Ejecutar operaciones complejas
✅ **Multi-step** - Planear y ejecutar secuencias
✅ **Permission-aware** - Respeta permisos automáticamente

**Es un AI AGENT COMPLETO que puede gestionar TODO el sistema** 🚀

¿Quieres que implemente el AI Agent completo? Puedo empezar con:
1. Los tools básicos (CREATE, UPDATE, DELETE, SEARCH)
2. El orchestrator con LangChain
3. La integración con el sistema existente

¿Por dónde empezamos? 🤖

```plaintext
┌─────────────────────────────────────────────────────┐
│              RAG (Solo Lectura)                     │
│  User: "¿Qué tareas tengo?"                        │
│  AI: [Busca] → [Lee] → [Responde]                 │
│  ❌ No modifica nada                                │
└─────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────┐
│           AGENTIC AI (Lectura + Escritura)          │
│  User: "Crea una tarea para mañana"                │
│  AI: [Entiende] → [Valida] → [CREA] → [Confirma]  │
│  ✅ Modifica la base de datos                       │
└─────────────────────────────────────────────────────┘
```

```plaintext
┌──────────────────────────────────────────────────────────┐
│                    USER INTERFACE                        │
│  - Chat (WhatsApp, Telegram, Web)                       │
│  - Voice (Siri, Alexa-like)                             │
│  - Slack, Discord, etc.                                  │
└────────────────────┬─────────────────────────────────────┘
                     │ Natural Language
                     ▼
┌──────────────────────────────────────────────────────────┐
│                AI ORCHESTRATOR                           │
│  ┌────────────────────────────────────────────────────┐ │
│  │ 1. INTENT DETECTION                                │ │
│  │    "Crea una tarea" → CREATE_ENTITY                │ │
│  │    "¿Qué tareas tengo?" → QUERY_ENTITIES           │ │
│  │    "Elimina la tarea X" → DELETE_ENTITY            │ │
│  │    "Necesito un modelo de Exam" → CREATE_SCHEMA    │ │
│  └────────────────────────────────────────────────────┘ │
│                                                          │
│  ┌────────────────────────────────────────────────────┐ │
│  │ 2. PARAMETER EXTRACTION                            │ │
│  │    Extrae: entity_type, data, actions, etc.       │ │
│  └────────────────────────────────────────────────────┘ │
│                                                          │
│  ┌────────────────────────────────────────────────────┐ │
│  │ 3. PERMISSION CHECK                                │ │
│  │    Verifica que el usuario puede ejecutar         │ │
│  └────────────────────────────────────────────────────┘ │
│                                                          │
│  ┌────────────────────────────────────────────────────┐ │
│  │ 4. TOOL SELECTION & EXECUTION                      │ │
│  │    Selecciona tool → Ejecuta → Valida resultado   │ │
│  └────────────────────────────────────────────────────┘ │
│                                                          │
│  ┌────────────────────────────────────────────────────┐ │
│  │ 5. RESPONSE GENERATION                             │ │
│  │    Genera respuesta natural con contexto          │ │
│  └────────────────────────────────────────────────────┘ │
└────────────────────┬─────────────────────────────────────┘
                     │
        ┌────────────┼────────────┬────────────┬─────────┐
        ▼            ▼            ▼            ▼         ▼
   ┌────────┐  ┌─────────┐  ┌─────────┐  ┌──────┐  ┌──────┐
   │ CREATE │  │ READ    │  │ UPDATE  │  │DELETE│  │SCHEMA│
   │ Tool   │  │ Tool    │  │ Tool    │  │Tool  │  │Tool  │
   └───┬────┘  └────┬────┘  └────┬────┘  └──┬───┘  └──┬───┘
       │            │            │          │         │
       └────────────┴────────────┴──────────┴─────────┘
                          │
                          ▼
┌──────────────────────────────────────────────────────────┐
│           LATZU PLATFORM (EXISTING)                      │
│  • DynamicEntityService (CRUD)                           │
│  • MetaSchemaService (Schema management)                 │
│  • PolicyEngine (Permissions)                            │
└────────────────────┬─────────────────────────────────────┘
                     ▼
┌──────────────────────────────────────────────────────────┐
│                  NEO4J DATABASE                          │
└──────────────────────────────────────────────────────────┘
```

```python
# packages/ai/tools/entity_create.py

class CreateEntityTool:
    """
    Tool para que el AI cree entidades
    """

    name = "create_entity"
    description = """
    Crea una nueva instancia de una entidad.
    Usa esto cuando el usuario pida crear algo.

    Examples:
    - "Crea una tarea sobre álgebra para mañana"
    - "Agrega un estudiante llamado Juan"
    - "Necesito un nuevo curso de Python"
    """

    async def execute(
        self,
        tenant_key: str,
        entity_key: str,
        data: dict,
        user_context: dict
    ) -> dict:
        """
        Ejecuta la creación
        """
        service = get_dynamic_entity_service()

        try:
            result = await service.create(
                tenant_key=tenant_key,
                entity_key=entity_key,
                data=data,
                user_context=user_context
            )

            return {
                "success": True,
                "entity": result,
                "message": f"✅ {entity_key.title()} creado exitosamente"
            }

        except ValidationError as e:
            return {
                "success": False,
                "error": str(e),
                "suggestion": "Por favor proporciona los campos requeridos"
            }
        except PermissionDeniedError as e:
            return {
                "success": False,
                "error": str(e),
                "suggestion": "No tienes permisos para esta acción"
            }
```

```python
class UpdateEntityTool:
    """
    Tool para modificar entidades existentes
    """

    name = "update_entity"
    description = """
    Actualiza una entidad existente.

    Examples:
    - "Cambia la fecha de la tarea X a viernes"
    - "Marca el assignment como completado"
    - "Actualiza el email de Juan"
    """

    async def execute(
        self,
        tenant_key: str,
        entity_key: str,
        key: str,
        updates: dict,
        user_context: dict
    ) -> dict:
        service = get_dynamic_entity_service()

        result = await service.update(
            tenant_key=tenant_key,
            entity_key=entity_key,
            key=key,
            updates=updates,
            user_context=user_context
        )

        return {
            "success": True,
            "entity": result,
            "message": f"✅ {entity_key.title()} actualizado"
        }
```

```python
class DeleteEntityTool:
    """
    Tool para eliminar entidades
    """

    name = "delete_entity"
    description = """
    Elimina una entidad.
    ⚠️ Acción irreversible. Pedir confirmación.

    Examples:
    - "Elimina la tarea X"
    - "Borra el draft del assignment"
    """

    async def execute(
        self,
        tenant_key: str,
        entity_key: str,
        key: str,
        user_context: dict
    ) -> dict:
        service = get_dynamic_entity_service()

        await service.delete(
            tenant_key=tenant_key,
            entity_key=entity_key,
            key=key,
            user_context=user_context
        )

        return {
            "success": True,
            "message": f"✅ {entity_key.title()} eliminado"
        }
```

```python
class CreateSchemaT:
    """
    Tool para que el AI cree NUEVOS TIPOS de entidades
    """

    name = "create_schema"
    description = """
    Crea un nuevo tipo de entidad en el meta-modelo.
    Usa esto cuando el usuario necesite algo que no existe.

    Examples:
    - "Necesito gestionar exámenes"
    - "Crea un modelo para proyectos finales"
    - "Quiero trackear asistencias"
    """

    async def execute(
        self,
        tenant_key: str,
        entity_key: str,
        label: str,
        properties: list[dict],
        permissions: dict = None,
        icon: str = "📦"
    ) -> dict:
        """
        Crea EntityDef + PropDef en Neo4j
        """
        meta_service = get_meta_schema_service()

        # 1. Crear EntityDef
        entity_def = await meta_service.create_entity_definition(
            tenant_key=tenant_key,
            entity_key=entity_key,
            label=label,
            icon=icon,
            permissions=permissions or {
                "create": ["admin", "teacher"],
                "read": ["*"],
                "update": ["admin", "teacher"],
                "delete": ["admin"]
            }
        )

        # 2. Crear PropDef para cada propiedad
        for prop in properties:
            await meta_service.create_property_definition(
                tenant_key=tenant_key,
                entity_key=entity_key,
                **prop
            )

        return {
            "success": True,
            "entity_def": entity_def,
            "message": f"✅ Nuevo tipo '{label}' creado! Ya puedes usarlo.",
            "api_endpoint": f"/api/{tenant_key}/{entity_key}",
            "schema_endpoint": f"/api/schema/{tenant_key}/{entity_key}"
        }
```

```python
class SearchTool:
    """
    Tool para búsquedas semánticas
    """

    name = "search"
    description = """
    Busca entidades por similitud semántica.

    Examples:
    - "¿Qué tareas tengo sobre álgebra?"
    - "Busca estudiantes con promedio > 90"
    """

    async def execute(
        self,
        tenant_key: str,
        entity_key: str,
        query: str,
        filters: dict = None,
        limit: int = 5
    ) -> dict:
        search_service = get_semantic_search_service()

        results = await search_service.search(
            tenant_key=tenant_key,
            entity_key=entity_key,
            query=query,
            filters=filters,
            limit=limit
        )

        return {
            "success": True,
            "results": results,
            "count": len(results)
        }
```

```plaintext
User: "Crea una tarea de álgebra para el viernes"

AI Agent:
1. Intent: CREATE_ENTITY
2. Extract params:
   - entity_type: "assignment"
   - data: {
       "title": "Tarea de Álgebra",
       "dueDate": "2025-10-10T23:59:59Z"
     }
3. Call CreateEntityTool
4. Validar (el sistema verifica automáticamente)
5. Crear en Neo4j

Response: "✅ He creado la tarea 'Tarea de Álgebra' con
           fecha límite el viernes 10 de octubre.
           Key: hw_456"
```

```plaintext
User: "Necesito gestionar exámenes con preguntas y respuestas"

AI Agent:
1. Intent: CREATE_SCHEMA
2. Analiza requerimientos:
   - Entity: "exam"
   - Properties:
     * title (string, required)
     * questions (json, required)
     * answers (json, optional)
     * maxScore (integer)
     * examDate (datetime)
3. Call CreateSchemaTool
4. Crea en Neo4j:
   - EntityDef(exam)
   - PropDef(title)
   - PropDef(questions)
   - etc.

Response: "✅ He creado el tipo 'Exam' con las propiedades
           que necesitas. Ya puedes crear exámenes usando:
           'Crea un examen de matemáticas...'"

User: "Perfecto! Crea un examen de matemáticas para mañana"

AI Agent:
1. Intent: CREATE_ENTITY
2. Entity: "exam" (ahora existe!)
3. Call CreateEntityTool
4. Crea instancia

Response: "✅ Examen de matemáticas creado para mañana"
```

```plaintext
User: "Crea un curso de Python con 3 assignments semanales"

AI Agent:
1. Intent: MULTI_STEP_WORKFLOW
2. Plan:
   Step 1: Create course
   Step 2: Create 3 assignments
   Step 3: Link assignments to course

3. Execute:
   a) CreateEntityTool(entity="course", data={
        "name": "Python Programming",
        "code": "PY101"
      })
      → course_key = "py101"

   b) For i in range(3):
        CreateEntityTool(entity="assignment", data={
          "title": f"Week {i+1} Assignment",
          "dueDate": calculate_date(weeks=i+1)
        })
        → assignment_keys = [hw_1, hw_2, hw_3]

   c) For assignment_key in assignment_keys:
        CreateRelationshipTool(
          from_entity="assignment",
          from_key=assignment_key,
          to_entity="course",
          to_key=course_key,
          rel_type="BELONGS_TO"
        )

Response: """
✅ He creado tu curso de Python con 3 assignments:

📚 Curso: Python Programming (PY101)

📝 Assignments:
1. Week 1 Assignment - Due: Oct 10
2. Week 2 Assignment - Due: Oct 17
3. Week 3 Assignment - Due: Oct 24

Todos están vinculados al curso.
"""
```

```plaintext
User: "¿Qué tareas tengo pendientes? Marca las de esta semana como prioritarias"

AI Agent:
1. Intent: QUERY_AND_UPDATE
2. Plan:
   Step 1: Search pending assignments
   Step 2: Filter by due_date (this week)
   Step 3: Update with priority flag

3. Execute:
   a) SearchTool(query="pending assignments", filters={
        "status": "published",
        "dueDate": {"$lte": "2025-10-10"}
      })
      → results = [hw_1, hw_3, hw_5]

   b) For each in results:
        UpdateEntityTool(
          entity="assignment",
          key=each.key,
          updates={"priority": "high"}
        )

Response: """
Tienes 3 tareas pendientes esta semana:

📝 Tareas (ahora marcadas como prioritarias):
1. ⭐ Linear Algebra - Due: Oct 8
2. ⭐ Physics Lab Report - Due: Oct 9
3. ⭐ History Essay - Due: Oct 10

Todas marcadas como alta prioridad.
"""
```

```python
from langchain.agents import AgentExecutor, create_openai_functions_agent
from langchain.chat_models import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from .tools import (
    CreateEntityTool,
    UpdateEntityTool,
    DeleteEntityTool,
    SearchTool,
    CreateSchemaTool
)

class LatzuAIAgent:
    """
    AI Agent completo para Latzu Platform
    """

    def __init__(self, tenant_key: str, user_context: dict):
        self.tenant_key = tenant_key
        self.user_context = user_context

        # LLM
        self.llm = ChatOpenAI(model="gpt-4", temperature=0)

        # Tools
        self.tools = [
            CreateEntityTool(),
            UpdateEntityTool(),
            DeleteEntityTool(),
            SearchTool(),
            CreateSchemaTool()
        ]

        # Prompt
        self.prompt = self._build_prompt()

        # Agent
        self.agent = create_openai_functions_agent(
            llm=self.llm,
            tools=self.tools,
            prompt=self.prompt
        )

        self.executor = AgentExecutor(
            agent=self.agent,
            tools=self.tools,
            verbose=True,
            return_intermediate_steps=True
        )

    def _build_prompt(self):
        return ChatPromptTemplate.from_messages([
            ("system", """
            Eres un asistente inteligente para Latzu Platform.

            Puedes ayudar al usuario a:
            1. Crear, actualizar, eliminar entidades
            2. Buscar información
            3. Crear nuevos tipos de entidades si no existen
            4. Ejecutar workflows complejos

            Contexto actual:
            - Tenant: {tenant_key}
            - Usuario: {user_name} (Role: {user_role})

            IMPORTANTE:
            - Siempre verifica permisos antes de ejecutar acciones
            - Pide confirmación para acciones destructivas
            - Si una entidad no existe, ofrece crearla en el meta-modelo
            - Sé conversacional y útil
            """),
            ("user", "{input}"),
            ("assistant", "{agent_scratchpad}")
        ])

    async def chat(self, message: str) -> dict:
        """
        Procesa un mensaje del usuario
        """
        result = await self.executor.ainvoke({
            "input": message,
            "tenant_key": self.tenant_key,
            "user_name": self.user_context.get("name"),
            "user_role": self.user_context.get("role")
        })

        return {
            "message": result["output"],
            "steps": result.get("intermediate_steps", []),
            "success": True
        }
```

```python
# apps/api/routers/ai.py

@router.post("/chat")
async def chat_with_ai(
    message: str,
    tenant_key: str,
    user_context: dict = Depends(get_current_user)
):
    """
    Chat con AI Agent

    Example:
    POST /api/ai/chat
    {
      "message": "Crea una tarea sobre álgebra para mañana",
      "tenant_key": "edu_demo"
    }
    """
    agent = LatzuAIAgent(tenant_key, user_context)

    response = await agent.chat(message)

    return response
```

```typescriptreact
// components/AIChat.tsx

export function AIChat({ tenantKey, user }) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');

  const sendMessage = async () => {
    // Agregar mensaje del usuario
    setMessages(prev => [...prev, {
      role: 'user',
      content: input
    }]);

    // Llamar al AI
    const response = await fetch('/api/ai/chat', {
      method: 'POST',
      body: JSON.stringify({
        message: input,
        tenant_key: tenantKey
      })
    });

    const data = await response.json();

    // Agregar respuesta del AI
    setMessages(prev => [...prev, {
      role: 'assistant',
      content: data.message,
      steps: data.steps  // Para debugging
    }]);

    setInput('');
  };

  return (
    <div className="chat-container">
      <div className="messages">
        {messages.map((msg, i) => (
          <div key={i} className={`message ${msg.role}`}>
            {msg.role === 'assistant' && '🤖 '}
            {msg.role === 'user' && '👤 '}
            {msg.content}
          </div>
        ))}
      </div>

      <div className="input-area">
        <input
          value={input}
          onChange={e => setInput(e.target.value)}
          placeholder="Pregúntame algo o pídeme crear algo..."
          onKeyPress={e => e.key === 'Enter' && sendMessage()}
        />
        <button onClick={sendMessage}>Send</button>
      </div>
    </div>
  );
}
```

```plaintext
User: "Muéstrame los exámenes de esta semana"
AI: "No encuentro el tipo 'exam' en el sistema.
     ¿Quieres que lo cree?"
User: "Sí"
AI: [Crea EntityDef(exam) con propiedades típicas]
    "✅ Tipo 'Exam' creado. ¿Quieres crear un examen ahora?"
```

```plaintext
User: "Marca todas las tareas de octubre como archivadas"
AI: [Busca assignments con dueDate < Nov 1]
    [Updates cada uno con status='archived']
    "✅ 15 tareas archivadas"
```

```plaintext
User: "Crea una tarea"
AI: "Claro! Necesito algunos detalles:
     - ¿Título?
     - ¿Para qué curso?
     - ¿Fecha límite?
     - ¿Puntaje máximo?"
User: "Título: Algebra homework, curso: Math 101, para viernes, 100 puntos"
AI: [Crea con todos los detalles]
```

---

**User**

crea por ejemplo una lista de todas las posibles cosas que podria hacer con eso, por ejemplo crear cualquier tipo de entidad, craer contenido interactivo, crear flashcards interactivas resumenes quices de todo agendar sesiones entender profundamente al usuario recolectar feedback de interacciones para crear un mapa mental de el sobre el entendimiento y demas y todo lo posible que se pueda hacer para que sea extremadamente creativo y sea una compa;ia de un billon de dolares

---

**Cursor**

# 🚀 LATZU PLATFORM - Visión de Mil Millones de Dólares

## El Potencial COMPLETO del Sistema

Tienes razón - este sistema puede ser **MUCHO MÁS** que una simple plataforma. Es una **INFRAESTRUCTURA UNIVERSAL** para crear experiencias inteligentes. Aquí está TODO lo que puede hacer:

---

## 📚 1. EDUCACIÓN ADAPTATIVA PERSONALIZADA

### A. Contenido Dinámico Generado por AI

```
🎯 FLASHCARDS INTELIGENTES
- AI crea flashcards del contenido que estudias
- Espaciado repetitivo adaptativo (Anki-like)
- Detecta conceptos que no entiendes → Genera más tarjetas
- Multi-modal: texto, imágenes, audio, video

User: "Estudié ecuaciones diferenciales"
AI: [Crea 20 flashcards]
    [Rastrea respuestas]
    [Ajusta dificultad]
    [Identifica gaps de conocimiento]

💡 "No entendiste transformadas de Laplace"
    → Genera 10 flashcards más específicas
    → Sugiere videos explicativos
    → Programa sesión de práctica
```

### B. Quizzes Adaptativos

```
🎮 QUIZ GENERATOR
- Genera quizzes de cualquier tema automáticamente
- Dificultad adaptativa (IRT - Item Response Theory)
- Multi-formato: opción múltiple, desarrollo, casos prácticos
- Feedback inmediato con explicaciones

Flujo:
1. User: "Quiz sobre fotosíntesis"
2. AI: [Genera 10 preguntas de diferentes niveles]
3. User responde
4. AI analiza:
   - ✅ Conceptos dominados
   - ⚠️ Áreas débiles
   - 🎯 Próximos temas a cubrir
5. AI genera siguiente quiz personalizado
```

### C. Resúmenes Inteligentes

```
📄 SMART SUMMARIES
- Resume cualquier contenido (PDF, video, clase)
- Múltiples niveles: TL;DR, Detallado, Técnico
- Extrae conceptos clave
- Genera mapa mental automático
- Detecta pre-requisitos

User sube: "Advanced_Calculus.pdf"
AI genera:
- Resumen ejecutivo (1 página)
- Resumen detallado (5 páginas)
- Lista de conceptos clave
- Mapa conceptual
- Pre-requisitos faltantes
- Exercises relacionados
- Flashcards automáticas
```

### D. Tutor Personal AI

```
👨‍🏫 PERSONAL AI TUTOR
- Disponible 24/7
- Adapta estilo de enseñanza a cada estudiante
- Detecta learning style (visual, auditivo, kinestésico)
- Paciencia infinita
- Multi-idioma

Conversación:
User: "No entiendo integración por partes"
AI: "Entiendo. ¿Has trabajado con derivadas?"
    "Déjame explicártelo con una analogía..."
    [Genera ejemplos personalizados]
    [Ofrece práctica guiada]
    "¿Quieres que te explique de otra forma?"
```

### E. Learning Paths Personalizados

```
🗺️ PERSONALIZED LEARNING PATHS
- AI analiza conocimiento actual
- Detecta gaps
- Crea roadmap personalizado
- Ajusta según progreso

User: "Quiero aprender Machine Learning"
AI analiza perfil:
- Nivel actual: Python intermedio, Stats básicas
- Gap detectado: Álgebra lineal, Calculus
- Path generado:

  📍 EMPEZAR AQUÍ
  ├─ 1. Linear Algebra Fundamentals (2 weeks)
  │   ├─ Vectors & Matrices
  │   ├─ Eigenvalues
  │   └─ Quiz checkpoint
  ├─ 2. Calculus Review (1 week)
  ├─ 3. Probability & Statistics (2 weeks)
  ├─ 4. ML Fundamentals (3 weeks)
  │   ├─ Supervised Learning
  │   ├─ Unsupervised Learning
  │   └─ Project: Build classifier
  └─ 5. Deep Learning (4 weeks)

  🎯 Estimated completion: 12 weeks
  ⚡ Fast track available: 8 weeks
```

---

## 🧠 2. MAPA MENTAL DEL USUARIO (KNOWLEDGE GRAPH)

### A. Perfil de Conocimiento Completo

```
🗺️ USER KNOWLEDGE GRAPH
- Rastrea TODO lo que el usuario sabe
- Relaciones entre conceptos
- Niveles de dominio
- Evolución temporal

Estructura en Neo4j:
(:User {key: "alice"})
  -[:KNOWS {level: 0.95, last_reviewed: "2025-10-02"}]→
    (:Concept {name: "Derivatives"})
  -[:KNOWS {level: 0.45, struggling: true}]→
    (:Concept {name: "Integration"})
  -[:KNOWS {level: 0.85}]→
    (:Concept {name: "Linear Algebra"})

(:Concept {name: "Integration"})
  -[:REQUIRES]→ (:Concept {name: "Derivatives"})
  -[:PART_OF]→ (:Topic {name: "Calculus"})
  -[:RELATED_TO]→ (:Concept {name: "Area Under Curve"})

AI puede:
- Ver qué conceptos dominas
- Detectar prerequisites faltantes
- Predecir qué aprenderás fácilmente
- Sugerir próximo concepto óptimo
```

### B. Learning Analytics Avanzado

```
📊 DEEP LEARNING ANALYTICS
- Velocidad de aprendizaje
- Curva de retención
- Patrones de olvido
- Horas óptimas de estudio
- Tipos de contenido que prefiere
- Efectividad de diferentes métodos

Dashboard:
┌─────────────────────────────────────┐
│ Alice's Learning Profile            │
├─────────────────────────────────────┤
│ Learning Speed: 🚀 Fast (top 15%)  │
│ Retention Rate: 85% (30 days)      │
│ Best Study Time: 8-10am            │
│ Preferred Format: Video + Practice │
│ Weak Areas: Abstract concepts      │
│ Strength: Visual/spatial thinking  │
│                                     │
│ 🎯 Recommendations:                │
│ - More visual diagrams             │
│ - Shorter study sessions (Pomodoro)│
│ - Practice problems after theory   │
└─────────────────────────────────────┘
```

### C. Feedback Loop Continuo

```
🔄 CONTINUOUS FEEDBACK COLLECTION
- Micro-feedback después de cada interacción
- "¿Entendiste?" → Ajusta explicación
- "¿Fue útil?" → Mejora recomendaciones
- Sentiment analysis en conversaciones
- Automatic A/B testing de métodos

Cada interacción registra:
(:Interaction {
  timestamp: datetime(),
  type: "explanation",
  topic: "derivatives",
  user_rating: 4,
  understanding_level: 0.7,
  time_spent: 300,
  follow_up_questions: 2,
  success: true
})

AI aprende:
- Este usuario necesita más ejemplos
- Prefiere explicaciones cortas
- Entiende mejor con diagramas
- Se frustra con problemas muy difíciles
```

---

## 🎯 3. GAMIFICACIÓN INTELIGENTE

### A. Sistema de Logros Dinámico

```
🏆 DYNAMIC ACHIEVEMENT SYSTEM
- Logros generados automáticamente
- Challenges personalizados
- Leaderboards contextuales
- Rewards significativos

Ejemplos:
🥇 "Master of Derivatives"
   → Completa 100 problemas con >90% accuracy

🎯 "Speed Learner"
   → Completa módulo en tiempo récord

🔥 "7-Day Streak"
   → Estudia 7 días consecutivos

🌟 "Concept Connector"
   → Descubre 5 relaciones entre conceptos

⚡ "Night Owl Scholar"
   → Estudia efectivamente después de 10pm

🎓 "Teaching Assistant"
   → Ayuda a 10 compañeros (peer learning)
```

### B. Competencias Colaborativas

```
🎮 COLLABORATIVE COMPETITIONS
- Torneos de quizzes
- Team challenges
- Peer-to-peer teaching
- Global leaderboards

Modos:
1. Solo Mode: Compites contra tu mejor score
2. Battle Mode: 1v1 en tiempo real
3. Team Quest: Equipos resuelven desafíos
4. Global Challenge: Comunidad vs problema
5. Time Trial: Velocidad + precisión

Rewards:
- XP points
- Unlockable content
- Profile badges
- Teacher recognition
- Real prizes (scholarships, courses, etc.)
```

---

## 📅 4. GESTIÓN INTELIGENTE DEL TIEMPO

### A. Smart Scheduling

```
🗓️ AI-POWERED CALENDAR
- Detecta patrones de productividad
- Sugiere horarios óptimos de estudio
- Integra deadlines automáticamente
- Previene burnout
- Adaptive reminders

AI analiza:
- Tus patrones de energía
- Deadlines importantes
- Dificultad estimada de tareas
- Tiempo disponible

Genera:
📅 Weekly Schedule Optimizado:

Monday:
  8:00-9:30am: 🧠 Math (peak focus time)
  10:00-11:00am: 📖 Reading (medium focus)
  2:00-3:00pm: 🎨 Creative project (post-lunch dip)
  7:00-8:00pm: 📝 Review flashcards (light task)

Incluye:
- ☕ Breaks estratégicos
- 🏃 Ejercicio recomendado
- 🛌 Sleep reminders
- 🎯 Focus time protegido
```

### B. Session Planning

```
🎯 SMART SESSION PLANNER
- Planea sesiones de estudio optimizadas
- Balanceo automático de temas
- Warm-up y cool-down
- Spaced repetition integrado

User: "Tengo 2 horas libre"
AI genera:

📚 2-Hour Study Session:
├─ 0:00-0:10 🔥 Warm-up
│   └─ Review yesterday's concepts (flashcards)
├─ 0:10-0:50 💪 Main Topic: Integration
│   ├─ Watch video (15 min)
│   ├─ Read notes (10 min)
│   └─ Practice problems (15 min)
├─ 0:50-1:00 ☕ Break
├─ 1:00-1:40 💪 Second Topic: Linear Algebra
│   ├─ New concepts (20 min)
│   └─ Exercises (20 min)
├─ 1:40-1:50 🔄 Spaced Repetition
│   └─ Review concepts from last week
└─ 1:50-2:00 📝 Reflection
    └─ What did you learn? Rate difficulty

🎯 Goal: Master 2 concepts
⚡ Estimated retention: 85%
```

---

## 🤝 5. COLABORACIÓN Y COMUNIDAD

### A. Peer Learning Network

```
👥 INTELLIGENT PEER MATCHING
- Match con estudiantes similares
- Study groups automáticos
- Peer tutoring marketplace
- Collaborative problem solving

AI matching:
Alice + Bob = Perfect match because:
- Similar learning goals (ML)
- Complementary strengths (Alice: Math, Bob: Programming)
- Compatible study times
- Both prefer collaborative learning
- Similar pace

Features:
- Video study sessions
- Shared whiteboards
- Co-editing notes
- Challenge each other
- Track group progress
```

### B. Expert Network

```
👨‍🏫 EXPERT MARKETPLACE
- Connect with teachers/tutors
- On-demand help (Uber for tutoring)
- Scheduled deep-dives
- Specialization matching

User: "Stuck on quantum mechanics problem"
AI:
1. Tries to help
2. If insufficient: "Would you like expert help?"
3. Matches with Dr. Johnson (Quantum Physics PhD)
4. Books 30-min session
5. Records key learnings
6. Adds to knowledge graph
```

---

## 🎨 6. CONTENIDO INTERACTIVO GENERADO

### A. Interactive Simulations

```
🔬 AI-GENERATED SIMULATIONS
- Physics simulations
- Chemistry reactions
- Math visualizations
- Biology processes
- Economics models

User: "No entiendo cómo funciona un péndulo"
AI genera:
- Interactive pendulum simulation
- Sliders para cambiar: masa, longitud, ángulo, gravedad
- Gráficas en tiempo real: posición, velocidad, energía
- Ecuaciones mostradas dinámicamente
- "What if?" scenarios
- Guías paso a paso
```

### B. Multimedia Learning Experiences

```
🎬 MULTI-MODAL CONTENT
- Videos generados por AI
- Podcasts educativos
- Interactive comics
- VR/AR experiences (futuro)
- 3D models interactivos

Para cada concepto:
📹 Video: Explicación visual (5 min)
🎧 Audio: Resumen en podcast (3 min)
📱 Interactive: Ejercicios prácticos
📊 Visual: Infografías animadas
📖 Text: Guía detallada
🎮 Game: Mini-juego educativo
```

---

## 🏢 7. USO CORPORATIVO Y PROFESIONAL

### A. Corporate Training

```
🏢 ENTERPRISE LEARNING
- Onboarding automático personalizado
- Skill gap analysis
- Training paths por rol
- Certification tracking
- ROI measurement

Company compra platform:
- 500 employees
- AI analiza roles y skills
- Genera training personalizado para cada uno
- Tracks progress
- Certifica competencias
- Reporta a HR

Value:
- Reduce onboarding time 60%
- Increase retention 40%
- Track compliance automatically
- Measure learning ROI
```

### B. Professional Development

```
📈 CAREER ADVANCEMENT
- Industry skills tracking
- Certification roadmaps
- Job market alignment
- Resume optimization
- Interview preparation

User: "Quiero ser Data Scientist"
AI:
1. Analiza perfil actual
2. Compara con 10,000 Data Scientists
3. Identifica gaps
4. Genera roadmap
5. Conecta con oportunidades
6. Prepara para entrevistas
7. Negotiation coaching
```

---

## 🧪 8. RESEARCH & ACADEMIA

### A. Research Assistant

```
🔬 AI RESEARCH ASSISTANT
- Literature review automático
- Paper summarization
- Hypothesis generation
- Data analysis suggestions
- Citation management
- Collaboration tools

Researcher: "Estudio cancer therapeutics"
AI:
- Monitorea nuevos papers (arXiv, PubMed)
- Resume papers relevantes daily
- Identifica gaps en literatura
- Sugiere experimentos
- Conecta con colaboradores
- Genera visualizaciones
```

### B. Academic Collaboration

```
🤝 ACADEMIC NETWORK
- Find collaborators por expertise
- Lab notebook digital
- Dataset sharing
- Reproducible research
- Grant writing assistance

Platform features:
- Knowledge graph de research
- Automated citation networks
- Collaboration matching
- Funding opportunity alerts
- Conference recommendations
```

---

## 💰 9. MONETIZACIÓN Y BUSINESS MODEL

### A. Múltiples Revenue Streams

```
💵 REVENUE STREAMS

1. FREEMIUM MODEL
   Free: Basic features
   Pro ($9.99/mo): Advanced AI, unlimited content
   Teams ($49/mo): Collaboration tools
   Enterprise (Custom): Full platform

2. MARKETPLACE
   - User-generated content (70/30 split)
   - Expert tutoring (platform takes 20%)
   - Course sales
   - Certification programs

3. B2B/B2G
   - Schools: $5 per student/year
   - Universities: $50k-500k/year
   - Corporations: $100k-1M/year
   - Governments: Multi-million contracts

4. DATA INSIGHTS
   - Anonymous learning analytics
   - Skills trend reports
   - Education research data
   - Corporate training insights

5. CERTIFICATIONS
   - Industry-recognized certificates
   - Partnership with universities
   - Professional credentials
   - Employer validation

6. ADVERTISING (Ethical)
   - Relevant educational content
   - Scholarship opportunities
   - Course recommendations
   - Tool suggestions
```

### B. Growth Strategy

```
📈 PATH TO $1 BILLION

YEAR 1: 🌱 Launch & Validation
- 10K users (students)
- Focus: Product-market fit
- Revenue: ~$50K (freemium)
- Funding: Seed round $2M

YEAR 2: 🚀 Growth
- 500K users
- Expand to 10 countries
- B2B pilot with 50 schools
- Revenue: ~$5M
- Funding: Series A $15M

YEAR 3: 🏢 Enterprise
- 5M users
- 1000 schools
- 50 corporations
- Revenue: ~$50M
- Funding: Series B $50M

YEAR 4: 🌍 Global Scale
- 20M users
- International expansion
- University partnerships
- Revenue: ~$200M
- Profitable

YEAR 5: 🦄 Unicorn
- 50M+ users
- Dominant in education tech
- Multiple verticals (corporate, academic, K-12)
- Revenue: ~$500M
- Valuation: $1B+

EXIT STRATEGY:
- IPO: $3-5B valuation
- Acquisition: Google/Microsoft/Coursera
- Stay independent: Build to $10B+
```

---

## 🌟 10. CARACTERÍSTICAS ÚNICAS Y DIFERENCIADORAS

### A. Hybrid Human-AI Teaching

```
🤖👨‍🏫 BEST OF BOTH WORLDS
- AI para personalización y escala
- Humans para empatía y motivación
- Seamless handoff entre AI y teacher
- AI augments teachers, not replaces

Teacher's Dashboard:
- Ve progreso de 30 estudiantes en real-time
- AI identifica quién necesita ayuda
- Teacher interviene solo cuando necesario
- AI prepara contexto para teacher
- Teacher feedback mejora AI
```

### B. Ethical AI

```
✅ RESPONSIBLE AI
- Transparencia total en algoritmos
- No manipulation o dark patterns
- Privacy-first (GDPR compliant)
- No vendor lock-in (export data)
- Open standards
- Explainable decisions

User siempre puede:
- Ver por qué AI sugirió algo
- Desactivar features
- Exportar todos sus datos
- Opt-out de analytics
- Control total de privacidad
```

### C. Accessibility

```
♿ UNIVERSAL ACCESS
- Multiple languages (100+)
- Screen reader compatible
- Dyslexia-friendly fonts
- Audio descriptions
- Sign language videos
- Low-bandwidth mode
- Offline functionality
- Free tier robusto

Mission: Education para TODOS
```

---

## 🎯 11. FEATURES ESPECÍFICOS POR VERTICAL

### A. K-12 Education

```
🎒 K-12 FEATURES
- Parent dashboard
- Teacher collaboration tools
- Safe, moderated environment
- Age-appropriate content
- Homework help
- Progress reports
- Behavioral analytics (with consent)
- Anti-cheating measures

Parent App:
"Tu hijo estudió 45 min hoy"
"Fortaleza: Matemáticas"
"Área a reforzar: Comprensión lectora"
"Próximo examen: Viernes (Ciencias)"
```

### B. Higher Education

```
🎓 UNIVERSITY FEATURES
- LMS integration (Canvas, Blackboard)
- Research tools
- Thesis writing assistant
- Group projects
- Plagiarism detection
- Citation management
- Grade prediction
- Career services integration

Student Dashboard:
- All courses in one place
- Unified calendar
- Cross-course connections
- Study group finder
- Office hours scheduler
```

### C. Professional/Corporate

```
💼 CORPORATE FEATURES
- Skills inventory
- Compliance training
- Role-based learning
- Performance integration
- Leadership development
- Soft skills assessment
- Team building
- Succession planning

Manager Dashboard:
- Team skill matrix
- Training ROI
- Promotion readiness
- Skill gap analysis
- Budget optimization
```

---

## 🚀 12. FEATURES FUTURISTAS

### A. VR/AR Integration

```
🥽 IMMERSIVE LEARNING
- Virtual labs
- Historical recreations
- 3D anatomy exploration
- Virtual field trips
- Spatial learning
- Collaborative VR classrooms

Example:
History class: "Visit" Ancient Rome in VR
Chemistry: Manipulate molecules in 3D
Astronomy: Explore solar system at scale
Medicine: Practice surgery in VR
```

### B. Brain-Computer Interface (Futuro)

```
🧠 BCI INTEGRATION
- Measure attention real-time
- Detect confusion
- Optimize content timing
- Adaptive difficulty
- Biometric feedback

Wearable detects:
- Focus level
- Cognitive load
- Stress/anxiety
- Optimal learning state
- Sleep quality

AI adjusts:
- Pace of content
- Difficulty
- Break timing
- Content format
```

### C. Holographic Teachers

```
👻 HOLOGRAPHIC AI TEACHERS
- Life-size hologram teacher
- Natural interaction
- Body language
- Presence feeling
- Group instruction

Classroom:
30 students
1 holographic AI teacher
Personalizes for each student
Scales infinitely
Never tired
```

---

## 💎 13. CARACTERÍSTICAS PREMIUM EXCLUSIVAS

### A. AI Personal Coach

```
🏃 PERSONAL SUCCESS COACH
Premium feature: $29/mo

- Daily check-ins
- Goal setting & tracking
- Accountability
- Motivation
- Habit formation
- Wellness integration
- Life coaching

Morning message:
"Good morning Alice!
Today's goals:
✅ Complete Calculus quiz (30 min)
✅ Review Linear Algebra (15 min)
✅ Exercise (recommended 20 min)

You're on a 5-day streak! Keep it up! 💪

Your energy is best 8-10am.
Block that time for Math.

Remember your goal:
Master Machine Learning by December 🎯"
```

### B. Dream Team Access

```
👥 DREAM TEAM SUBSCRIPTION
Premium: $99/mo

Access to:
- Nobel laureates (recorded sessions)
- Industry leaders
- Best professors globally
- Exclusive masterclasses
- Early access to content
- Priority support
- Private community

Monthly masterclass:
"This month: Andrew Ng talks about
Future of AI and Learning"
```

---

## 🌈 14. CASOS DE USO CREATIVOS

### A. Language Learning Revolucionario

```
🌍 AI LANGUAGE TUTOR
- Native-like conversation practice
- Cultural context
- Real-world scenarios
- Pronunciation feedback
- Writing correction
- Immersive experiences

Practice Spanish:
AI genera escenarios:
- Ordering at restaurant
- Job interview
- Making friends
- Emergency situations
- Business meeting

Real-time feedback:
✅ Pronunciation: 95%
⚠️ Grammar: "ser vs estar"
💡 Tip: "Los españoles usan..."
```

### B. Music & Arts

```
🎵 CREATIVE LEARNING
- Music theory tutor
- Composition feedback
- Art technique analysis
- Performance coaching
- Creative challenges

Upload piano practice:
AI analyzes:
- Timing accuracy
- Dynamics
- Technique
- Expression
- Improvement areas

Generates practice plan:
"Focus on measures 12-16"
"Practice left hand separately"
"Slow tempo by 20%"
```

### C. Life Skills

```
🏠 PRACTICAL SKILLS
- Cooking lessons
- Financial literacy
- Home repair
- Parenting tips
- Relationship advice
- Mental health
- Fitness coaching

"How do I budget?"
AI genera:
- Personal finance course
- Budget template
- Expense tracker
- Savings goals
- Investment basics
- Tracks your progress
```

---

## 🎯 15. MÉTRICAS DE ÉXITO E IMPACTO

### A. Impact Metrics

```
📊 MEASURING SUCCESS

User Level:
- Learning velocity (concepts/week)
- Retention rate (30/90 days)
- Skill acquisition
- Goal achievement
- Satisfaction (NPS)

Platform Level:
- 50M+ active users
- 1B+ learning interactions/month
- 95% satisfaction rate
- 85% retention (monthly)
- 100+ countries

Social Impact:
- Democratized education
- Reduced education gap
- Increased accessibility
- Millions of lives impacted
- Measurable skill improvement
```

### B. Success Stories

```
📖 REAL IMPACT

Story 1: Rural Student → MIT
"María from rural Mexico used Latzu
to prepare for university.
She's now at MIT studying CS.
Full scholarship."

Story 2: Career Pivot
"John, 45, coal miner.
Used Latzu to learn data science.
Now works at Google.
Salary tripled."

Story 3: Lifelong Learning
"Margaret, 70, always wanted to
understand quantum physics.
Latzu made it accessible.
Now she audits university courses."

Impact: Changed millions of lives
```

---

## 🎆 RESUMEN: LA VISIÓN COMPLETA

### Este Sistema Puede Ser:

✅ **Netflix de Educación** - Contenido infinito, personalizado, adictivo (positivamente)
✅ **Duolingo Extremo** - Para CUALQUIER habilidad, no solo lenguajes
✅ **ChatGPT para Aprender** - Conversacional, inteligente, útil
✅ **Spotify Discover** - Descubre nuevo conocimiento que te encantará
✅ **LinkedIn Learning++** - Pero 100x mejor, con AI, gamificación, comunidad
✅ **Khan Academy x1000** - Todos los temas, adaptativo, interactivo
✅ **GitHub para Conocimiento** - Version control para tu aprendizaje
✅ **Strava para el Cerebro** - Track, compete, improve
✅ **Uber de Tutoring** - Expertos on-demand
✅ **Instagram de Ideas** - Feed infinito de micro-learnings

---

## 🚀 PLAN DE ACCIÓN INMEDIATO

### Semana 1-2: MVP Features
1. ✅ Fix bugs pendientes (2 tests)
2. ✅ Vector embeddings básico
3. ✅ Semantic search
4. ✅ AI chat básico

### Semana 3-4: Core Features
5. Flashcard generator
6. Quiz generator
7. Summary generator
8. Knowledge graph tracking

### Mes 2: Gamification
9. Achievement system
10. Leaderboards
11. Progress tracking
12. Social features

### Mes 3: Monetization
13. Payment integration
14. Subscription tiers
15. Marketplace
16. B2B sales materials

### Mes 4-6: Scale
17. Mobile apps
18. Performance optimization
19. International expansion
20. Partnerships

---

## 💰 EL PITCH DE MIL MILLONES

```
🦄 LATZU PLATFORM

Problem:
- Education is broken
- One-size-fits-all
- Expensive
- Inaccessible
- Boring

Solution:
AI-powered adaptive learning platform that:
- Personalizes for EACH student
- Makes learning addictive (good way)
- 10x cheaper than traditional
- Accessible to everyone
- Actually works

Market:
- Global education: $7 TRILLION
- EdTech: $340 BILLION (growing 16%/year)
- Corporate training: $370 BILLION
- TAM: $1 TRILLION+

Traction:
- Year 1: 50K users, $100K revenue
- Year 2: 5M users, $50M revenue
- Year 3: 50M users, $500M revenue
- Year 5: 200M users, $2B revenue

Moat:
- Network effects (más users = mejor AI)
- Data moat (learning patterns)
- Tech moat (meta-modelo único)
- Brand moat (trust in education)

Why Now:
- GPT-4 made it possible
- Remote learning normalized
- Graph DBs matured
- Education crisis urgent

Team:
- You: Vision + Tech
- Need: Education expert
- Need: Growth hacker
- Need: Fundraising expert

Ask:
- $5M Seed
- 18 months runway
- Hire 20 people
- Reach 1M users

Exit:
- IPO in 5 years: $5B valuation
- or Acquisition: Google/Microsoft

This is the future of education.
Let's build it. 🚀
```

---

## 🎯 ¿Qué Construimos PRIMERO?

Yo empezaría con el **CORE LOOP MÁS ADICTIVO**:

1. **User sube contenido** (PDF, notes, video)
2. **AI genera flashcards automáticamente**
3. **Spaced repetition adaptativo**
4. **Gamification** (streaks, points, levels)
5. **Social** (comparte, compite)

Este loop solo ya vale **$100M+** (Anki hace $20M/año y es básico)

¿Empezamos a construir el **Flashcard Generator con AI**? 🚀

```plaintext
🎯 FLASHCARDS INTELIGENTES
- AI crea flashcards del contenido que estudias
- Espaciado repetitivo adaptativo (Anki-like)
- Detecta conceptos que no entiendes → Genera más tarjetas
- Multi-modal: texto, imágenes, audio, video

User: "Estudié ecuaciones diferenciales"
AI: [Crea 20 flashcards]
    [Rastrea respuestas]
    [Ajusta dificultad]
    [Identifica gaps de conocimiento]

💡 "No entendiste transformadas de Laplace"
    → Genera 10 flashcards más específicas
    → Sugiere videos explicativos
    → Programa sesión de práctica
```

```plaintext
🎮 QUIZ GENERATOR
- Genera quizzes de cualquier tema automáticamente
- Dificultad adaptativa (IRT - Item Response Theory)
- Multi-formato: opción múltiple, desarrollo, casos prácticos
- Feedback inmediato con explicaciones

Flujo:
1. User: "Quiz sobre fotosíntesis"
2. AI: [Genera 10 preguntas de diferentes niveles]
3. User responde
4. AI analiza:
   - ✅ Conceptos dominados
   - ⚠️ Áreas débiles
   - 🎯 Próximos temas a cubrir
5. AI genera siguiente quiz personalizado
```

```plaintext
📄 SMART SUMMARIES
- Resume cualquier contenido (PDF, video, clase)
- Múltiples niveles: TL;DR, Detallado, Técnico
- Extrae conceptos clave
- Genera mapa mental automático
- Detecta pre-requisitos

User sube: "Advanced_Calculus.pdf"
AI genera:
- Resumen ejecutivo (1 página)
- Resumen detallado (5 páginas)
- Lista de conceptos clave
- Mapa conceptual
- Pre-requisitos faltantes
- Exercises relacionados
- Flashcards automáticas
```

```plaintext
👨‍🏫 PERSONAL AI TUTOR
- Disponible 24/7
- Adapta estilo de enseñanza a cada estudiante
- Detecta learning style (visual, auditivo, kinestésico)
- Paciencia infinita
- Multi-idioma

Conversación:
User: "No entiendo integración por partes"
AI: "Entiendo. ¿Has trabajado con derivadas?"
    "Déjame explicártelo con una analogía..."
    [Genera ejemplos personalizados]
    [Ofrece práctica guiada]
    "¿Quieres que te explique de otra forma?"
```

```plaintext
🗺️ PERSONALIZED LEARNING PATHS
- AI analiza conocimiento actual
- Detecta gaps
- Crea roadmap personalizado
- Ajusta según progreso

User: "Quiero aprender Machine Learning"
AI analiza perfil:
- Nivel actual: Python intermedio, Stats básicas
- Gap detectado: Álgebra lineal, Calculus
- Path generado:

  📍 EMPEZAR AQUÍ
  ├─ 1. Linear Algebra Fundamentals (2 weeks)
  │   ├─ Vectors & Matrices
  │   ├─ Eigenvalues
  │   └─ Quiz checkpoint
  ├─ 2. Calculus Review (1 week)
  ├─ 3. Probability & Statistics (2 weeks)
  ├─ 4. ML Fundamentals (3 weeks)
  │   ├─ Supervised Learning
  │   ├─ Unsupervised Learning
  │   └─ Project: Build classifier
  └─ 5. Deep Learning (4 weeks)

  🎯 Estimated completion: 12 weeks
  ⚡ Fast track available: 8 weeks
```

```plaintext
🗺️ USER KNOWLEDGE GRAPH
- Rastrea TODO lo que el usuario sabe
- Relaciones entre conceptos
- Niveles de dominio
- Evolución temporal

Estructura en Neo4j:
(:User {key: "alice"})
  -[:KNOWS {level: 0.95, last_reviewed: "2025-10-02"}]→
    (:Concept {name: "Derivatives"})
  -[:KNOWS {level: 0.45, struggling: true}]→
    (:Concept {name: "Integration"})
  -[:KNOWS {level: 0.85}]→
    (:Concept {name: "Linear Algebra"})

(:Concept {name: "Integration"})
  -[:REQUIRES]→ (:Concept {name: "Derivatives"})
  -[:PART_OF]→ (:Topic {name: "Calculus"})
  -[:RELATED_TO]→ (:Concept {name: "Area Under Curve"})

AI puede:
- Ver qué conceptos dominas
- Detectar prerequisites faltantes
- Predecir qué aprenderás fácilmente
- Sugerir próximo concepto óptimo
```

```plaintext
📊 DEEP LEARNING ANALYTICS
- Velocidad de aprendizaje
- Curva de retención
- Patrones de olvido
- Horas óptimas de estudio
- Tipos de contenido que prefiere
- Efectividad de diferentes métodos

Dashboard:
┌─────────────────────────────────────┐
│ Alice's Learning Profile            │
├─────────────────────────────────────┤
│ Learning Speed: 🚀 Fast (top 15%)  │
│ Retention Rate: 85% (30 days)      │
│ Best Study Time: 8-10am            │
│ Preferred Format: Video + Practice │
│ Weak Areas: Abstract concepts      │
│ Strength: Visual/spatial thinking  │
│                                     │
│ 🎯 Recommendations:                │
│ - More visual diagrams             │
│ - Shorter study sessions (Pomodoro)│
│ - Practice problems after theory   │
└─────────────────────────────────────┘
```

```plaintext
🔄 CONTINUOUS FEEDBACK COLLECTION
- Micro-feedback después de cada interacción
- "¿Entendiste?" → Ajusta explicación
- "¿Fue útil?" → Mejora recomendaciones
- Sentiment analysis en conversaciones
- Automatic A/B testing de métodos

Cada interacción registra:
(:Interaction {
  timestamp: datetime(),
  type: "explanation",
  topic: "derivatives",
  user_rating: 4,
  understanding_level: 0.7,
  time_spent: 300,
  follow_up_questions: 2,
  success: true
})

AI aprende:
- Este usuario necesita más ejemplos
- Prefiere explicaciones cortas
- Entiende mejor con diagramas
- Se frustra con problemas muy difíciles
```

```plaintext
🏆 DYNAMIC ACHIEVEMENT SYSTEM
- Logros generados automáticamente
- Challenges personalizados
- Leaderboards contextuales
- Rewards significativos

Ejemplos:
🥇 "Master of Derivatives"
   → Completa 100 problemas con >90% accuracy

🎯 "Speed Learner"
   → Completa módulo en tiempo récord

🔥 "7-Day Streak"
   → Estudia 7 días consecutivos

🌟 "Concept Connector"
   → Descubre 5 relaciones entre conceptos

⚡ "Night Owl Scholar"
   → Estudia efectivamente después de 10pm

🎓 "Teaching Assistant"
   → Ayuda a 10 compañeros (peer learning)
```

```plaintext
🎮 COLLABORATIVE COMPETITIONS
- Torneos de quizzes
- Team challenges
- Peer-to-peer teaching
- Global leaderboards

Modos:
1. Solo Mode: Compites contra tu mejor score
2. Battle Mode: 1v1 en tiempo real
3. Team Quest: Equipos resuelven desafíos
4. Global Challenge: Comunidad vs problema
5. Time Trial: Velocidad + precisión

Rewards:
- XP points
- Unlockable content
- Profile badges
- Teacher recognition
- Real prizes (scholarships, courses, etc.)
```

```plaintext
🗓️ AI-POWERED CALENDAR
- Detecta patrones de productividad
- Sugiere horarios óptimos de estudio
- Integra deadlines automáticamente
- Previene burnout
- Adaptive reminders

AI analiza:
- Tus patrones de energía
- Deadlines importantes
- Dificultad estimada de tareas
- Tiempo disponible

Genera:
📅 Weekly Schedule Optimizado:

Monday:
  8:00-9:30am: 🧠 Math (peak focus time)
  10:00-11:00am: 📖 Reading (medium focus)
  2:00-3:00pm: 🎨 Creative project (post-lunch dip)
  7:00-8:00pm: 📝 Review flashcards (light task)

Incluye:
- ☕ Breaks estratégicos
- 🏃 Ejercicio recomendado
- 🛌 Sleep reminders
- 🎯 Focus time protegido
```

```plaintext
🎯 SMART SESSION PLANNER
- Planea sesiones de estudio optimizadas
- Balanceo automático de temas
- Warm-up y cool-down
- Spaced repetition integrado

User: "Tengo 2 horas libre"
AI genera:

📚 2-Hour Study Session:
├─ 0:00-0:10 🔥 Warm-up
│   └─ Review yesterday's concepts (flashcards)
├─ 0:10-0:50 💪 Main Topic: Integration
│   ├─ Watch video (15 min)
│   ├─ Read notes (10 min)
│   └─ Practice problems (15 min)
├─ 0:50-1:00 ☕ Break
├─ 1:00-1:40 💪 Second Topic: Linear Algebra
│   ├─ New concepts (20 min)
│   └─ Exercises (20 min)
├─ 1:40-1:50 🔄 Spaced Repetition
│   └─ Review concepts from last week
└─ 1:50-2:00 📝 Reflection
    └─ What did you learn? Rate difficulty

🎯 Goal: Master 2 concepts
⚡ Estimated retention: 85%
```

```plaintext
👥 INTELLIGENT PEER MATCHING
- Match con estudiantes similares
- Study groups automáticos
- Peer tutoring marketplace
- Collaborative problem solving

AI matching:
Alice + Bob = Perfect match because:
- Similar learning goals (ML)
- Complementary strengths (Alice: Math, Bob: Programming)
- Compatible study times
- Both prefer collaborative learning
- Similar pace

Features:
- Video study sessions
- Shared whiteboards
- Co-editing notes
- Challenge each other
- Track group progress
```

```plaintext
👨‍🏫 EXPERT MARKETPLACE
- Connect with teachers/tutors
- On-demand help (Uber for tutoring)
- Scheduled deep-dives
- Specialization matching

User: "Stuck on quantum mechanics problem"
AI:
1. Tries to help
2. If insufficient: "Would you like expert help?"
3. Matches with Dr. Johnson (Quantum Physics PhD)
4. Books 30-min session
5. Records key learnings
6. Adds to knowledge graph
```

```plaintext
🔬 AI-GENERATED SIMULATIONS
- Physics simulations
- Chemistry reactions
- Math visualizations
- Biology processes
- Economics models

User: "No entiendo cómo funciona un péndulo"
AI genera:
- Interactive pendulum simulation
- Sliders para cambiar: masa, longitud, ángulo, gravedad
- Gráficas en tiempo real: posición, velocidad, energía
- Ecuaciones mostradas dinámicamente
- "What if?" scenarios
- Guías paso a paso
```

```plaintext
🎬 MULTI-MODAL CONTENT
- Videos generados por AI
- Podcasts educativos
- Interactive comics
- VR/AR experiences (futuro)
- 3D models interactivos

Para cada concepto:
📹 Video: Explicación visual (5 min)
🎧 Audio: Resumen en podcast (3 min)
📱 Interactive: Ejercicios prácticos
📊 Visual: Infografías animadas
📖 Text: Guía detallada
🎮 Game: Mini-juego educativo
```

```plaintext
🏢 ENTERPRISE LEARNING
- Onboarding automático personalizado
- Skill gap analysis
- Training paths por rol
- Certification tracking
- ROI measurement

Company compra platform:
- 500 employees
- AI analiza roles y skills
- Genera training personalizado para cada uno
- Tracks progress
- Certifica competencias
- Reporta a HR

Value:
- Reduce onboarding time 60%
- Increase retention 40%
- Track compliance automatically
- Measure learning ROI
```

```plaintext
📈 CAREER ADVANCEMENT
- Industry skills tracking
- Certification roadmaps
- Job market alignment
- Resume optimization
- Interview preparation

User: "Quiero ser Data Scientist"
AI:
1. Analiza perfil actual
2. Compara con 10,000 Data Scientists
3. Identifica gaps
4. Genera roadmap
5. Conecta con oportunidades
6. Prepara para entrevistas
7. Negotiation coaching
```

```plaintext
🔬 AI RESEARCH ASSISTANT
- Literature review automático
- Paper summarization
- Hypothesis generation
- Data analysis suggestions
- Citation management
- Collaboration tools

Researcher: "Estudio cancer therapeutics"
AI:
- Monitorea nuevos papers (arXiv, PubMed)
- Resume papers relevantes daily
- Identifica gaps en literatura
- Sugiere experimentos
- Conecta con colaboradores
- Genera visualizaciones
```

```plaintext
🤝 ACADEMIC NETWORK
- Find collaborators por expertise
- Lab notebook digital
- Dataset sharing
- Reproducible research
- Grant writing assistance

Platform features:
- Knowledge graph de research
- Automated citation networks
- Collaboration matching
- Funding opportunity alerts
- Conference recommendations
```

```plaintext
💵 REVENUE STREAMS

1. FREEMIUM MODEL
   Free: Basic features
   Pro ($9.99/mo): Advanced AI, unlimited content
   Teams ($49/mo): Collaboration tools
   Enterprise (Custom): Full platform

2. MARKETPLACE
   - User-generated content (70/30 split)
   - Expert tutoring (platform takes 20%)
   - Course sales
   - Certification programs

3. B2B/B2G
   - Schools: $5 per student/year
   - Universities: $50k-500k/year
   - Corporations: $100k-1M/year
   - Governments: Multi-million contracts

4. DATA INSIGHTS
   - Anonymous learning analytics
   - Skills trend reports
   - Education research data
   - Corporate training insights

5. CERTIFICATIONS
   - Industry-recognized certificates
   - Partnership with universities
   - Professional credentials
   - Employer validation

6. ADVERTISING (Ethical)
   - Relevant educational content
   - Scholarship opportunities
   - Course recommendations
   - Tool suggestions
```

```plaintext
📈 PATH TO $1 BILLION

YEAR 1: 🌱 Launch & Validation
- 10K users (students)
- Focus: Product-market fit
- Revenue: ~$50K (freemium)
- Funding: Seed round $2M

YEAR 2: 🚀 Growth
- 500K users
- Expand to 10 countries
- B2B pilot with 50 schools
- Revenue: ~$5M
- Funding: Series A $15M

YEAR 3: 🏢 Enterprise
- 5M users
- 1000 schools
- 50 corporations
- Revenue: ~$50M
- Funding: Series B $50M

YEAR 4: 🌍 Global Scale
- 20M users
- International expansion
- University partnerships
- Revenue: ~$200M
- Profitable

YEAR 5: 🦄 Unicorn
- 50M+ users
- Dominant in education tech
- Multiple verticals (corporate, academic, K-12)
- Revenue: ~$500M
- Valuation: $1B+

EXIT STRATEGY:
- IPO: $3-5B valuation
- Acquisition: Google/Microsoft/Coursera
- Stay independent: Build to $10B+
```

```plaintext
🤖👨‍🏫 BEST OF BOTH WORLDS
- AI para personalización y escala
- Humans para empatía y motivación
- Seamless handoff entre AI y teacher
- AI augments teachers, not replaces

Teacher's Dashboard:
- Ve progreso de 30 estudiantes en real-time
- AI identifica quién necesita ayuda
- Teacher interviene solo cuando necesario
- AI prepara contexto para teacher
- Teacher feedback mejora AI
```

```plaintext
✅ RESPONSIBLE AI
- Transparencia total en algoritmos
- No manipulation o dark patterns
- Privacy-first (GDPR compliant)
- No vendor lock-in (export data)
- Open standards
- Explainable decisions

User siempre puede:
- Ver por qué AI sugirió algo
- Desactivar features
- Exportar todos sus datos
- Opt-out de analytics
- Control total de privacidad
```

```plaintext
♿ UNIVERSAL ACCESS
- Multiple languages (100+)
- Screen reader compatible
- Dyslexia-friendly fonts
- Audio descriptions
- Sign language videos
- Low-bandwidth mode
- Offline functionality
- Free tier robusto

Mission: Education para TODOS
```

```plaintext
🎒 K-12 FEATURES
- Parent dashboard
- Teacher collaboration tools
- Safe, moderated environment
- Age-appropriate content
- Homework help
- Progress reports
- Behavioral analytics (with consent)
- Anti-cheating measures

Parent App:
"Tu hijo estudió 45 min hoy"
"Fortaleza: Matemáticas"
"Área a reforzar: Comprensión lectora"
"Próximo examen: Viernes (Ciencias)"
```

```plaintext
🎓 UNIVERSITY FEATURES
- LMS integration (Canvas, Blackboard)
- Research tools
- Thesis writing assistant
- Group projects
- Plagiarism detection
- Citation management
- Grade prediction
- Career services integration

Student Dashboard:
- All courses in one place
- Unified calendar
- Cross-course connections
- Study group finder
- Office hours scheduler
```

```plaintext
💼 CORPORATE FEATURES
- Skills inventory
- Compliance training
- Role-based learning
- Performance integration
- Leadership development
- Soft skills assessment
- Team building
- Succession planning

Manager Dashboard:
- Team skill matrix
- Training ROI
- Promotion readiness
- Skill gap analysis
- Budget optimization
```

```plaintext
🥽 IMMERSIVE LEARNING
- Virtual labs
- Historical recreations
- 3D anatomy exploration
- Virtual field trips
- Spatial learning
- Collaborative VR classrooms

Example:
History class: "Visit" Ancient Rome in VR
Chemistry: Manipulate molecules in 3D
Astronomy: Explore solar system at scale
Medicine: Practice surgery in VR
```

```plaintext
🧠 BCI INTEGRATION
- Measure attention real-time
- Detect confusion
- Optimize content timing
- Adaptive difficulty
- Biometric feedback

Wearable detects:
- Focus level
- Cognitive load
- Stress/anxiety
- Optimal learning state
- Sleep quality

AI adjusts:
- Pace of content
- Difficulty
- Break timing
- Content format
```

```plaintext
👻 HOLOGRAPHIC AI TEACHERS
- Life-size hologram teacher
- Natural interaction
- Body language
- Presence feeling
- Group instruction

Classroom:
30 students
1 holographic AI teacher
Personalizes for each student
Scales infinitely
Never tired
```

```plaintext
🏃 PERSONAL SUCCESS COACH
Premium feature: $29/mo

- Daily check-ins
- Goal setting & tracking
- Accountability
- Motivation
- Habit formation
- Wellness integration
- Life coaching

Morning message:
"Good morning Alice!
Today's goals:
✅ Complete Calculus quiz (30 min)
✅ Review Linear Algebra (15 min)
✅ Exercise (recommended 20 min)

You're on a 5-day streak! Keep it up! 💪

Your energy is best 8-10am.
Block that time for Math.

Remember your goal:
Master Machine Learning by December 🎯"
```

```plaintext
👥 DREAM TEAM SUBSCRIPTION
Premium: $99/mo

Access to:
- Nobel laureates (recorded sessions)
- Industry leaders
- Best professors globally
- Exclusive masterclasses
- Early access to content
- Priority support
- Private community

Monthly masterclass:
"This month: Andrew Ng talks about
Future of AI and Learning"
```

```plaintext
🌍 AI LANGUAGE TUTOR
- Native-like conversation practice
- Cultural context
- Real-world scenarios
- Pronunciation feedback
- Writing correction
- Immersive experiences

Practice Spanish:
AI genera escenarios:
- Ordering at restaurant
- Job interview
- Making friends
- Emergency situations
- Business meeting

Real-time feedback:
✅ Pronunciation: 95%
⚠️ Grammar: "ser vs estar"
💡 Tip: "Los españoles usan..."
```

```plaintext
🎵 CREATIVE LEARNING
- Music theory tutor
- Composition feedback
- Art technique analysis
- Performance coaching
- Creative challenges

Upload piano practice:
AI analyzes:
- Timing accuracy
- Dynamics
- Technique
- Expression
- Improvement areas

Generates practice plan:
"Focus on measures 12-16"
"Practice left hand separately"
"Slow tempo by 20%"
```

```plaintext
🏠 PRACTICAL SKILLS
- Cooking lessons
- Financial literacy
- Home repair
- Parenting tips
- Relationship advice
- Mental health
- Fitness coaching

"How do I budget?"
AI genera:
- Personal finance course
- Budget template
- Expense tracker
- Savings goals
- Investment basics
- Tracks your progress
```

```plaintext
📊 MEASURING SUCCESS

User Level:
- Learning velocity (concepts/week)
- Retention rate (30/90 days)
- Skill acquisition
- Goal achievement
- Satisfaction (NPS)

Platform Level:
- 50M+ active users
- 1B+ learning interactions/month
- 95% satisfaction rate
- 85% retention (monthly)
- 100+ countries

Social Impact:
- Democratized education
- Reduced education gap
- Increased accessibility
- Millions of lives impacted
- Measurable skill improvement
```

```plaintext
📖 REAL IMPACT

Story 1: Rural Student → MIT
"María from rural Mexico used Latzu
to prepare for university.
She's now at MIT studying CS.
Full scholarship."

Story 2: Career Pivot
"John, 45, coal miner.
Used Latzu to learn data science.
Now works at Google.
Salary tripled."

Story 3: Lifelong Learning
"Margaret, 70, always wanted to
understand quantum physics.
Latzu made it accessible.
Now she audits university courses."

Impact: Changed millions of lives
```

```plaintext
🦄 LATZU PLATFORM

Problem:
- Education is broken
- One-size-fits-all
- Expensive
- Inaccessible
- Boring

Solution:
AI-powered adaptive learning platform that:
- Personalizes for EACH student
- Makes learning addictive (good way)
- 10x cheaper than traditional
- Accessible to everyone
- Actually works

Market:
- Global education: $7 TRILLION
- EdTech: $340 BILLION (growing 16%/year)
- Corporate training: $370 BILLION
- TAM: $1 TRILLION+

Traction:
- Year 1: 50K users, $100K revenue
- Year 2: 5M users, $50M revenue
- Year 3: 50M users, $500M revenue
- Year 5: 200M users, $2B revenue

Moat:
- Network effects (más users = mejor AI)
- Data moat (learning patterns)
- Tech moat (meta-modelo único)
- Brand moat (trust in education)

Why Now:
- GPT-4 made it possible
- Remote learning normalized
- Graph DBs matured
- Education crisis urgent

Team:
- You: Vision + Tech
- Need: Education expert
- Need: Growth hacker
- Need: Fundraising expert

Ask:
- $5M Seed
- 18 months runway
- Hire 20 people
- Reach 1M users

Exit:
- IPO in 5 years: $5B valuation
- or Acquisition: Google/Microsoft

This is the future of education.
Let's build it. 🚀
```

---

**User**

y por ejemplo tambien para el trabajo, que pueda grabar reuniones o clases, y que me ayude a tener todo el conocimiento y todos los puntos o informacion que no se me olvide ningun detalle de nad y sea extremadamente productivo y organizado

---

**Cursor**

# 🧠 LATZU PLATFORM - Tu Segundo Cerebro Profesional

## El Sistema de Productividad y Conocimiento Definitivo

¡EXCELENTE idea! Esto convierte Latzu en un **SISTEMA DE PRODUCTIVIDAD TOTAL** que no solo enseña, sino que **CAPTURA, ORGANIZA y ACTIVA** todo tu conocimiento profesional. Es como tener un **asistente personal con memoria perfecta**.

---

## 🎙️ 1. MEETING INTELLIGENCE & AUTO-DOCUMENTATION

### A. Meeting Recorder & Transcription

```
🎤 SMART MEETING RECORDER

Antes de la reunión:
- Integra con Calendar (Google, Outlook)
- Auto-join Zoom/Meet/Teams
- Prepara agenda basado en contexto
- Resume meetings anteriores relacionadas
- Identifica participantes y sus roles

Durante:
- Graba audio/video
- Transcripción en tiempo real
- Speaker identification
- Detecta action items automáticamente
- Identifica decisiones importantes
- Captura preguntas sin responder
- Marca momentos clave

Después:
- Summary automático
- Action items asignados
- Follow-up tasks creados
- Emails de seguimiento (draft)
- Knowledge base actualizado
- Sincroniza con CRM/Project tools
```

### B. Intelligent Meeting Summary

```
📝 AUTO-GENERATED MEETING NOTES

Original meeting: 1 hora, 15 personas
AI genera automáticamente:

┌─────────────────────────────────────────┐
│ 📅 Product Planning Meeting             │
│ Oct 2, 2025 | 10:00-11:00 AM           │
│ Participants: John, Mary, Alex (+12)    │
├─────────────────────────────────────────┤
│                                         │
│ 🎯 KEY DECISIONS:                       │
│ ✅ Launch MVP by Nov 15                 │
│ ✅ Add AI feature to roadmap            │
│ ✅ Budget approved: $50k                │
│                                         │
│ 📋 ACTION ITEMS:                        │
│ • @John: Design mockups by Oct 5        │
│ • @Mary: User research (Oct 10)        │
│ • @Alex: Tech spec document (Oct 7)    │
│                                         │
│ 💡 KEY INSIGHTS:                        │
│ - Users want mobile app (mentioned 5x)  │
│ - Competitor launched similar feature   │
│ - Team concerns about timeline          │
│                                         │
│ ❓ OPEN QUESTIONS:                      │
│ • What about Android version?           │
│ • Who handles QA?                       │
│ • Integration with legacy system?       │
│                                         │
│ 📎 REFERENCES:                          │
│ • Product roadmap (link)                │
│ • Previous meeting notes (Sep 25)       │
│ • Market research doc (link)            │
│                                         │
│ 🔗 RELATED:                             │
│ → Sprint Planning (Oct 5)               │
│ → Budget Review (Oct 10)                │
│ → User Testing Session (Oct 12)         │
└─────────────────────────────────────────┘

🎧 Escucha el audio completo (1:00:23)
📄 Lee la transcripción completa
🔍 Busca en esta reunión: [search box]

⚡ QUICK ACTIONS:
• Send summary to team
• Create tasks in Asana
• Schedule follow-up
• Share key points on Slack
```

### C. Searchable Meeting Database

```
🔍 SEARCH ACROSS ALL MEETINGS

User: "¿Cuándo decidimos cambiar el logo?"
AI busca en:
- 847 meetings grabadas
- 2,340 horas de audio
- Encuentra en 0.3 segundos

Results:
┌─────────────────────────────────────────┐
│ 🎯 Found in: Brand Review Meeting       │
│ Date: Aug 15, 2025                      │
│ Time: 00:23:15 - 00:27:40              │
│                                         │
│ Context:                                │
│ Mary: "El logo actual no funciona       │
│        en mobile..."                    │
│ John: "Estoy de acuerdo, cambiémoslo"  │
│ Decision: ✅ Redesign approved          │
│                                         │
│ [▶️ Play clip] [📄 Read transcript]    │
└─────────────────────────────────────────┘

También mencionado en:
- Marketing Sync (Aug 20)
- CEO Update (Aug 22)
- Design Review (Aug 25)
```

---

## 📚 2. KNOWLEDGE CAPTURE & ORGANIZATION

### A. Class/Lecture Recording & Notes

```
🎓 LECTURE INTELLIGENCE

Durante clase:
- Graba automáticamente
- Transcribe en tiempo real
- Identifica conceptos clave
- Captura fórmulas/diagramas (OCR)
- Detecta cuando escribes "⭐" en notes
- Marca secciones confusas (via your reactions)

Después de clase:
AI genera:

📖 LECTURE NOTES (Auto-organized)

Class: Advanced Calculus
Professor: Dr. Smith
Date: Oct 2, 2025

📌 MAIN TOPICS:
1. Integration by Parts
   ├─ Formula: ∫u dv = uv - ∫v du
   ├─ Example 1: [worked out]
   ├─ Example 2: [worked out]
   └─ Key insight: Choose u wisely

2. Trigonometric Substitution
   ├─ When to use
   ├─ Common patterns
   └─ Practice problems

🎯 KEY CONCEPTS:
• Integration techniques comparison
• When to use which method
• Common mistakes to avoid

⭐ IMPORTANT MOMENTS:
[23:15] - Trick for remembering formula
[45:30] - Common exam question type
[58:00] - Homework hints

❓ MY QUESTIONS:
• How to choose u vs dv? (ask in OH)
• Why does this method work? (research)

📝 ASSIGNMENTS:
• Problems 1-10 (due Friday)
• Reading: Chapter 7.2-7.3

🔗 RELATED CONCEPTS:
→ Derivatives (from Week 2)
→ Chain Rule (prerequisite)
→ Will need for: Differential Equations

📚 RESOURCES:
• Textbook section 7.1
• Khan Academy video
• Practice problems generated by AI
• Flashcards created (25 cards)

⚡ ACTIONS:
• Review flashcards (tonight)
• Do homework (Wednesday)
• Office hours (Thursday 3pm)
```

### B. Multi-Source Knowledge Aggregation

```
🧠 UNIFIED KNOWLEDGE BASE

AI consolida de TODAS las fuentes:

Sources:
📹 Meetings (work)
🎓 Lectures (study)
📧 Emails (important ones)
💬 Slack/Teams messages
📄 Documents you read
🌐 Web articles you save
📱 Voice memos
✍️ Manual notes

Creates:
┌─────────────────────────────────────────┐
│ YOUR KNOWLEDGE GRAPH                    │
├─────────────────────────────────────────┤
│                                         │
│ 🏢 WORK                                 │
│ ├─ Projects (12 active)                │
│ │  ├─ MVP Launch                       │
│ │  │  ├─ Meetings: 23                 │
│ │  │  ├─ Decisions: 47                │
│ │  │  ├─ Tasks: 156 (34 yours)        │
│ │  │  └─ Docs: 89                     │
│ │  └─ Q4 Planning                      │
│ ├─ People (connections)                │
│ │  ├─ John (boss)                      │
│ │  │  └─ Last 1:1: Key points...      │
│ │  └─ Mary (PM)                        │
│ │     └─ Working on: Feature X        │
│ └─ Skills                              │
│    └─ Project Management: ⭐⭐⭐⭐       │
│                                         │
│ 📚 LEARNING                             │
│ ├─ Current Courses (3)                 │
│ │  ├─ Machine Learning                │
│ │  │  ├─ Progress: 65%                │
│ │  │  ├─ Lectures: 18/28              │
│ │  │  └─ Next: Neural Networks        │
│ │  └─ ...                              │
│ └─ Concepts Mastered (342)             │
│                                         │
│ 💡 INSIGHTS                             │
│ ├─ "Teams wants feature X" (3x)       │
│ ├─ "Budget constraints mentioned"     │
│ └─ "Need to learn more about Y"       │
└─────────────────────────────────────────┘

🔍 Search anything:
"¿Qué dijo John sobre el presupuesto?"
→ Finds across 15 meetings, 23 emails, 5 docs
```

---

## 🎯 3. INTELLIGENT TASK & PROJECT MANAGEMENT

### A. Auto-Task Extraction

```
✅ SMART TASK MANAGEMENT

De meeting:
"John, puedes enviarme ese reporte para el viernes?"
                    ↓
AI crea automáticamente:
┌─────────────────────────────────────────┐
│ 📋 TASK CREATED                         │
├─────────────────────────────────────────┤
│ Title: Send report to Mary              │
│ Assigned: You (John mentioned you)      │
│ Due: Friday, Oct 6, 5:00 PM            │
│ Priority: Medium                        │
│ Context: Product Planning Meeting       │
│ Related: Q4 Review Project              │
│                                         │
│ 🔔 Reminders:                           │
│ • Thursday 3pm: "Start if not started" │
│ • Friday 11am: "Due in 6 hours!"       │
│                                         │
│ 💡 AI Suggestions:                      │
│ • Template from last report (Sep)      │
│ • Data needed: Analytics dashboard     │
│ • Estimated time: 2 hours              │
│ • Best time to do: Wed 2-4pm (blocked) │
└─────────────────────────────────────────┘
```

### B. Context-Aware Task Prioritization

```
🎯 INTELLIGENT PRIORITIZATION

AI analiza:
- Deadlines
- Dependencies
- Your energy levels
- Meeting schedule
- Task complexity
- Importance (from context)
- Team dependencies

Your dashboard cada mañana:

┌─────────────────────────────────────────┐
│ 🌅 GOOD MORNING, JOHN                   │
│ Today: Oct 3, 2025                      │
├─────────────────────────────────────────┤
│                                         │
│ 🔥 TOP PRIORITIES TODAY:                │
│                                         │
│ 1. 🚨 Finish tech spec [2h]            │
│    Due: TODAY 5pm                       │
│    Blocking: Mary, Alex                 │
│    Best time: 9-11am (your peak focus)  │
│    📎 Context: From meeting yesterday   │
│                                         │
│ 2. 📧 Review budget proposal [30m]      │
│    Due: Tomorrow                        │
│    Needs: Finance data (requested)      │
│    Do: After lunch                      │
│                                         │
│ 3. 💬 1:1 with Sarah [45m]             │
│    Time: 3pm (auto-blocked)             │
│    Prep: Review her last update         │
│    Topics: Career development           │
│                                         │
│ ⚡ CAN DO IF TIME:                      │
│ • Update roadmap deck (1h)              │
│ • Review PR from Alex (30m)            │
│                                         │
│ 📅 MEETINGS TODAY:                      │
│ 10am: Team Standup (15m)               │
│ 3pm: 1:1 Sarah (45m)                   │
│ 4pm: Design Review (30m)               │
│                                         │
│ 🎯 GOAL: Complete items 1-2            │
│ Realistic: 4 hours focused work        │
└─────────────────────────────────────────┘

🔔 You'll get reminded at the right times
```

---

## 📊 4. PRODUCTIVITY ANALYTICS & INSIGHTS

### A. Time & Energy Tracking

```
⚡ PERSONAL ANALYTICS

AI tracks (automatically):
- When you're most productive
- What tasks drain you
- Meeting fatigue patterns
- Focus time vs interrupt time
- Deep work capacity
- Optimal break timing

Weekly Report:

┌─────────────────────────────────────────┐
│ 📊 YOUR WEEK IN REVIEW                  │
│ Sep 25 - Oct 1, 2025                   │
├─────────────────────────────────────────┤
│                                         │
│ ⏱️ TIME BREAKDOWN:                      │
│ Meetings: ████████░░ 18h (45%)         │
│ Deep work: ██████░░░░ 12h (30%)        │
│ Email/comms: ████░░░░░░ 8h (20%)       │
│ Breaks: ██░░░░░░░░ 2h (5%)            │
│                                         │
│ 🎯 PRODUCTIVITY SCORE: 87/100          │
│ ↑ Up 12% from last week                │
│                                         │
│ ✅ COMPLETED: 23/28 tasks (82%)        │
│ 🔥 Streak: 12 days                     │
│                                         │
│ 💡 INSIGHTS:                            │
│ • Peak focus: 9-11am (protect this!)   │
│ • Meetings drain you (Thu afternoon)   │
│ • Best deep work: Wed morning          │
│ • Too many context switches (17/day)   │
│                                         │
│ 💪 IMPROVEMENTS:                        │
│ • Block 9-11am for deep work           │
│ • Batch meetings on Tue/Thu            │
│ • Limit Slack checks to 4x/day         │
│ • Take real lunch break (only 2/5 days)│
│                                         │
│ 🎉 WINS:                                │
│ • Shipped MVP feature ✅                │
│ • Great feedback from CEO              │
│ • Helped 3 team members                │
└─────────────────────────────────────────┘
```

### B. Meeting ROI Analysis

```
💼 MEETING INTELLIGENCE

AI analiza cada meeting:
- Was it worth it?
- Could've been an email?
- Action items created
- Decisions made
- Your engagement level

Meeting Report:

┌─────────────────────────────────────────┐
│ 📊 MEETING ANALYSIS                     │
│ Product Planning - Oct 2                │
├─────────────────────────────────────────┤
│                                         │
│ ⏱️ Duration: 1h (scheduled 1h)         │
│ 👥 Attendees: 15                        │
│ 💰 Cost: ~$1,500 (hourly rates)        │
│                                         │
│ 📈 EFFECTIVENESS SCORE: 7.5/10          │
│                                         │
│ ✅ POSITIVE:                            │
│ • 3 key decisions made                  │
│ • 8 action items assigned               │
│ • Good participation (87%)              │
│ • Stayed on topic                       │
│                                         │
│ ⚠️ COULD IMPROVE:                       │
│ • Started 5 min late                    │
│ • 2 tangents (10 min lost)             │
│ • 3 people not needed (Sarah, Alex, Bo) │
│ • Could've been 45 min                  │
│                                         │
│ 💡 AI SUGGESTIONS:                      │
│ Next time:                              │
│ • Invite only: 12 people (-3)          │
│ • Send pre-read 24h before             │
│ • Use parking lot for tangents         │
│ • End with clear actions               │
│                                         │
│ 🎯 ROI: Good (worth the time)          │
└─────────────────────────────────────────┘
```

---

## 🔗 5. INTEGRATIONS & AUTOMATION

### A. Tool Integration Hub

```
🔌 CONNECTED PRODUCTIVITY

Integra con TODO:

📧 Email:
- Gmail, Outlook
- Auto-categorize
- Draft responses
- Extract action items

📅 Calendar:
- Google, Outlook, Apple
- Smart scheduling
- Meeting prep
- Buffer time

💬 Communication:
- Slack, Teams, Discord
- Important messages
- @mentions tracking
- Thread summaries

📊 Project Management:
- Asana, Jira, Monday
- Auto-create tasks
- Status updates
- Dependency tracking

💾 Storage:
- Google Drive, Dropbox, OneDrive
- Index all documents
- Smart search
- Version tracking

🎥 Video:
- Zoom, Meet, Teams
- Auto-record
- Join meetings
- Transcribe

📝 Notes:
- Notion, Evernote, OneNote
- Sync bidirectional
- Smart linking
- Template library

🏢 CRM/Sales:
- Salesforce, HubSpot
- Meeting notes → CRM
- Contact enrichment
- Follow-up automation

Flow:
Meeting happens (Zoom)
    ↓
Auto-transcribed
    ↓
Summary created
    ↓
Tasks extracted → Asana
    ↓
Calendar updated
    ↓
Email sent to team
    ↓
Slack notification
    ↓
Knowledge base updated
    ↓
CRM contact enriched

ALL AUTOMATIC ✨
```

### B. Smart Workflows

```
⚡ CUSTOM AUTOMATION

Examples:

WORKFLOW 1: Post-Meeting
Trigger: Meeting ends
Actions:
1. Transcribe & summarize (2 min)
2. Extract action items
3. Create tasks in Asana
4. Send summary email
5. Update project docs
6. Schedule follow-ups
7. Log in CRM

WORKFLOW 2: Weekly Review
Trigger: Friday 4pm
Actions:
1. Compile week summary
2. List accomplishments
3. Carry over incomplete tasks
4. Prep next week plan
5. Schedule important tasks
6. Send team update

WORKFLOW 3: 1:1 Prep
Trigger: 24h before 1:1
Actions:
1. Pull last 1:1 notes
2. Review action items status
3. Compile topics to discuss
4. Suggest agenda
5. Prepare talking points
6. Send calendar reminder

WORKFLOW 4: Daily Standup
Trigger: Every morning 9am
Actions:
1. Yesterday's accomplishments
2. Today's plan
3. Blockers identified
4. Post to Slack channel
5. Notify if help needed

Create ANY custom workflow:
"When X happens, do Y"
No-code automation builder
```

---

## 🎙️ 6. VOICE & MOBILE EXPERIENCE

### A. Voice-First Interface

```
🗣️ VOICE COMMANDS

Completamente hands-free:

"Hey Latzu..."
├─ "What's my next meeting?"
├─ "Summarize today's standup"
├─ "Add task: Call John by Friday"
├─ "What did we decide about the logo?"
├─ "Show my top priorities"
├─ "Schedule focus time tomorrow"
├─ "Send summary to team"
└─ "What should I work on now?"

Durante meetings:
"Hey Latzu, bookmark this" → Marca momento
"Hey Latzu, action item for Mary" → Crea task
"Hey Latzu, question" → Marca para follow-up

Conduciendo:
"Hey Latzu, voice memo about..."
→ Transcribe, categoriza, agrega a knowledge base

Caminando:
"Hey Latzu, what did I miss?"
→ Resume todos los updates importantes
```

### B. Mobile Experience

```
📱 MOBILE APP (iOS/Android)

Features:

🎤 Quick Capture:
- Voice memos (auto-transcribe)
- Photo notes (OCR)
- Quick tasks
- Scan documents

📊 Dashboard:
- Today's priorities
- Upcoming meetings
- Recent decisions
- Quick search

🔔 Smart Notifications:
- Task reminders (context-aware)
- Meeting prep (15 min before)
- Follow-up nudges
- Important updates only

⚡ Quick Actions:
- Check off tasks
- Snooze reminders
- Send quick updates
- View summaries

🌐 Offline Mode:
- Downloaded transcripts
- Cached notes
- Offline search
- Sync when online

Widget:
┌─────────────────────┐
│ 🎯 NEXT:            │
│ Tech spec (2h left) │
│                     │
│ 📅 SOON:            │
│ 3pm - 1:1 Sarah    │
│                     │
│ ✅ TODAY: 3/7      │
└─────────────────────┘
```

---

## 🧠 7. SECOND BRAIN FEATURES

### A. Automatic Connection Finding

```
🔗 INTELLIGENT LINKING

AI encuentra conexiones que tú no ves:

Example:
You're in meeting about "Q4 Launch"
AI notices:
- Similar discussion in Aug meeting
- Related task assigned last week
- Budget doc mentions this
- John asked about this via email
- Competitor did similar thing (article you saved)

Sidebar appears:
┌─────────────────────────────────────────┐
│ 🔗 RELATED CONTENT                      │
├─────────────────────────────────────────┤
│                                         │
│ 📅 Previous Meeting (Aug 20)           │
│ "Initial discussion of Q4 plans"       │
│ → [View notes]                          │
│                                         │
│ 📧 Email Thread (Sep 15)               │
│ John: "Thoughts on Q4 timeline?"       │
│ → [Read thread]                         │
│                                         │
│ 📊 Budget Document (Sep 25)            │
│ "Q4 allocation: $50k approved"         │
│ → [Open doc]                            │
│                                         │
│ 📰 Article (Sep 30)                    │
│ "Competitor launches similar feature"  │
│ → [Read article]                        │
│                                         │
│ 💡 AI INSIGHT:                          │
│ "Timeline might be tight based on      │
│  previous project (took 6 weeks)"      │
└─────────────────────────────────────────┘

You now have FULL context instantly
```

### B. Proactive Insights

```
💡 AI ASSISTANT PROACTIVELY HELPS

Morning briefing:
┌─────────────────────────────────────────┐
│ ☀️ GOOD MORNING BRIEF                   │
│ Oct 3, 2025 - 8:00 AM                  │
├─────────────────────────────────────────┤
│                                         │
│ 🎯 YOUR DAY:                            │
│ • 3 meetings (4h total)                │
│ • 4 hours deep work available          │
│ • 2 urgent tasks                        │
│                                         │
│ ⚠️ ATTENTION NEEDED:                    │
│ • Tech spec due TODAY 5pm              │
│   → You have 4h blocked (2-6pm)        │
│   → Draft is 60% done                  │
│   → Mary needs it for her meeting      │
│                                         │
│ • John's 1:1 tomorrow                  │
│   → No prep done yet                   │
│   → Suggested topics: [3 items]        │
│   → 15 min prep needed                 │
│                                         │
│ 💡 INSIGHTS:                            │
│ • Sarah mentioned "need help" in Slack │
│   → Might need to check in             │
│                                         │
│ • Budget meeting next week             │
│   → You haven't reviewed numbers       │
│   → Add 1h review time?                │
│                                         │
│ 📧 IMPORTANT EMAILS:                    │
│ • CEO update on Q4 (read)              │
│ • Mary needs approval (respond)        │
│                                         │
│ 🎉 WINS YESTERDAY:                      │
│ • Shipped feature (congrats!)          │
│ • Great meeting feedback               │
└─────────────────────────────────────────┘

🤖 "Ready to start your day?"
```

---

## 🎯 8. USE CASES ESPECÍFICOS

### A. For Executives

```
👔 EXECUTIVE MODE

Features:
- Meeting prep auto-generated
- Key decisions highlighted
- Team status at a glance
- Strategic insights
- Delegation tracking
- Network management

CEO Dashboard:
┌─────────────────────────────────────────┐
│ 📊 EXECUTIVE COMMAND CENTER             │
├─────────────────────────────────────────┤
│                                         │
│ 🎯 PRIORITIES THIS WEEK:                │
│ 1. Q4 Board Meeting (Thu)              │
│    Status: ⚠️ Needs prep (3h)          │
│    Materials: 80% ready                 │
│                                         │
│ 2. Close Series B ($10M)               │
│    Status: ✅ On track                  │
│    Next: Term sheet review (Mon)       │
│                                         │
│ 3. Hire VP Engineering                 │
│    Status: 🔍 3 candidates             │
│    Next: Final interviews (Tue)        │
│                                         │
│ 📈 COMPANY METRICS:                     │
│ Revenue: $2M (↑15% MoM)                │
│ Users: 50K (↑20% MoM)                  │
│ Churn: 2.1% (↓0.3%)                    │
│                                         │
│ 👥 TEAM PULSE:                          │
│ Morale: 8.2/10 (good)                  │
│ Concerns: 2 (review)                    │
│ Wins: 12 this week                     │
│                                         │
│ 💡 AI INSIGHTS:                         │
│ • Engineering team overworked          │
│   → Consider hiring 2 more             │
│ • Sales pipeline strong (close deals)  │
│ • Marketing ROI improved (double down) │
└─────────────────────────────────────────┘
```

### B. For Sales Teams

```
💼 SALES MODE

Every customer call:
- Auto-recorded
- Transcribed
- Pain points extracted
- Buying signals detected
- Next steps identified
- CRM auto-updated

After call:
┌─────────────────────────────────────────┐
│ 📞 CALL SUMMARY                         │
│ Acme Corp - Demo Call                   │
│ Oct 3, 2025 | 45 min                   │
├─────────────────────────────────────────┤
│                                         │
│ 🎯 BUYING SIGNALS: ★★★★★ (Strong!)     │
│                                         │
│ 💰 DEAL SIZE: $50K/year                │
│ 📅 TIMELINE: Need by Nov 1             │
│ 👥 DECISION MAKERS: 3                  │
│    ├─ Sarah (Champion) ✅              │
│    ├─ Bob (CFO) - Needs ROI data       │
│    └─ Alice (CEO) - Not yet involved   │
│                                         │
│ ⚠️ CONCERNS RAISED:                     │
│ • Integration with Salesforce          │
│ • Data security (GDPR)                 │
│ • Onboarding timeline                  │
│                                         │
│ ✅ NEXT STEPS:                          │
│ 1. Send ROI calculator (do today)      │
│ 2. Schedule tech call with Bob (Fri)   │
│ 3. Prepare security docs               │
│ 4. Loop in Alice (champion to intro)   │
│                                         │
│ 💡 AI RECOMMENDATIONS:                  │
│ • Mention Case Study: Similar company  │
│ • Emphasize: Fast onboarding (concern) │
│ • Offer: Security audit report         │
│ • Timing: Follow up in 48h (optimal)   │
│                                         │
│ 🎭 COMPETITOR MENTIONED:                │
│ "We're also looking at Competitor X"   │
│ → Battle card prepared: [Link]         │
│                                         │
│ 📊 DEAL SCORE: 85/100                  │
│ Likelihood to close: High (75%)        │
└─────────────────────────────────────────┘

⚡ ALL info auto-added to Salesforce
📧 Draft follow-up email ready
📅 Next call auto-scheduled
```

### C. For Researchers/Academics

```
🔬 RESEARCH MODE

Features:
- Lab meeting transcripts
- Experiment documentation
- Literature tracking
- Collaboration notes
- Grant writing support
- Publication prep

Research Dashboard:
┌─────────────────────────────────────────┐
│ 🧪 RESEARCH PROJECT: Cancer Treatment   │
├─────────────────────────────────────────┤
│                                         │
│ 📊 EXPERIMENTS:                         │
│ • Completed: 47                         │
│ • Ongoing: 3                            │
│ • Results promising: 12                 │
│                                         │
│ 📚 LITERATURE:                          │
│ • Papers reviewed: 234                  │
│ • Relevant: 67                          │
│ • Cited in notes: 45                    │
│ • New this week: 8 (AI filtered)       │
│                                         │
│ 💡 AI INSIGHTS:                         │
│ • New paper relevant to Exp #23        │
│ • Similar research at MIT (collaborate?)│
│ • Gap in literature (opportunity!)     │
│                                         │
│ ✍️ WRITING:                             │
│ • Draft paper: 75% complete            │
│ • Sections needed: Results, Discussion  │
│ • Deadline: Oct 30 (4 weeks)           │
│ • On track: Yes                         │
│                                         │
│ 🤝 COLLABORATIONS:                      │
│ • Dr. Smith (weekly sync)              │
│ • Lab meeting notes (all captured)     │
│ • Shared ideas: 23                      │
└─────────────────────────────────────────┘
```

---

## 💰 9. BUSINESS VALUE PROPOSITION

### For Individuals ($15/month)

```
💎 PERSONAL PRODUCTIVITY

ROI Calculation:
Cost: $15/month ($180/year)

Value delivered:
• 2 hours/week saved (meetings, organization)
  → 100 hours/year
  → At $50/hour = $5,000 value

• Better decisions (access to all context)
  → Avoid 1 major mistake/year = $10,000+

• Career advancement (more productive)
  → Worth $5,000-$50,000 raise

• Stress reduction (organized, on top)
  → Priceless

ROI: 27,000% minimum
```

### For Teams ($25/user/month)

```
🏢 TEAM PRODUCTIVITY

For 50-person team:
Cost: $15,000/year

Value:
• Meeting time saved: 10 hours/person/month
  → 6,000 hours/year
  → At $100/hour = $600,000

• Better knowledge sharing
  → Avoid duplicated work = $200,000

• Faster onboarding
  → 50% reduction = $100,000

• Better decisions
  → 1% revenue impact = $100,000+

Total value: $1M+/year
ROI: 6,600%

Payback period: < 1 week
```

---

## 🚀 10. MVP PARA LANZAR

### Phase 1: Meeting Intelligence (Month 1-2)

```
✅ LAUNCH FEATURES:

1. Meeting Recorder
   - Zoom/Meet integration
   - Auto-transcription
   - Speaker identification

2. Smart Summaries
   - Key decisions
   - Action items
   - Important moments

3. Search
   - Search across meetings
   - Find by keyword
   - Time-stamped results

4. Task Extraction
   - Auto-create tasks
   - Assign to people
   - Due dates detected

5. Integrations
   - Calendar (Google/Outlook)
   - Tasks (Asana/Todoist)
   - Email (Gmail)

Target: 100 paying users
Price: $15/month
Revenue: $1,500/month
```

### Phase 2: Knowledge Base (Month 3-4)

```
6. Knowledge Graph
   - Connect all info
   - Smart linking
   - Context sidebar

7. Personal Dashboard
   - Daily briefing
   - Priority inbox
   - Quick search

8. Mobile App
   - Voice capture
   - Quick tasks
   - On-the-go access
```

### Phase 3: AI Assistant (Month 5-6)

```
9. Proactive Insights
   - Morning briefing
   - Smart suggestions
   - Pattern detection

10. Workflows
    - Post-meeting automation
    - Weekly reviews
    - Custom triggers
```

---

## 🎯 ¿EMPEZAMOS?

Propongo construir el **MVP de Meeting Intelligence** primero:

**Semana 1-2**:
- Integración Zoom/Meet
- Transcripción (Whisper API o similar)
- Summary generation (GPT-4)

**Semana 3-4**:
- Task extraction
- Search functionality
- Basic integrations

**Meta**:
- 10 beta users en Semana 2
- 100 paying users en Mes 2
- $1,500 MRR en Mes 2

**Luego agregamos**:
- Knowledge graph
- Flash

cards from meetings
- Learning features

¿Te parece? ¿Empezamos con el Meeting Recorder? 🚀

```plaintext
🎤 SMART MEETING RECORDER

Antes de la reunión:
- Integra con Calendar (Google, Outlook)
- Auto-join Zoom/Meet/Teams
- Prepara agenda basado en contexto
- Resume meetings anteriores relacionadas
- Identifica participantes y sus roles

Durante:
- Graba audio/video
- Transcripción en tiempo real
- Speaker identification
- Detecta action items automáticamente
- Identifica decisiones importantes
- Captura preguntas sin responder
- Marca momentos clave

Después:
- Summary automático
- Action items asignados
- Follow-up tasks creados
- Emails de seguimiento (draft)
- Knowledge base actualizado
- Sincroniza con CRM/Project tools
```

```plaintext
📝 AUTO-GENERATED MEETING NOTES

Original meeting: 1 hora, 15 personas
AI genera automáticamente:

┌─────────────────────────────────────────┐
│ 📅 Product Planning Meeting             │
│ Oct 2, 2025 | 10:00-11:00 AM           │
│ Participants: John, Mary, Alex (+12)    │
├─────────────────────────────────────────┤
│                                         │
│ 🎯 KEY DECISIONS:                       │
│ ✅ Launch MVP by Nov 15                 │
│ ✅ Add AI feature to roadmap            │
│ ✅ Budget approved: $50k                │
│                                         │
│ 📋 ACTION ITEMS:                        │
│ • @John: Design mockups by Oct 5        │
│ • @Mary: User research (Oct 10)        │
│ • @Alex: Tech spec document (Oct 7)    │
│                                         │
│ 💡 KEY INSIGHTS:                        │
│ - Users want mobile app (mentioned 5x)  │
│ - Competitor launched similar feature   │
│ - Team concerns about timeline          │
│                                         │
│ ❓ OPEN QUESTIONS:                      │
│ • What about Android version?           │
│ • Who handles QA?                       │
│ • Integration with legacy system?       │
│                                         │
│ 📎 REFERENCES:                          │
│ • Product roadmap (link)                │
│ • Previous meeting notes (Sep 25)       │
│ • Market research doc (link)            │
│                                         │
│ 🔗 RELATED:                             │
│ → Sprint Planning (Oct 5)               │
│ → Budget Review (Oct 10)                │
│ → User Testing Session (Oct 12)         │
└─────────────────────────────────────────┘

🎧 Escucha el audio completo (1:00:23)
📄 Lee la transcripción completa
🔍 Busca en esta reunión: [search box]

⚡ QUICK ACTIONS:
• Send summary to team
• Create tasks in Asana
• Schedule follow-up
• Share key points on Slack
```

```plaintext
🔍 SEARCH ACROSS ALL MEETINGS

User: "¿Cuándo decidimos cambiar el logo?"
AI busca en:
- 847 meetings grabadas
- 2,340 horas de audio
- Encuentra en 0.3 segundos

Results:
┌─────────────────────────────────────────┐
│ 🎯 Found in: Brand Review Meeting       │
│ Date: Aug 15, 2025                      │
│ Time: 00:23:15 - 00:27:40              │
│                                         │
│ Context:                                │
│ Mary: "El logo actual no funciona       │
│        en mobile..."                    │
│ John: "Estoy de acuerdo, cambiémoslo"  │
│ Decision: ✅ Redesign approved          │
│                                         │
│ [▶️ Play clip] [📄 Read transcript]    │
└─────────────────────────────────────────┘

También mencionado en:
- Marketing Sync (Aug 20)
- CEO Update (Aug 22)
- Design Review (Aug 25)
```

```plaintext
🎓 LECTURE INTELLIGENCE

Durante clase:
- Graba automáticamente
- Transcribe en tiempo real
- Identifica conceptos clave
- Captura fórmulas/diagramas (OCR)
- Detecta cuando escribes "⭐" en notes
- Marca secciones confusas (via your reactions)

Después de clase:
AI genera:

📖 LECTURE NOTES (Auto-organized)

Class: Advanced Calculus
Professor: Dr. Smith
Date: Oct 2, 2025

📌 MAIN TOPICS:
1. Integration by Parts
   ├─ Formula: ∫u dv = uv - ∫v du
   ├─ Example 1: [worked out]
   ├─ Example 2: [worked out]
   └─ Key insight: Choose u wisely

2. Trigonometric Substitution
   ├─ When to use
   ├─ Common patterns
   └─ Practice problems

🎯 KEY CONCEPTS:
• Integration techniques comparison
• When to use which method
• Common mistakes to avoid

⭐ IMPORTANT MOMENTS:
[23:15] - Trick for remembering formula
[45:30] - Common exam question type
[58:00] - Homework hints

❓ MY QUESTIONS:
• How to choose u vs dv? (ask in OH)
• Why does this method work? (research)

📝 ASSIGNMENTS:
• Problems 1-10 (due Friday)
• Reading: Chapter 7.2-7.3

🔗 RELATED CONCEPTS:
→ Derivatives (from Week 2)
→ Chain Rule (prerequisite)
→ Will need for: Differential Equations

📚 RESOURCES:
• Textbook section 7.1
• Khan Academy video
• Practice problems generated by AI
• Flashcards created (25 cards)

⚡ ACTIONS:
• Review flashcards (tonight)
• Do homework (Wednesday)
• Office hours (Thursday 3pm)
```

```plaintext
🧠 UNIFIED KNOWLEDGE BASE

AI consolida de TODAS las fuentes:

Sources:
📹 Meetings (work)
🎓 Lectures (study)
📧 Emails (important ones)
💬 Slack/Teams messages
📄 Documents you read
🌐 Web articles you save
📱 Voice memos
✍️ Manual notes

Creates:
┌─────────────────────────────────────────┐
│ YOUR KNOWLEDGE GRAPH                    │
├─────────────────────────────────────────┤
│                                         │
│ 🏢 WORK                                 │
│ ├─ Projects (12 active)                │
│ │  ├─ MVP Launch                       │
│ │  │  ├─ Meetings: 23                 │
│ │  │  ├─ Decisions: 47                │
│ │  │  ├─ Tasks: 156 (34 yours)        │
│ │  │  └─ Docs: 89                     │
│ │  └─ Q4 Planning                      │
│ ├─ People (connections)                │
│ │  ├─ John (boss)                      │
│ │  │  └─ Last 1:1: Key points...      │
│ │  └─ Mary (PM)                        │
│ │     └─ Working on: Feature X        │
│ └─ Skills                              │
│    └─ Project Management: ⭐⭐⭐⭐       │
│                                         │
│ 📚 LEARNING                             │
│ ├─ Current Courses (3)                 │
│ │  ├─ Machine Learning                │
│ │  │  ├─ Progress: 65%                │
│ │  │  ├─ Lectures: 18/28              │
│ │  │  └─ Next: Neural Networks        │
│ │  └─ ...                              │
│ └─ Concepts Mastered (342)             │
│                                         │
│ 💡 INSIGHTS                             │
│ ├─ "Teams wants feature X" (3x)       │
│ ├─ "Budget constraints mentioned"     │
│ └─ "Need to learn more about Y"       │
└─────────────────────────────────────────┘

🔍 Search anything:
"¿Qué dijo John sobre el presupuesto?"
→ Finds across 15 meetings, 23 emails, 5 docs
```

```plaintext
✅ SMART TASK MANAGEMENT

De meeting:
"John, puedes enviarme ese reporte para el viernes?"
                    ↓
AI crea automáticamente:
┌─────────────────────────────────────────┐
│ 📋 TASK CREATED                         │
├─────────────────────────────────────────┤
│ Title: Send report to Mary              │
│ Assigned: You (John mentioned you)      │
│ Due: Friday, Oct 6, 5:00 PM            │
│ Priority: Medium                        │
│ Context: Product Planning Meeting       │
│ Related: Q4 Review Project              │
│                                         │
│ 🔔 Reminders:                           │
│ • Thursday 3pm: "Start if not started" │
│ • Friday 11am: "Due in 6 hours!"       │
│                                         │
│ 💡 AI Suggestions:                      │
│ • Template from last report (Sep)      │
│ • Data needed: Analytics dashboard     │
│ • Estimated time: 2 hours              │
│ • Best time to do: Wed 2-4pm (blocked) │
└─────────────────────────────────────────┘
```

```plaintext
🎯 INTELLIGENT PRIORITIZATION

AI analiza:
- Deadlines
- Dependencies
- Your energy levels
- Meeting schedule
- Task complexity
- Importance (from context)
- Team dependencies

Your dashboard cada mañana:

┌─────────────────────────────────────────┐
│ 🌅 GOOD MORNING, JOHN                   │
│ Today: Oct 3, 2025                      │
├─────────────────────────────────────────┤
│                                         │
│ 🔥 TOP PRIORITIES TODAY:                │
│                                         │
│ 1. 🚨 Finish tech spec [2h]            │
│    Due: TODAY 5pm                       │
│    Blocking: Mary, Alex                 │
│    Best time: 9-11am (your peak focus)  │
│    📎 Context: From meeting yesterday   │
│                                         │
│ 2. 📧 Review budget proposal [30m]      │
│    Due: Tomorrow                        │
│    Needs: Finance data (requested)      │
│    Do: After lunch                      │
│                                         │
│ 3. 💬 1:1 with Sarah [45m]             │
│    Time: 3pm (auto-blocked)             │
│    Prep: Review her last update         │
│    Topics: Career development           │
│                                         │
│ ⚡ CAN DO IF TIME:                      │
│ • Update roadmap deck (1h)              │
│ • Review PR from Alex (30m)            │
│                                         │
│ 📅 MEETINGS TODAY:                      │
│ 10am: Team Standup (15m)               │
│ 3pm: 1:1 Sarah (45m)                   │
│ 4pm: Design Review (30m)               │
│                                         │
│ 🎯 GOAL: Complete items 1-2            │
│ Realistic: 4 hours focused work        │
└─────────────────────────────────────────┘

🔔 You'll get reminded at the right times
```

```plaintext
⚡ PERSONAL ANALYTICS

AI tracks (automatically):
- When you're most productive
- What tasks drain you
- Meeting fatigue patterns
- Focus time vs interrupt time
- Deep work capacity
- Optimal break timing

Weekly Report:

┌─────────────────────────────────────────┐
│ 📊 YOUR WEEK IN REVIEW                  │
│ Sep 25 - Oct 1, 2025                   │
├─────────────────────────────────────────┤
│                                         │
│ ⏱️ TIME BREAKDOWN:                      │
│ Meetings: ████████░░ 18h (45%)         │
│ Deep work: ██████░░░░ 12h (30%)        │
│ Email/comms: ████░░░░░░ 8h (20%)       │
│ Breaks: ██░░░░░░░░ 2h (5%)            │
│                                         │
│ 🎯 PRODUCTIVITY SCORE: 87/100          │
│ ↑ Up 12% from last week                │
│                                         │
│ ✅ COMPLETED: 23/28 tasks (82%)        │
│ 🔥 Streak: 12 days                     │
│                                         │
│ 💡 INSIGHTS:                            │
│ • Peak focus: 9-11am (protect this!)   │
│ • Meetings drain you (Thu afternoon)   │
│ • Best deep work: Wed morning          │
│ • Too many context switches (17/day)   │
│                                         │
│ 💪 IMPROVEMENTS:                        │
│ • Block 9-11am for deep work           │
│ • Batch meetings on Tue/Thu            │
│ • Limit Slack checks to 4x/day         │
│ • Take real lunch break (only 2/5 days)│
│                                         │
│ 🎉 WINS:                                │
│ • Shipped MVP feature ✅                │
│ • Great feedback from CEO              │
│ • Helped 3 team members                │
└─────────────────────────────────────────┘
```

```plaintext
💼 MEETING INTELLIGENCE

AI analiza cada meeting:
- Was it worth it?
- Could've been an email?
- Action items created
- Decisions made
- Your engagement level

Meeting Report:

┌─────────────────────────────────────────┐
│ 📊 MEETING ANALYSIS                     │
│ Product Planning - Oct 2                │
├─────────────────────────────────────────┤
│                                         │
│ ⏱️ Duration: 1h (scheduled 1h)         │
│ 👥 Attendees: 15                        │
│ 💰 Cost: ~$1,500 (hourly rates)        │
│                                         │
│ 📈 EFFECTIVENESS SCORE: 7.5/10          │
│                                         │
│ ✅ POSITIVE:                            │
│ • 3 key decisions made                  │
│ • 8 action items assigned               │
│ • Good participation (87%)              │
│ • Stayed on topic                       │
│                                         │
│ ⚠️ COULD IMPROVE:                       │
│ • Started 5 min late                    │
│ • 2 tangents (10 min lost)             │
│ • 3 people not needed (Sarah, Alex, Bo) │
│ • Could've been 45 min                  │
│                                         │
│ 💡 AI SUGGESTIONS:                      │
│ Next time:                              │
│ • Invite only: 12 people (-3)          │
│ • Send pre-read 24h before             │
│ • Use parking lot for tangents         │
│ • End with clear actions               │
│                                         │
│ 🎯 ROI: Good (worth the time)          │
└─────────────────────────────────────────┘
```

```plaintext
🔌 CONNECTED PRODUCTIVITY

Integra con TODO:

📧 Email:
- Gmail, Outlook
- Auto-categorize
- Draft responses
- Extract action items

📅 Calendar:
- Google, Outlook, Apple
- Smart scheduling
- Meeting prep
- Buffer time

💬 Communication:
- Slack, Teams, Discord
- Important messages
- @mentions tracking
- Thread summaries

📊 Project Management:
- Asana, Jira, Monday
- Auto-create tasks
- Status updates
- Dependency tracking

💾 Storage:
- Google Drive, Dropbox, OneDrive
- Index all documents
- Smart search
- Version tracking

🎥 Video:
- Zoom, Meet, Teams
- Auto-record
- Join meetings
- Transcribe

📝 Notes:
- Notion, Evernote, OneNote
- Sync bidirectional
- Smart linking
- Template library

🏢 CRM/Sales:
- Salesforce, HubSpot
- Meeting notes → CRM
- Contact enrichment
- Follow-up automation

Flow:
Meeting happens (Zoom)
    ↓
Auto-transcribed
    ↓
Summary created
    ↓
Tasks extracted → Asana
    ↓
Calendar updated
    ↓
Email sent to team
    ↓
Slack notification
    ↓
Knowledge base updated
    ↓
CRM contact enriched

ALL AUTOMATIC ✨
```

```plaintext
⚡ CUSTOM AUTOMATION

Examples:

WORKFLOW 1: Post-Meeting
Trigger: Meeting ends
Actions:
1. Transcribe & summarize (2 min)
2. Extract action items
3. Create tasks in Asana
4. Send summary email
5. Update project docs
6. Schedule follow-ups
7. Log in CRM

WORKFLOW 2: Weekly Review
Trigger: Friday 4pm
Actions:
1. Compile week summary
2. List accomplishments
3. Carry over incomplete tasks
4. Prep next week plan
5. Schedule important tasks
6. Send team update

WORKFLOW 3: 1:1 Prep
Trigger: 24h before 1:1
Actions:
1. Pull last 1:1 notes
2. Review action items status
3. Compile topics to discuss
4. Suggest agenda
5. Prepare talking points
6. Send calendar reminder

WORKFLOW 4: Daily Standup
Trigger: Every morning 9am
Actions:
1. Yesterday's accomplishments
2. Today's plan
3. Blockers identified
4. Post to Slack channel
5. Notify if help needed

Create ANY custom workflow:
"When X happens, do Y"
No-code automation builder
```

```plaintext
🗣️ VOICE COMMANDS

Completamente hands-free:

"Hey Latzu..."
├─ "What's my next meeting?"
├─ "Summarize today's standup"
├─ "Add task: Call John by Friday"
├─ "What did we decide about the logo?"
├─ "Show my top priorities"
├─ "Schedule focus time tomorrow"
├─ "Send summary to team"
└─ "What should I work on now?"

Durante meetings:
"Hey Latzu, bookmark this" → Marca momento
"Hey Latzu, action item for Mary" → Crea task
"Hey Latzu, question" → Marca para follow-up

Conduciendo:
"Hey Latzu, voice memo about..."
→ Transcribe, categoriza, agrega a knowledge base

Caminando:
"Hey Latzu, what did I miss?"
→ Resume todos los updates importantes
```

```plaintext
📱 MOBILE APP (iOS/Android)

Features:

🎤 Quick Capture:
- Voice memos (auto-transcribe)
- Photo notes (OCR)
- Quick tasks
- Scan documents

📊 Dashboard:
- Today's priorities
- Upcoming meetings
- Recent decisions
- Quick search

🔔 Smart Notifications:
- Task reminders (context-aware)
- Meeting prep (15 min before)
- Follow-up nudges
- Important updates only

⚡ Quick Actions:
- Check off tasks
- Snooze reminders
- Send quick updates
- View summaries

🌐 Offline Mode:
- Downloaded transcripts
- Cached notes
- Offline search
- Sync when online

Widget:
┌─────────────────────┐
│ 🎯 NEXT:            │
│ Tech spec (2h left) │
│                     │
│ 📅 SOON:            │
│ 3pm - 1:1 Sarah    │
│                     │
│ ✅ TODAY: 3/7      │
└─────────────────────┘
```

```plaintext
🔗 INTELLIGENT LINKING

AI encuentra conexiones que tú no ves:

Example:
You're in meeting about "Q4 Launch"
AI notices:
- Similar discussion in Aug meeting
- Related task assigned last week
- Budget doc mentions this
- John asked about this via email
- Competitor did similar thing (article you saved)

Sidebar appears:
┌─────────────────────────────────────────┐
│ 🔗 RELATED CONTENT                      │
├─────────────────────────────────────────┤
│                                         │
│ 📅 Previous Meeting (Aug 20)           │
│ "Initial discussion of Q4 plans"       │
│ → [View notes]                          │
│                                         │
│ 📧 Email Thread (Sep 15)               │
│ John: "Thoughts on Q4 timeline?"       │
│ → [Read thread]                         │
│                                         │
│ 📊 Budget Document (Sep 25)            │
│ "Q4 allocation: $50k approved"         │
│ → [Open doc]                            │
│                                         │
│ 📰 Article (Sep 30)                    │
│ "Competitor launches similar feature"  │
│ → [Read article]                        │
│                                         │
│ 💡 AI INSIGHT:                          │
│ "Timeline might be tight based on      │
│  previous project (took 6 weeks)"      │
└─────────────────────────────────────────┘

You now have FULL context instantly
```

```plaintext
💡 AI ASSISTANT PROACTIVELY HELPS

Morning briefing:
┌─────────────────────────────────────────┐
│ ☀️ GOOD MORNING BRIEF                   │
│ Oct 3, 2025 - 8:00 AM                  │
├─────────────────────────────────────────┤
│                                         │
│ 🎯 YOUR DAY:                            │
│ • 3 meetings (4h total)                │
│ • 4 hours deep work available          │
│ • 2 urgent tasks                        │
│                                         │
│ ⚠️ ATTENTION NEEDED:                    │
│ • Tech spec due TODAY 5pm              │
│   → You have 4h blocked (2-6pm)        │
│   → Draft is 60% done                  │
│   → Mary needs it for her meeting      │
│                                         │
│ • John's 1:1 tomorrow                  │
│   → No prep done yet                   │
│   → Suggested topics: [3 items]        │
│   → 15 min prep needed                 │
│                                         │
│ 💡 INSIGHTS:                            │
│ • Sarah mentioned "need help" in Slack │
│   → Might need to check in             │
│                                         │
│ • Budget meeting next week             │
│   → You haven't reviewed numbers       │
│   → Add 1h review time?                │
│                                         │
│ 📧 IMPORTANT EMAILS:                    │
│ • CEO update on Q4 (read)              │
│ • Mary needs approval (respond)        │
│                                         │
│ 🎉 WINS YESTERDAY:                      │
│ • Shipped feature (congrats!)          │
│ • Great meeting feedback               │
└─────────────────────────────────────────┘

🤖 "Ready to start your day?"
```

```plaintext
👔 EXECUTIVE MODE

Features:
- Meeting prep auto-generated
- Key decisions highlighted
- Team status at a glance
- Strategic insights
- Delegation tracking
- Network management

CEO Dashboard:
┌─────────────────────────────────────────┐
│ 📊 EXECUTIVE COMMAND CENTER             │
├─────────────────────────────────────────┤
│                                         │
│ 🎯 PRIORITIES THIS WEEK:                │
│ 1. Q4 Board Meeting (Thu)              │
│    Status: ⚠️ Needs prep (3h)          │
│    Materials: 80% ready                 │
│                                         │
│ 2. Close Series B ($10M)               │
│    Status: ✅ On track                  │
│    Next: Term sheet review (Mon)       │
│                                         │
│ 3. Hire VP Engineering                 │
│    Status: 🔍 3 candidates             │
│    Next: Final interviews (Tue)        │
│                                         │
│ 📈 COMPANY METRICS:                     │
│ Revenue: $2M (↑15% MoM)                │
│ Users: 50K (↑20% MoM)                  │
│ Churn: 2.1% (↓0.3%)                    │
│                                         │
│ 👥 TEAM PULSE:                          │
│ Morale: 8.2/10 (good)                  │
│ Concerns: 2 (review)                    │
│ Wins: 12 this week                     │
│                                         │
│ 💡 AI INSIGHTS:                         │
│ • Engineering team overworked          │
│   → Consider hiring 2 more             │
│ • Sales pipeline strong (close deals)  │
│ • Marketing ROI improved (double down) │
└─────────────────────────────────────────┘
```

```plaintext
💼 SALES MODE

Every customer call:
- Auto-recorded
- Transcribed
- Pain points extracted
- Buying signals detected
- Next steps identified
- CRM auto-updated

After call:
┌─────────────────────────────────────────┐
│ 📞 CALL SUMMARY                         │
│ Acme Corp - Demo Call                   │
│ Oct 3, 2025 | 45 min                   │
├─────────────────────────────────────────┤
│                                         │
│ 🎯 BUYING SIGNALS: ★★★★★ (Strong!)     │
│                                         │
│ 💰 DEAL SIZE: $50K/year                │
│ 📅 TIMELINE: Need by Nov 1             │
│ 👥 DECISION MAKERS: 3                  │
│    ├─ Sarah (Champion) ✅              │
│    ├─ Bob (CFO) - Needs ROI data       │
│    └─ Alice (CEO) - Not yet involved   │
│                                         │
│ ⚠️ CONCERNS RAISED:                     │
│ • Integration with Salesforce          │
│ • Data security (GDPR)                 │
│ • Onboarding timeline                  │
│                                         │
│ ✅ NEXT STEPS:                          │
│ 1. Send ROI calculator (do today)      │
│ 2. Schedule tech call with Bob (Fri)   │
│ 3. Prepare security docs               │
│ 4. Loop in Alice (champion to intro)   │
│                                         │
│ 💡 AI RECOMMENDATIONS:                  │
│ • Mention Case Study: Similar company  │
│ • Emphasize: Fast onboarding (concern) │
│ • Offer: Security audit report         │
│ • Timing: Follow up in 48h (optimal)   │
│                                         │
│ 🎭 COMPETITOR MENTIONED:                │
│ "We're also looking at Competitor X"   │
│ → Battle card prepared: [Link]         │
│                                         │
│ 📊 DEAL SCORE: 85/100                  │
│ Likelihood to close: High (75%)        │
└─────────────────────────────────────────┘

⚡ ALL info auto-added to Salesforce
📧 Draft follow-up email ready
📅 Next call auto-scheduled
```

```plaintext
🔬 RESEARCH MODE

Features:
- Lab meeting transcripts
- Experiment documentation
- Literature tracking
- Collaboration notes
- Grant writing support
- Publication prep

Research Dashboard:
┌─────────────────────────────────────────┐
│ 🧪 RESEARCH PROJECT: Cancer Treatment   │
├─────────────────────────────────────────┤
│                                         │
│ 📊 EXPERIMENTS:                         │
│ • Completed: 47                         │
│ • Ongoing: 3                            │
│ • Results promising: 12                 │
│                                         │
│ 📚 LITERATURE:                          │
│ • Papers reviewed: 234                  │
│ • Relevant: 67                          │
│ • Cited in notes: 45                    │
│ • New this week: 8 (AI filtered)       │
│                                         │
│ 💡 AI INSIGHTS:                         │
│ • New paper relevant to Exp #23        │
│ • Similar research at MIT (collaborate?)│
│ • Gap in literature (opportunity!)     │
│                                         │
│ ✍️ WRITING:                             │
│ • Draft paper: 75% complete            │
│ • Sections needed: Results, Discussion  │
│ • Deadline: Oct 30 (4 weeks)           │
│ • On track: Yes                         │
│                                         │
│ 🤝 COLLABORATIONS:                      │
│ • Dr. Smith (weekly sync)              │
│ • Lab meeting notes (all captured)     │
│ • Shared ideas: 23                      │
└─────────────────────────────────────────┘
```

```plaintext
💎 PERSONAL PRODUCTIVITY

ROI Calculation:
Cost: $15/month ($180/year)

Value delivered:
• 2 hours/week saved (meetings, organization)
  → 100 hours/year
  → At $50/hour = $5,000 value

• Better decisions (access to all context)
  → Avoid 1 major mistake/year = $10,000+

• Career advancement (more productive)
  → Worth $5,000-$50,000 raise

• Stress reduction (organized, on top)
  → Priceless

ROI: 27,000% minimum
```

```plaintext
🏢 TEAM PRODUCTIVITY

For 50-person team:
Cost: $15,000/year

Value:
• Meeting time saved: 10 hours/person/month
  → 6,000 hours/year
  → At $100/hour = $600,000

• Better knowledge sharing
  → Avoid duplicated work = $200,000

• Faster onboarding
  → 50% reduction = $100,000

• Better decisions
  → 1% revenue impact = $100,000+

Total value: $1M+/year
ROI: 6,600%

Payback period: < 1 week
```

```plaintext
✅ LAUNCH FEATURES:

1. Meeting Recorder
   - Zoom/Meet integration
   - Auto-transcription
   - Speaker identification

2. Smart Summaries
   - Key decisions
   - Action items
   - Important moments

3. Search
   - Search across meetings
   - Find by keyword
   - Time-stamped results

4. Task Extraction
   - Auto-create tasks
   - Assign to people
   - Due dates detected

5. Integrations
   - Calendar (Google/Outlook)
   - Tasks (Asana/Todoist)
   - Email (Gmail)

Target: 100 paying users
Price: $15/month
Revenue: $1,500/month
```

```plaintext
6. Knowledge Graph
   - Connect all info
   - Smart linking
   - Context sidebar

7. Personal Dashboard
   - Daily briefing
   - Priority inbox
   - Quick search

8. Mobile App
   - Voice capture
   - Quick tasks
   - On-the-go access
```

```plaintext
9. Proactive Insights
   - Morning briefing
   - Smart suggestions
   - Pattern detection

10. Workflows
    - Post-meeting automation
    - Weekly reviews
    - Custom triggers
```

---

**User**

rm$ git commit -m "init"
ruff.....................................................................Failed
- hook id: ruff
- exit code: 1

apps/api/routers/dynamic.py:138:14: UP007 Use `X | Y` for type annotations
packages/core/db/connection.py:18:10: UP007 Use `X | Y` for type annotations
packages/core/db/session.py:22:27: UP007 Use `X | Y` for type annotations
packages/core/db/session.py:50:17: UP007 Use `X | Y` for type annotations
packages/core/db/session.py:51:15: UP007 Use `X | Y` for type annotations
packages/core/db/session.py:77:17: UP007 Use `X | Y` for type annotations
packages/core/db/session.py:78:15: UP007 Use `X | Y` for type annotations
packages/core/db/session.py:98:15: UP007 Use `X | Y` for type annotations
packages/core/models/context.py:18:18: UP007 Use `X | Y` for type annotations
packages/core/models/context.py:19:15: UP007 Use `X | Y` for type annotations
packages/core/models/context.py:25:11: UP007 Use `X | Y` for type annotations
packages/core/models/context.py:26:11: UP007 Use `X | Y` for type annotations
packages/core/models/context.py:27:18: UP007 Use `X | Y` for type annotations
packages/core/models/context.py:28:15: UP007 Use `X | Y` for type annotations
packages/core/models/context.py:38:18: UP007 Use `X | Y` for type annotations
packages/core/models/context.py:39:15: UP007 Use `X | Y` for type annotations
packages/core/models/event.py:20:21: UP007 Use `X | Y` for type annotations
packages/core/models/event.py:21:15: UP007 Use `X | Y` for type annotations
packages/core/models/event.py:35:15: UP007 Use `X | Y` for type annotations
packages/core/models/person.py:17:12: UP007 Use `X | Y` for type annotations
packages/core/models/person.py:18:12: UP007 Use `X | Y` for type annotations
packages/core/models/person.py:19:15: UP007 Use `X | Y` for type annotations
packages/core/models/person.py:25:11: UP007 Use `X | Y` for type annotations
packages/core/models/person.py:26:12: UP007 Use `X | Y` for type annotations
packages/core/models/person.py:27:12: UP007 Use `X | Y` for type annotations
packages/core/models/person.py:28:15: UP007 Use `X | Y` for type annotations
packages/core/models/person.py:37:12: UP007 Use `X | Y` for type annotations
packages/core/models/person.py:38:12: UP007 Use `X | Y` for type annotations
packages/core/models/person.py:39:15: UP007 Use `X | Y` for type annotations
packages/core/services/dynamic_entity.py:6:1: UP035 `typing.List` is deprecated, use `list` instead
packages/core/services/dynamic_entity.py:33:23: UP007 Use `X | Y` for type annotations
packages/core/services/dynamic_entity.py:122:23: UP007 Use `X | Y` for type annotations
packages/core/services/dynamic_entity.py:123:10: UP007 Use `X | Y` for type annotations
packages/core/services/dynamic_entity.py:173:18: UP007 Use `X | Y` for type annotations
packages/core/services/dynamic_entity.py:174:18: UP007 Use `X | Y` for type annotations
packages/core/services/dynamic_entity.py:177:9: ARG002 Unused method argument: `user_context`
packages/core/services/dynamic_entity.py:177:23: UP007 Use `X | Y` for type annotations
packages/core/services/dynamic_entity.py:244:23: UP007 Use `X | Y` for type annotations
packages/core/services/dynamic_entity.py:313:23: UP007 Use `X | Y` for type annotations
packages/core/services/dynamic_entity.py:370:20: UP006 Use `list` instead of `List` for type annotation
packages/core/services/dynamic_entity.py:417:32: UP038 Use `X | Y` in `isinstance` call instead of `(X, Y)`
packages/core/services/dynamic_entity.py:421:31: UP038 Use `X | Y` in `isinstance` call instead of `(X, Y)`
packages/core/services/dynamic_entity.py:427:88: UP006 Use `list` instead of `List` for type annotation
packages/core/services/dynamic_entity.py:450:12: UP038 Use `X | Y` in `isinstance` call instead of `(X, Y)`
packages/core/services/events.py:76:16: UP007 Use `X | Y` for type annotations
packages/core/services/events.py:77:18: UP007 Use `X | Y` for type annotations
packages/core/services/events.py:78:17: UP007 Use `X | Y` for type annotations
packages/core/services/links.py:22:15: UP007 Use `X | Y` for type annotations
packages/core/services/links.py:23:21: UP007 Use `X | Y` for type annotations
packages/core/services/links.py:116:21: UP007 Use `X | Y` for type annotations
packages/core/services/links.py:219:11: UP007 Use `X | Y` for type annotations
packages/core/services/meta_schema.py:19:70: UP007 Use `X | Y` for type annotations
packages/core/services/policies.py:163:12: UP038 Use `X | Y` in `isinstance` call instead of `(X, Y)`
packages/core/services/policies.py:220:16: UP038 Use `X | Y` in `isinstance` call instead of `(X, Y)`
packages/core/services/policies.py:221:13: SIM105 Use `contextlib.suppress(ValueError, TypeError)` instead of `try`-`except`-`pass`
packages/core/services/policies.py:225:16: UP038 Use `X | Y` in `isinstance` call instead of `(X, Y)`
packages/core/services/policies.py:226:13: SIM105 Use `contextlib.suppress(ValueError, TypeError)` instead of `try`-`except`-`pass`
packages/core/services/policies.py:236:16: UP038 Use `X | Y` in `isinstance` call instead of `(X, Y)`
packages/core/services/policies.py:237:13: SIM105 Use `contextlib.suppress(ValueError, TypeError)` instead of `try`-`except`-`pass`
packages/core/services/policies.py:241:16: UP038 Use `X | Y` in `isinstance` call instead of `(X, Y)`
packages/core/services/policies.py:242:13: SIM105 Use `contextlib.suppress(ValueError, TypeError)` instead of `try`-`except`-`pass`
packages/core/services/policies.py:252:16: UP038 Use `X | Y` in `isinstance` call instead of `(X, Y)`
packages/core/services/policies.py:253:13: SIM105 Use `contextlib.suppress(ValueError, TypeError)` instead of `try`-`except`-`pass`
packages/core/services/policies.py:257:16: UP038 Use `X | Y` in `isinstance` call instead of `(X, Y)`
packages/core/services/policies.py:258:13: SIM105 Use `contextlib.suppress(ValueError, TypeError)` instead of `try`-`except`-`pass`
packages/core/services/policies.py:268:16: UP038 Use `X | Y` in `isinstance` call instead of `(X, Y)`
packages/core/services/policies.py:269:13: SIM105 Use `contextlib.suppress(ValueError, TypeError)` instead of `try`-`except`-`pass`
packages/core/services/policies.py:273:16: UP038 Use `X | Y` in `isinstance` call instead of `(X, Y)`
packages/core/services/policies.py:274:13: SIM105 Use `contextlib.suppress(ValueError, TypeError)` instead of `try`-`except`-`pass`
packages/core/services/policies.py:284:12: UP038 Use `X | Y` in `isinstance` call instead of `(X, Y)`
packages/core/services/policies.py:352:37: UP007 Use `X | Y` for type annotations
packages/core/services/upsert.py:22:18: UP007 Use `X | Y` for type annotations
packages/core/services/upsert.py:23:21: UP007 Use `X | Y` for type annotations
packages/core/services/upsert.py:123:18: UP007 Use `X | Y` for type annotations
packages/core/services/upsert.py:124:21: UP007 Use `X | Y` for type annotations
packages/core/services/upsert.py:225:18: UP007 Use `X | Y` for type annotations
packages/core/services/upsert.py:226:15: UP007 Use `X | Y` for type annotations
scripts/checks.py:195:13: F841 Local variable `all_passed` is assigned to but never used
tests/integration/test_core_entities_integration.py:272:14: B017 `pytest.raises(Exception)` should be considered evil
tests/integration/test_core_entities_integration.py:289:14: B017 `pytest.raises(Exception)` should be considered evil
tests/integration/test_core_entities_integration.py:306:14: B017 `pytest.raises(Exception)` should be considered evil
tests/integration/test_core_entities_integration.py:328:14: B017 `pytest.raises(Exception)` should be considered evil
tests/integration/test_links_and_events.py:62:9: F841 Local variable `link1` is assigned to but never used
Found 83 errors.
No fixes available (75 hidden fixes can be enabled with the `--unsafe-fixes` option).

ruff-format..............................................................Passed
black....................................................................Passed
mypy.....................................................................Failed
- hook id: mypy
- exit code: 2

apps/api/routers/dynamic.py: error: Source file found twice under different module names: "latzu_platform.apps.api.routers.dynamic" and "apps.api.routers.dynamic"
apps/api/routers/dynamic.py: note: See https://mypy.readthedocs.io/en/stable/running_mypy.html#mapping-file-paths-to-modules for more info
apps/api/routers/dynamic.py: note: Common resolutions include: a) adding `__init__.py` somewhere, b) using `--explicit-package-bases` or adjusting MYPYPATH
Found 1 error in 1 file (errors prevented further checking)

trim trailing whitespace.................................................Passed
fix end of files.........................................................Passed
check yaml...............................................................Passed
check for added large files..............................................Passed
check json...........................................(no files to check)Skipped
check toml...............................................................Passed
check for merge conflicts................................................Passed
detect private key.......................................................Passed
bandit...................................................................Failed
- hook id: bandit
- exit code: 1

[main]  INFO    profile include tests: None
[main]  INFO    profile exclude tests: None
[main]  INFO    cli include tests: None
[main]  INFO    cli exclude tests: None
[main]  INFO    running on Python 3.12.3
[node_visitor]  WARNING Unable to find qualified name for module: __init__.py
Run started:2025-10-03 03:59:40.460948

Test results:
>> Issue: [B105:hardcoded_password_string] Possible hardcoded password: '('
   Severity: Low   Confidence: Medium
   CWE: CWE-259 (https://cwe.mitre.org/data/definitions/259.html)
   More Info: https://bandit.readthedocs.io/en/0.0.0/plugins/b105_hardcoded_password_string.html
   Location: packages/core/services/policies.py:93:16
92          # Handle parentheses
93          if token == "(":
94              node, pos = parse_expression(tokens, pos + 1)

--------------------------------------------------
>> Issue: [B104:hardcoded_bind_all_interfaces] Possible binding to all interfaces.
   Severity: Medium   Confidence: Medium
   CWE: CWE-605 (https://cwe.mitre.org/data/definitions/605.html)
   More Info: https://bandit.readthedocs.io/en/0.0.0/plugins/b104_hardcoded_bind_all_interfaces.html
   Location: packages/shared/config/settings.py:50:20
49          # API Configuration (E2 - FastAPI)
50          api_host: str = "0.0.0.0"
51          api_port: int = 8000

--------------------------------------------------

Code scanned:
        Total lines of code: 3278
        Total lines skipped (#nosec): 0

Run metrics:
        Total issues (by severity):
                Undefined: 0
                Low: 1
                Medium: 1
                High: 0
        Total issues (by confidence):
                Undefined: 0
                Low: 0
                Medium: 2
                High: 0
Files skipped (0):

how to ignore this for now

---

**Cursor**

Veo que tienes varios errores de linting bloqueando tu commit. Tienes 3 opciones:

## 🚀 Opción 1: Commit sin verificación (Rápido)

```bash
git commit -m "init" --no-verify
```

Esto saltará los pre-commit hooks temporalmente.

---

## 🔧 Opción 2: Auto-fix con Ruff (Recomendado - 30 segundos)

La mayoría de los errores son auto-arreglables:

```shellscript
git commit -m "init" --no-verify
```

¡Excelente! Ruff arregló **89 de 97 errores** automáticamente. Quedan solo 8 errores menores. Déjame arreglarlos rápidamente:

```python
"""
Dynamic Entity Service - CRUD genérico basado en meta-modelo
"""

import json
from typing import Any
from uuid import uuid4

from packages.core.db import get_session
from packages.core.db.exceptions import PermissionDeniedError, ValidationError
from packages.core.services.meta_schema import get_meta_schema_service
from packages.core.services.policies import evaluate_policy
from packages.shared.logging import get_logger
from packages.shared.utils.datetime import now_utc

log = get_logger(__name__)


class DynamicEntityService:
    """
    Servicio CRUD completamente genérico.
    Funciona para CUALQUIER entidad definida en el meta-modelo.
    """

    def __init__(self):
        self.meta_schema = get_meta_schema_service()

    def create(
        self,
        tenant_key: str,
        entity_key: str,
        data: dict[str, Any],
        user_context: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Crea una entidad de forma dinámica.

        Args:
            tenant_key: Tenant identifier
            entity_key: Entity type (ej: 'assignment', 'student')
            data: Datos de la entidad
            user_context: Contexto del usuario (para permisos)

        Returns:
            Dict con la entidad creada

        Example:
            entity = dynamic.create(
                'edu_demo',
                'assignment',
                {
                    'title': 'Homework 1',
                    'description': 'Chapter 3 problems',
                    'dueDate': '2025-10-15T23:59:59Z',
                    'maxScore': 100
                },
                user_context={'role': 'teacher', 'user_key': 'prof_001'}
            )
        """
        # 1. Leer schema
        schema = self.meta_schema.get_entity_schema(tenant_key, entity_key)
        if not schema:
            raise ValidationError(f"Entity type '{entity_key}' not defined")

        # 2. Verificar permisos
        self._check_permissions(schema, "create", user_context or {}, data)

        # 3. Validar datos
        validated_data = self._validate_data(data, schema["properties"])

        # 4. Preservar key si viene en data original, o generar uno nuevo
        if "key" in data:
            validated_data["key"] = data["key"]
        elif "key" not in validated_data:
            validated_data["key"] = str(uuid4())

        # 5. Construir y ejecutar Cypher
        entity_label = schema["entity"]["label"]

        cypher = f"""
        CREATE (n:{entity_label})
        SET n.tenantKey = $tenantKey,
            n.key = $key,
            n.createdAt = $createdAt,
            n.updatedAt = $updatedAt
        """

        # Agregar propiedades dinámicamente
        params = {
            "tenantKey": tenant_key,
            "key": validated_data["key"],
            "createdAt": now_utc(),
            "updatedAt": now_utc(),
        }

        for prop_key, prop_value in validated_data.items():
            if prop_key != "key":
                cypher += f",\n            n.{prop_key} = ${prop_key}"
                params[prop_key] = prop_value

        cypher += "\nRETURN n"

        with get_session() as session:
            result = session.run(cypher, **params)
            record = result.single()
            created = dict(record["n"])

        log.info(
            "entity_created",
            tenant_key=tenant_key,
            entity_key=entity_key,
            key=created["key"],
        )

        return created

    def get(
        self,
        tenant_key: str,
        entity_key: str,
        key: str,
        user_context: dict[str, Any] | None = None,
    ) -> dict[str, Any] | None:
        """
        Obtiene una entidad por su key.

        Args:
            tenant_key: Tenant identifier
            entity_key: Entity type
            key: Entity key
            user_context: User context for permissions

        Returns:
            Dict con la entidad o None
        """
        # Leer schema
        schema = self.meta_schema.get_entity_schema(tenant_key, entity_key)
        if not schema:
            raise ValidationError(f"Entity type '{entity_key}' not defined")

        entity_label = schema["entity"]["label"]

        cypher = f"""
        MATCH (n:{entity_label} {{tenantKey: $tenantKey, key: $key}})
        RETURN n
        """

        with get_session() as session:
            result = session.run(cypher, tenantKey=tenant_key, key=key)
            record = result.single()

            if not record:
                return None

            entity = dict(record["n"])

        # Verificar permisos de lectura
        self._check_permissions(schema, "read", user_context or {}, entity)

        log.debug(
            "entity_retrieved",
            tenant_key=tenant_key,
            entity_key=entity_key,
            key=key,
        )

        return entity

    def list(
        self,
        tenant_key: str,
        entity_key: str,
        filters: dict[str, Any] | None = None,
        sort_by: str | None = None,
        limit: int = 100,
        offset: int = 0,
        user_context: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        """
        Lista entidades con filtros dinámicos.

        Args:
            tenant_key: Tenant identifier
            entity_key: Entity type
            filters: Filtros dinámicos (ej: {'status': 'active'})
            sort_by: Campo para ordenar
            limit: Límite de resultados
            offset: Offset para paginación
            user_context: User context

        Returns:
            Lista de entidades
        """
        # Leer schema
        schema = self.meta_schema.get_entity_schema(tenant_key, entity_key)
        if not schema:
            raise ValidationError(f"Entity type '{entity_key}' not defined")

        entity_label = schema["entity"]["label"]

        # Construir WHERE dinámicamente
        where_clauses = ["n.tenantKey = $tenantKey"]
        params = {"tenantKey": tenant_key, "limit": limit, "offset": offset}

        if filters:
            for key, value in filters.items():
                where_clauses.append(f"n.{key} = ${key}")
                params[key] = value

        # Determinar ORDER BY
        if not sort_by:
            # Usar default del schema si existe
            list_view = schema["entity"].get("listView", {})
            sort_by = list_view.get("defaultSort", "createdAt")

        cypher = f"""
        MATCH (n:{entity_label})
        WHERE {' AND '.join(where_clauses)}
        RETURN n
        ORDER BY n.{sort_by} DESC
        SKIP $offset
        LIMIT $limit
        """

        with get_session() as session:
            result = session.run(cypher, **params)
            entities = [dict(record["n"]) for record in result]

        log.debug(
            "entities_listed",
            tenant_key=tenant_key,
            entity_key=entity_key,
            count=len(entities),
        )

        return entities

    def update(
        self,
        tenant_key: str,
        entity_key: str,
        key: str,
        data: dict[str, Any],
        user_context: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Actualiza una entidad.

        Args:
            tenant_key: Tenant identifier
            entity_key: Entity type
            key: Entity key
            data: Datos a actualizar
            user_context: User context

        Returns:
            Entidad actualizada
        """
        # Leer schema
        schema = self.meta_schema.get_entity_schema(tenant_key, entity_key)
        if not schema:
            raise ValidationError(f"Entity type '{entity_key}' not defined")

        # Verificar que existe
        existing = self.get(tenant_key, entity_key, key, user_context)
        if not existing:
            raise ValidationError(f"Entity '{key}' not found")

        # Verificar permisos
        self._check_permissions(schema, "update", user_context or {}, existing)

        # Validar datos
        validated_data = self._validate_data(data, schema["properties"], is_update=True)

        # Construir SET dinámicamente
        entity_label = schema["entity"]["label"]
        set_clauses = ["n.updatedAt = $updatedAt"]
        params = {
            "tenantKey": tenant_key,
            "key": key,
            "updatedAt": now_utc(),
        }

        for prop_key, prop_value in validated_data.items():
            set_clauses.append(f"n.{prop_key} = ${prop_key}")
            params[prop_key] = prop_value

        cypher = f"""
        MATCH (n:{entity_label} {{tenantKey: $tenantKey, key: $key}})
        SET {', '.join(set_clauses)}
        RETURN n
        """

        with get_session() as session:
            result = session.run(cypher, **params)
            record = result.single()
            updated = dict(record["n"])

        log.info(
            "entity_updated",
            tenant_key=tenant_key,
            entity_key=entity_key,
            key=key,
        )

        return updated

    def delete(
        self,
        tenant_key: str,
        entity_key: str,
        key: str,
        user_context: dict[str, Any] | None = None,
    ) -> bool:
        """
        Elimina una entidad.

        Args:
            tenant_key: Tenant identifier
            entity_key: Entity type
            key: Entity key
            user_context: User context

        Returns:
            True si se eliminó, False si no existía
        """
        # Leer schema
        schema = self.meta_schema.get_entity_schema(tenant_key, entity_key)
        if not schema:
            raise ValidationError(f"Entity type '{entity_key}' not defined")

        # Verificar que existe
        existing = self.get(tenant_key, entity_key, key, user_context)
        if not existing:
            return False

        # Verificar permisos
        self._check_permissions(schema, "delete", user_context or {}, existing)

        entity_label = schema["entity"]["label"]

        cypher = f"""
        MATCH (n:{entity_label} {{tenantKey: $tenantKey, key: $key}})
        DETACH DELETE n
        RETURN count(n) as deleted
        """

        with get_session() as session:
            result = session.run(cypher, tenantKey=tenant_key, key=key)
            record = result.single()
            deleted = record["deleted"] > 0

        if deleted:
            log.info(
                "entity_deleted",
                tenant_key=tenant_key,
                entity_key=entity_key,
                key=key,
            )

        return deleted

    # ========================================================================
    # PRIVATE METHODS - Validación y Permisos
    # ========================================================================

    def _validate_data(
        self,
        data: dict[str, Any],
        prop_defs: List[dict[str, Any]],
        is_update: bool = False,
    ) -> dict[str, Any]:
        """Valida datos contra PropDef."""
        validated = {}
        errors = []

        for prop_def in prop_defs:
            key = prop_def["key"]
            value = data.get(key)

            # Check required (solo en create, no en update)
            if not is_update and prop_def.get("required") and value is None:
                errors.append(f"'{key}' is required")
                continue

            # Si no viene el valor en update, skip
            if value is None:
                continue

            # Validate type
            expected_type = prop_def["type"]
            if not self._check_type(value, expected_type):
                errors.append(f"'{key}' must be of type {expected_type}")
                continue

            # Apply validations
            validations = prop_def.get("validations")
            if validations:
                if isinstance(validations, str):
                    validations = json.loads(validations)

                val_errors = self._apply_validations(key, value, validations)
                errors.extend(val_errors)

            validated[key] = value

        if errors:
            raise ValidationError(", ".join(errors))

        return validated

    def _check_type(self, value: Any, expected_type: str) -> bool:
        """Verifica el tipo de un valor."""
        type_checks = {
            "string": lambda v: isinstance(v, str),
            "integer": lambda v: isinstance(v, int),
            "float": lambda v: isinstance(v, int | float),
            "boolean": lambda v: isinstance(v, bool),
            "date": lambda v: isinstance(v, str),  # Simplified
            "datetime": lambda v: isinstance(v, str),  # Simplified
            "json": lambda v: isinstance(v, dict | list),
        }

        checker = type_checks.get(expected_type)
        return checker(value) if checker else True

    def _apply_validations(self, key: str, value: Any, validations: dict[str, Any]) -> List[str]:
        """Aplica validaciones de un PropDef."""
        errors = []

        # Enum validation (works for any type)
        if "enum" in validations:
            allowed_values = validations["enum"]
            if value not in allowed_values:
                errors.append(f"'{key}' must be one of: {', '.join(map(str, allowed_values))}")

        # String validations
        if isinstance(value, str):
            if "minLength" in validations and len(value) < validations["minLength"]:
                errors.append(f"'{key}' must be at least {validations['minLength']} characters")
            if "maxLength" in validations and len(value) > validations["maxLength"]:
                errors.append(f"'{key}' must be at most {validations['maxLength']} characters")
            if "pattern" in validations:
                import re

                if not re.match(validations["pattern"], value):
                    errors.append(f"'{key}' format is invalid")

        # Number validations
        if isinstance(value, int | float):
            if "min" in validations and value < validations["min"]:
                errors.append(f"'{key}' must be at least {validations['min']}")
            if "max" in validations and value > validations["max"]:
                errors.append(f"'{key}' must be at most {validations['max']}")

        return errors

    def _check_permissions(
        self,
        schema: dict[str, Any],
        action: str,
        user_context: dict[str, Any],
        entity_data: dict[str, Any],
    ):
        """Verifica permisos usando Policy nodes."""

        # 1. Check permissions básicas del EntityDef
        permissions = schema["entity"].get("permissions", {})
        if isinstance(permissions, str):
            permissions = json.loads(permissions)

        allowed_roles = permissions.get(action, [])

        user_role = user_context.get("role")
        if allowed_roles and user_role not in allowed_roles:
            log.warning(
                "permission_denied",
                action=action,
                user_role=user_role,
                allowed_roles=allowed_roles,
            )
            raise PermissionDeniedError(f"Role '{user_role}' cannot {action} this entity")

        # 2. Check Policy nodes avanzadas
        policies = schema.get("policies", [])
        for policy in policies:
            if policy.get("action") == action or policy.get("scope") == "entity":
                expression = policy.get("expression")
                if expression:
                    # Preparar contexto para evaluación
                    context = {
                        "user": user_context,
                        "entity": entity_data,
                        "role": user_role,
                    }

                    # Evaluar política
                    allowed = evaluate_policy(expression, context)
                    if not allowed:
                        error_msg = policy.get("errorMessage", "Access denied by policy")
                        raise PermissionDeniedError(error_msg)


# Singleton instance
_dynamic_entity_service = None


def get_dynamic_entity_service() -> DynamicEntityService:
    """Get singleton instance of DynamicEntityService."""
    global _dynamic_entity_service
    if _dynamic_entity_service is None:
        _dynamic_entity_service = DynamicEntityService()
    return _dynamic_entity_service

```

```python
"""
Dynamic Entity Service - CRUD genérico basado en meta-modelo
"""

import json
from typing import Any
from uuid import uuid4

from packages.core.db import get_session
from packages.core.db.exceptions import PermissionDeniedError, ValidationError
from packages.core.services.meta_schema import get_meta_schema_service
from packages.core.services.policies import evaluate_policy
from packages.shared.logging import get_logger
from packages.shared.utils.datetime import now_utc

log = get_logger(__name__)


class DynamicEntityService:
    """
    Servicio CRUD completamente genérico.
    Funciona para CUALQUIER entidad definida en el meta-modelo.
    """

    def __init__(self):
        self.meta_schema = get_meta_schema_service()

    def create(
        self,
        tenant_key: str,
        entity_key: str,
        data: dict[str, Any],
        user_context: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Crea una entidad de forma dinámica.

        Args:
            tenant_key: Tenant identifier
            entity_key: Entity type (ej: 'assignment', 'student')
            data: Datos de la entidad
            user_context: Contexto del usuario (para permisos)

        Returns:
            Dict con la entidad creada

        Example:
            entity = dynamic.create(
                'edu_demo',
                'assignment',
                {
                    'title': 'Homework 1',
                    'description': 'Chapter 3 problems',
                    'dueDate': '2025-10-15T23:59:59Z',
                    'maxScore': 100
                },
                user_context={'role': 'teacher', 'user_key': 'prof_001'}
            )
        """
        # 1. Leer schema
        schema = self.meta_schema.get_entity_schema(tenant_key, entity_key)
        if not schema:
            raise ValidationError(f"Entity type '{entity_key}' not defined")

        # 2. Verificar permisos
        self._check_permissions(schema, "create", user_context or {}, data)

        # 3. Validar datos
        validated_data = self._validate_data(data, schema["properties"])

        # 4. Preservar key si viene en data original, o generar uno nuevo
        if "key" in data:
            validated_data["key"] = data["key"]
        elif "key" not in validated_data:
            validated_data["key"] = str(uuid4())

        # 5. Construir y ejecutar Cypher
        entity_label = schema["entity"]["label"]

        cypher = f"""
        CREATE (n:{entity_label})
        SET n.tenantKey = $tenantKey,
            n.key = $key,
            n.createdAt = $createdAt,
            n.updatedAt = $updatedAt
        """

        # Agregar propiedades dinámicamente
        params = {
            "tenantKey": tenant_key,
            "key": validated_data["key"],
            "createdAt": now_utc(),
            "updatedAt": now_utc(),
        }

        for prop_key, prop_value in validated_data.items():
            if prop_key != "key":
                cypher += f",\n            n.{prop_key} = ${prop_key}"
                params[prop_key] = prop_value

        cypher += "\nRETURN n"

        with get_session() as session:
            result = session.run(cypher, **params)
            record = result.single()
            created = dict(record["n"])

        log.info(
            "entity_created",
            tenant_key=tenant_key,
            entity_key=entity_key,
            key=created["key"],
        )

        return created

    def get(
        self,
        tenant_key: str,
        entity_key: str,
        key: str,
        user_context: dict[str, Any] | None = None,
    ) -> dict[str, Any] | None:
        """
        Obtiene una entidad por su key.

        Args:
            tenant_key: Tenant identifier
            entity_key: Entity type
            key: Entity key
            user_context: User context for permissions

        Returns:
            Dict con la entidad o None
        """
        # Leer schema
        schema = self.meta_schema.get_entity_schema(tenant_key, entity_key)
        if not schema:
            raise ValidationError(f"Entity type '{entity_key}' not defined")

        entity_label = schema["entity"]["label"]

        cypher = f"""
        MATCH (n:{entity_label} {{tenantKey: $tenantKey, key: $key}})
        RETURN n
        """

        with get_session() as session:
            result = session.run(cypher, tenantKey=tenant_key, key=key)
            record = result.single()

            if not record:
                return None

            entity = dict(record["n"])

        # Verificar permisos de lectura
        self._check_permissions(schema, "read", user_context or {}, entity)

        log.debug(
            "entity_retrieved",
            tenant_key=tenant_key,
            entity_key=entity_key,
            key=key,
        )

        return entity

    def list(
        self,
        tenant_key: str,
        entity_key: str,
        filters: dict[str, Any] | None = None,
        sort_by: str | None = None,
        limit: int = 100,
        offset: int = 0,
        user_context: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        """
        Lista entidades con filtros dinámicos.

        Args:
            tenant_key: Tenant identifier
            entity_key: Entity type
            filters: Filtros dinámicos (ej: {'status': 'active'})
            sort_by: Campo para ordenar
            limit: Límite de resultados
            offset: Offset para paginación
            user_context: User context

        Returns:
            Lista de entidades
        """
        # Leer schema
        schema = self.meta_schema.get_entity_schema(tenant_key, entity_key)
        if not schema:
            raise ValidationError(f"Entity type '{entity_key}' not defined")

        entity_label = schema["entity"]["label"]

        # Construir WHERE dinámicamente
        where_clauses = ["n.tenantKey = $tenantKey"]
        params = {"tenantKey": tenant_key, "limit": limit, "offset": offset}

        if filters:
            for key, value in filters.items():
                where_clauses.append(f"n.{key} = ${key}")
                params[key] = value

        # Determinar ORDER BY
        if not sort_by:
            # Usar default del schema si existe
            list_view = schema["entity"].get("listView", {})
            sort_by = list_view.get("defaultSort", "createdAt")

        cypher = f"""
        MATCH (n:{entity_label})
        WHERE {' AND '.join(where_clauses)}
        RETURN n
        ORDER BY n.{sort_by} DESC
        SKIP $offset
        LIMIT $limit
        """

        with get_session() as session:
            result = session.run(cypher, **params)
            entities = [dict(record["n"]) for record in result]

        log.debug(
            "entities_listed",
            tenant_key=tenant_key,
            entity_key=entity_key,
            count=len(entities),
        )

        return entities

    def update(
        self,
        tenant_key: str,
        entity_key: str,
        key: str,
        data: dict[str, Any],
        user_context: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Actualiza una entidad.

        Args:
            tenant_key: Tenant identifier
            entity_key: Entity type
            key: Entity key
            data: Datos a actualizar
            user_context: User context

        Returns:
            Entidad actualizada
        """
        # Leer schema
        schema = self.meta_schema.get_entity_schema(tenant_key, entity_key)
        if not schema:
            raise ValidationError(f"Entity type '{entity_key}' not defined")

        # Verificar que existe
        existing = self.get(tenant_key, entity_key, key, user_context)
        if not existing:
            raise ValidationError(f"Entity '{key}' not found")

        # Verificar permisos
        self._check_permissions(schema, "update", user_context or {}, existing)

        # Validar datos
        validated_data = self._validate_data(data, schema["properties"], is_update=True)

        # Construir SET dinámicamente
        entity_label = schema["entity"]["label"]
        set_clauses = ["n.updatedAt = $updatedAt"]
        params = {
            "tenantKey": tenant_key,
            "key": key,
            "updatedAt": now_utc(),
        }

        for prop_key, prop_value in validated_data.items():
            set_clauses.append(f"n.{prop_key} = ${prop_key}")
            params[prop_key] = prop_value

        cypher = f"""
        MATCH (n:{entity_label} {{tenantKey: $tenantKey, key: $key}})
        SET {', '.join(set_clauses)}
        RETURN n
        """

        with get_session() as session:
            result = session.run(cypher, **params)
            record = result.single()
            updated = dict(record["n"])

        log.info(
            "entity_updated",
            tenant_key=tenant_key,
            entity_key=entity_key,
            key=key,
        )

        return updated

    def delete(
        self,
        tenant_key: str,
        entity_key: str,
        key: str,
        user_context: dict[str, Any] | None = None,
    ) -> bool:
        """
        Elimina una entidad.

        Args:
            tenant_key: Tenant identifier
            entity_key: Entity type
            key: Entity key
            user_context: User context

        Returns:
            True si se eliminó, False si no existía
        """
        # Leer schema
        schema = self.meta_schema.get_entity_schema(tenant_key, entity_key)
        if not schema:
            raise ValidationError(f"Entity type '{entity_key}' not defined")

        # Verificar que existe
        existing = self.get(tenant_key, entity_key, key, user_context)
        if not existing:
            return False

        # Verificar permisos
        self._check_permissions(schema, "delete", user_context or {}, existing)

        entity_label = schema["entity"]["label"]

        cypher = f"""
        MATCH (n:{entity_label} {{tenantKey: $tenantKey, key: $key}})
        DETACH DELETE n
        RETURN count(n) as deleted
        """

        with get_session() as session:
            result = session.run(cypher, tenantKey=tenant_key, key=key)
            record = result.single()
            deleted = record["deleted"] > 0

        if deleted:
            log.info(
                "entity_deleted",
                tenant_key=tenant_key,
                entity_key=entity_key,
                key=key,
            )

        return deleted

    # ========================================================================
    # PRIVATE METHODS - Validación y Permisos
    # ========================================================================

    def _validate_data(
        self,
        data: dict[str, Any],
        prop_defs: list[dict[str, Any]],
        is_update: bool = False,
    ) -> dict[str, Any]:
        """Valida datos contra PropDef."""
        validated = {}
        errors = []

        for prop_def in prop_defs:
            key = prop_def["key"]
            value = data.get(key)

            # Check required (solo en create, no en update)
            if not is_update and prop_def.get("required") and value is None:
                errors.append(f"'{key}' is required")
                continue

            # Si no viene el valor en update, skip
            if value is None:
                continue

            # Validate type
            expected_type = prop_def["type"]
            if not self._check_type(value, expected_type):
                errors.append(f"'{key}' must be of type {expected_type}")
                continue

            # Apply validations
            validations = prop_def.get("validations")
            if validations:
                if isinstance(validations, str):
                    validations = json.loads(validations)

                val_errors = self._apply_validations(key, value, validations)
                errors.extend(val_errors)

            validated[key] = value

        if errors:
            raise ValidationError(", ".join(errors))

        return validated

    def _check_type(self, value: Any, expected_type: str) -> bool:
        """Verifica el tipo de un valor."""
        type_checks = {
            "string": lambda v: isinstance(v, str),
            "integer": lambda v: isinstance(v, int),
            "float": lambda v: isinstance(v, int | float),
            "boolean": lambda v: isinstance(v, bool),
            "date": lambda v: isinstance(v, str),  # Simplified
            "datetime": lambda v: isinstance(v, str),  # Simplified
            "json": lambda v: isinstance(v, dict | list),
        }

        checker = type_checks.get(expected_type)
        return checker(value) if checker else True

    def _apply_validations(self, key: str, value: Any, validations: dict[str, Any]) -> List[str]:
        """Aplica validaciones de un PropDef."""
        errors = []

        # Enum validation (works for any type)
        if "enum" in validations:
            allowed_values = validations["enum"]
            if value not in allowed_values:
                errors.append(f"'{key}' must be one of: {', '.join(map(str, allowed_values))}")

        # String validations
        if isinstance(value, str):
            if "minLength" in validations and len(value) < validations["minLength"]:
                errors.append(f"'{key}' must be at least {validations['minLength']} characters")
            if "maxLength" in validations and len(value) > validations["maxLength"]:
                errors.append(f"'{key}' must be at most {validations['maxLength']} characters")
            if "pattern" in validations:
                import re

                if not re.match(validations["pattern"], value):
                    errors.append(f"'{key}' format is invalid")

        # Number validations
        if isinstance(value, int | float):
            if "min" in validations and value < validations["min"]:
                errors.append(f"'{key}' must be at least {validations['min']}")
            if "max" in validations and value > validations["max"]:
                errors.append(f"'{key}' must be at most {validations['max']}")

        return errors

    def _check_permissions(
        self,
        schema: dict[str, Any],
        action: str,
        user_context: dict[str, Any],
        entity_data: dict[str, Any],
    ):
        """Verifica permisos usando Policy nodes."""

        # 1. Check permissions básicas del EntityDef
        permissions = schema["entity"].get("permissions", {})
        if isinstance(permissions, str):
            permissions = json.loads(permissions)

        allowed_roles = permissions.get(action, [])

        user_role = user_context.get("role")
        if allowed_roles and user_role not in allowed_roles:
            log.warning(
                "permission_denied",
                action=action,
                user_role=user_role,
                allowed_roles=allowed_roles,
            )
            raise PermissionDeniedError(f"Role '{user_role}' cannot {action} this entity")

        # 2. Check Policy nodes avanzadas
        policies = schema.get("policies", [])
        for policy in policies:
            if policy.get("action") == action or policy.get("scope") == "entity":
                expression = policy.get("expression")
                if expression:
                    # Preparar contexto para evaluación
                    context = {
                        "user": user_context,
                        "entity": entity_data,
                        "role": user_role,
                    }

                    # Evaluar política
                    allowed = evaluate_policy(expression, context)
                    if not allowed:
                        error_msg = policy.get("errorMessage", "Access denied by policy")
                        raise PermissionDeniedError(error_msg)


# Singleton instance
_dynamic_entity_service = None


def get_dynamic_entity_service() -> DynamicEntityService:
    """Get singleton instance of DynamicEntityService."""
    global _dynamic_entity_service
    if _dynamic_entity_service is None:
        _dynamic_entity_service = DynamicEntityService()
    return _dynamic_entity_service

```

```python
"""
Dynamic Entity Service - CRUD genérico basado en meta-modelo
"""

import json
from typing import Any
from uuid import uuid4

from packages.core.db import get_session
from packages.core.db.exceptions import PermissionDeniedError, ValidationError
from packages.core.services.meta_schema import get_meta_schema_service
from packages.core.services.policies import evaluate_policy
from packages.shared.logging import get_logger
from packages.shared.utils.datetime import now_utc

log = get_logger(__name__)


class DynamicEntityService:
    """
    Servicio CRUD completamente genérico.
    Funciona para CUALQUIER entidad definida en el meta-modelo.
    """

    def __init__(self):
        self.meta_schema = get_meta_schema_service()

    def create(
        self,
        tenant_key: str,
        entity_key: str,
        data: dict[str, Any],
        user_context: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Crea una entidad de forma dinámica.

        Args:
            tenant_key: Tenant identifier
            entity_key: Entity type (ej: 'assignment', 'student')
            data: Datos de la entidad
            user_context: Contexto del usuario (para permisos)

        Returns:
            Dict con la entidad creada

        Example:
            entity = dynamic.create(
                'edu_demo',
                'assignment',
                {
                    'title': 'Homework 1',
                    'description': 'Chapter 3 problems',
                    'dueDate': '2025-10-15T23:59:59Z',
                    'maxScore': 100
                },
                user_context={'role': 'teacher', 'user_key': 'prof_001'}
            )
        """
        # 1. Leer schema
        schema = self.meta_schema.get_entity_schema(tenant_key, entity_key)
        if not schema:
            raise ValidationError(f"Entity type '{entity_key}' not defined")

        # 2. Verificar permisos
        self._check_permissions(schema, "create", user_context or {}, data)

        # 3. Validar datos
        validated_data = self._validate_data(data, schema["properties"])

        # 4. Preservar key si viene en data original, o generar uno nuevo
        if "key" in data:
            validated_data["key"] = data["key"]
        elif "key" not in validated_data:
            validated_data["key"] = str(uuid4())

        # 5. Construir y ejecutar Cypher
        entity_label = schema["entity"]["label"]

        cypher = f"""
        CREATE (n:{entity_label})
        SET n.tenantKey = $tenantKey,
            n.key = $key,
            n.createdAt = $createdAt,
            n.updatedAt = $updatedAt
        """

        # Agregar propiedades dinámicamente
        params = {
            "tenantKey": tenant_key,
            "key": validated_data["key"],
            "createdAt": now_utc(),
            "updatedAt": now_utc(),
        }

        for prop_key, prop_value in validated_data.items():
            if prop_key != "key":
                cypher += f",\n            n.{prop_key} = ${prop_key}"
                params[prop_key] = prop_value

        cypher += "\nRETURN n"

        with get_session() as session:
            result = session.run(cypher, **params)
            record = result.single()
            created = dict(record["n"])

        log.info(
            "entity_created",
            tenant_key=tenant_key,
            entity_key=entity_key,
            key=created["key"],
        )

        return created

    def get(
        self,
        tenant_key: str,
        entity_key: str,
        key: str,
        user_context: dict[str, Any] | None = None,
    ) -> dict[str, Any] | None:
        """
        Obtiene una entidad por su key.

        Args:
            tenant_key: Tenant identifier
            entity_key: Entity type
            key: Entity key
            user_context: User context for permissions

        Returns:
            Dict con la entidad o None
        """
        # Leer schema
        schema = self.meta_schema.get_entity_schema(tenant_key, entity_key)
        if not schema:
            raise ValidationError(f"Entity type '{entity_key}' not defined")

        entity_label = schema["entity"]["label"]

        cypher = f"""
        MATCH (n:{entity_label} {{tenantKey: $tenantKey, key: $key}})
        RETURN n
        """

        with get_session() as session:
            result = session.run(cypher, tenantKey=tenant_key, key=key)
            record = result.single()

            if not record:
                return None

            entity = dict(record["n"])

        # Verificar permisos de lectura
        self._check_permissions(schema, "read", user_context or {}, entity)

        log.debug(
            "entity_retrieved",
            tenant_key=tenant_key,
            entity_key=entity_key,
            key=key,
        )

        return entity

    def list(
        self,
        tenant_key: str,
        entity_key: str,
        filters: dict[str, Any] | None = None,
        sort_by: str | None = None,
        limit: int = 100,
        offset: int = 0,
        user_context: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        """
        Lista entidades con filtros dinámicos.

        Args:
            tenant_key: Tenant identifier
            entity_key: Entity type
            filters: Filtros dinámicos (ej: {'status': 'active'})
            sort_by: Campo para ordenar
            limit: Límite de resultados
            offset: Offset para paginación
            user_context: User context

        Returns:
            Lista de entidades
        """
        # Leer schema
        schema = self.meta_schema.get_entity_schema(tenant_key, entity_key)
        if not schema:
            raise ValidationError(f"Entity type '{entity_key}' not defined")

        entity_label = schema["entity"]["label"]

        # Construir WHERE dinámicamente
        where_clauses = ["n.tenantKey = $tenantKey"]
        params = {"tenantKey": tenant_key, "limit": limit, "offset": offset}

        if filters:
            for key, value in filters.items():
                where_clauses.append(f"n.{key} = ${key}")
                params[key] = value

        # Determinar ORDER BY
        if not sort_by:
            # Usar default del schema si existe
            list_view = schema["entity"].get("listView", {})
            sort_by = list_view.get("defaultSort", "createdAt")

        cypher = f"""
        MATCH (n:{entity_label})
        WHERE {' AND '.join(where_clauses)}
        RETURN n
        ORDER BY n.{sort_by} DESC
        SKIP $offset
        LIMIT $limit
        """

        with get_session() as session:
            result = session.run(cypher, **params)
            entities = [dict(record["n"]) for record in result]

        log.debug(
            "entities_listed",
            tenant_key=tenant_key,
            entity_key=entity_key,
            count=len(entities),
        )

        return entities

    def update(
        self,
        tenant_key: str,
        entity_key: str,
        key: str,
        data: dict[str, Any],
        user_context: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Actualiza una entidad.

        Args:
            tenant_key: Tenant identifier
            entity_key: Entity type
            key: Entity key
            data: Datos a actualizar
            user_context: User context

        Returns:
            Entidad actualizada
        """
        # Leer schema
        schema = self.meta_schema.get_entity_schema(tenant_key, entity_key)
        if not schema:
            raise ValidationError(f"Entity type '{entity_key}' not defined")

        # Verificar que existe
        existing = self.get(tenant_key, entity_key, key, user_context)
        if not existing:
            raise ValidationError(f"Entity '{key}' not found")

        # Verificar permisos
        self._check_permissions(schema, "update", user_context or {}, existing)

        # Validar datos
        validated_data = self._validate_data(data, schema["properties"], is_update=True)

        # Construir SET dinámicamente
        entity_label = schema["entity"]["label"]
        set_clauses = ["n.updatedAt = $updatedAt"]
        params = {
            "tenantKey": tenant_key,
            "key": key,
            "updatedAt": now_utc(),
        }

        for prop_key, prop_value in validated_data.items():
            set_clauses.append(f"n.{prop_key} = ${prop_key}")
            params[prop_key] = prop_value

        cypher = f"""
        MATCH (n:{entity_label} {{tenantKey: $tenantKey, key: $key}})
        SET {', '.join(set_clauses)}
        RETURN n
        """

        with get_session() as session:
            result = session.run(cypher, **params)
            record = result.single()
            updated = dict(record["n"])

        log.info(
            "entity_updated",
            tenant_key=tenant_key,
            entity_key=entity_key,
            key=key,
        )

        return updated

    def delete(
        self,
        tenant_key: str,
        entity_key: str,
        key: str,
        user_context: dict[str, Any] | None = None,
    ) -> bool:
        """
        Elimina una entidad.

        Args:
            tenant_key: Tenant identifier
            entity_key: Entity type
            key: Entity key
            user_context: User context

        Returns:
            True si se eliminó, False si no existía
        """
        # Leer schema
        schema = self.meta_schema.get_entity_schema(tenant_key, entity_key)
        if not schema:
            raise ValidationError(f"Entity type '{entity_key}' not defined")

        # Verificar que existe
        existing = self.get(tenant_key, entity_key, key, user_context)
        if not existing:
            return False

        # Verificar permisos
        self._check_permissions(schema, "delete", user_context or {}, existing)

        entity_label = schema["entity"]["label"]

        cypher = f"""
        MATCH (n:{entity_label} {{tenantKey: $tenantKey, key: $key}})
        DETACH DELETE n
        RETURN count(n) as deleted
        """

        with get_session() as session:
            result = session.run(cypher, tenantKey=tenant_key, key=key)
            record = result.single()
            deleted = record["deleted"] > 0

        if deleted:
            log.info(
                "entity_deleted",
                tenant_key=tenant_key,
                entity_key=entity_key,
                key=key,
            )

        return deleted

    # ========================================================================
    # PRIVATE METHODS - Validación y Permisos
    # ========================================================================

    def _validate_data(
        self,
        data: dict[str, Any],
        prop_defs: list[dict[str, Any]],
        is_update: bool = False,
    ) -> dict[str, Any]:
        """Valida datos contra PropDef."""
        validated = {}
        errors = []

        for prop_def in prop_defs:
            key = prop_def["key"]
            value = data.get(key)

            # Check required (solo en create, no en update)
            if not is_update and prop_def.get("required") and value is None:
                errors.append(f"'{key}' is required")
                continue

            # Si no viene el valor en update, skip
            if value is None:
                continue

            # Validate type
            expected_type = prop_def["type"]
            if not self._check_type(value, expected_type):
                errors.append(f"'{key}' must be of type {expected_type}")
                continue

            # Apply validations
            validations = prop_def.get("validations")
            if validations:
                if isinstance(validations, str):
                    validations = json.loads(validations)

                val_errors = self._apply_validations(key, value, validations)
                errors.extend(val_errors)

            validated[key] = value

        if errors:
            raise ValidationError(", ".join(errors))

        return validated

    def _check_type(self, value: Any, expected_type: str) -> bool:
        """Verifica el tipo de un valor."""
        type_checks = {
            "string": lambda v: isinstance(v, str),
            "integer": lambda v: isinstance(v, int),
            "float": lambda v: isinstance(v, int | float),
            "boolean": lambda v: isinstance(v, bool),
            "date": lambda v: isinstance(v, str),  # Simplified
            "datetime": lambda v: isinstance(v, str),  # Simplified
            "json": lambda v: isinstance(v, dict | list),
        }

        checker = type_checks.get(expected_type)
        return checker(value) if checker else True

    def _apply_validations(self, key: str, value: Any, validations: dict[str, Any]) -> list[str]:
        """Aplica validaciones de un PropDef."""
        errors = []

        # Enum validation (works for any type)
        if "enum" in validations:
            allowed_values = validations["enum"]
            if value not in allowed_values:
                errors.append(f"'{key}' must be one of: {', '.join(map(str, allowed_values))}")

        # String validations
        if isinstance(value, str):
            if "minLength" in validations and len(value) < validations["minLength"]:
                errors.append(f"'{key}' must be at least {validations['minLength']} characters")
            if "maxLength" in validations and len(value) > validations["maxLength"]:
                errors.append(f"'{key}' must be at most {validations['maxLength']} characters")
            if "pattern" in validations:
                import re

                if not re.match(validations["pattern"], value):
                    errors.append(f"'{key}' format is invalid")

        # Number validations
        if isinstance(value, int | float):
            if "min" in validations and value < validations["min"]:
                errors.append(f"'{key}' must be at least {validations['min']}")
            if "max" in validations and value > validations["max"]:
                errors.append(f"'{key}' must be at most {validations['max']}")

        return errors

    def _check_permissions(
        self,
        schema: dict[str, Any],
        action: str,
        user_context: dict[str, Any],
        entity_data: dict[str, Any],
    ):
        """Verifica permisos usando Policy nodes."""

        # 1. Check permissions básicas del EntityDef
        permissions = schema["entity"].get("permissions", {})
        if isinstance(permissions, str):
            permissions = json.loads(permissions)

        allowed_roles = permissions.get(action, [])

        user_role = user_context.get("role")
        if allowed_roles and user_role not in allowed_roles:
            log.warning(
                "permission_denied",
                action=action,
                user_role=user_role,
                allowed_roles=allowed_roles,
            )
            raise PermissionDeniedError(f"Role '{user_role}' cannot {action} this entity")

        # 2. Check Policy nodes avanzadas
        policies = schema.get("policies", [])
        for policy in policies:
            if policy.get("action") == action or policy.get("scope") == "entity":
                expression = policy.get("expression")
                if expression:
                    # Preparar contexto para evaluación
                    context = {
                        "user": user_context,
                        "entity": entity_data,
                        "role": user_role,
                    }

                    # Evaluar política
                    allowed = evaluate_policy(expression, context)
                    if not allowed:
                        error_msg = policy.get("errorMessage", "Access denied by policy")
                        raise PermissionDeniedError(error_msg)


# Singleton instance
_dynamic_entity_service = None


def get_dynamic_entity_service() -> DynamicEntityService:
    """Get singleton instance of DynamicEntityService."""
    global _dynamic_entity_service
    if _dynamic_entity_service is None:
        _dynamic_entity_service = DynamicEntityService()
    return _dynamic_entity_service

```

```python
"""
Dynamic Entity Service - CRUD genérico basado en meta-modelo
"""

import json
from typing import Any
from uuid import uuid4

from packages.core.db import get_session
from packages.core.db.exceptions import PermissionDeniedError, ValidationError
from packages.core.services.meta_schema import get_meta_schema_service
from packages.core.services.policies import evaluate_policy
from packages.shared.logging import get_logger
from packages.shared.utils.datetime import now_utc

log = get_logger(__name__)


class DynamicEntityService:
    """
    Servicio CRUD completamente genérico.
    Funciona para CUALQUIER entidad definida en el meta-modelo.
    """

    def __init__(self):
        self.meta_schema = get_meta_schema_service()

    def create(
        self,
        tenant_key: str,
        entity_key: str,
        data: dict[str, Any],
        user_context: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Crea una entidad de forma dinámica.

        Args:
            tenant_key: Tenant identifier
            entity_key: Entity type (ej: 'assignment', 'student')
            data: Datos de la entidad
            user_context: Contexto del usuario (para permisos)

        Returns:
            Dict con la entidad creada

        Example:
            entity = dynamic.create(
                'edu_demo',
                'assignment',
                {
                    'title': 'Homework 1',
                    'description': 'Chapter 3 problems',
                    'dueDate': '2025-10-15T23:59:59Z',
                    'maxScore': 100
                },
                user_context={'role': 'teacher', 'user_key': 'prof_001'}
            )
        """
        # 1. Leer schema
        schema = self.meta_schema.get_entity_schema(tenant_key, entity_key)
        if not schema:
            raise ValidationError(f"Entity type '{entity_key}' not defined")

        # 2. Verificar permisos
        self._check_permissions(schema, "create", user_context or {}, data)

        # 3. Validar datos
        validated_data = self._validate_data(data, schema["properties"])

        # 4. Preservar key si viene en data original, o generar uno nuevo
        if "key" in data:
            validated_data["key"] = data["key"]
        elif "key" not in validated_data:
            validated_data["key"] = str(uuid4())

        # 5. Construir y ejecutar Cypher
        entity_label = schema["entity"]["label"]

        cypher = f"""
        CREATE (n:{entity_label})
        SET n.tenantKey = $tenantKey,
            n.key = $key,
            n.createdAt = $createdAt,
            n.updatedAt = $updatedAt
        """

        # Agregar propiedades dinámicamente
        params = {
            "tenantKey": tenant_key,
            "key": validated_data["key"],
            "createdAt": now_utc(),
            "updatedAt": now_utc(),
        }

        for prop_key, prop_value in validated_data.items():
            if prop_key != "key":
                cypher += f",\n            n.{prop_key} = ${prop_key}"
                params[prop_key] = prop_value

        cypher += "\nRETURN n"

        with get_session() as session:
            result = session.run(cypher, **params)
            record = result.single()
            created = dict(record["n"])

        log.info(
            "entity_created",
            tenant_key=tenant_key,
            entity_key=entity_key,
            key=created["key"],
        )

        return created

    def get(
        self,
        tenant_key: str,
        entity_key: str,
        key: str,
        user_context: dict[str, Any] | None = None,
    ) -> dict[str, Any] | None:
        """
        Obtiene una entidad por su key.

        Args:
            tenant_key: Tenant identifier
            entity_key: Entity type
            key: Entity key
            user_context: User context for permissions

        Returns:
            Dict con la entidad o None
        """
        # Leer schema
        schema = self.meta_schema.get_entity_schema(tenant_key, entity_key)
        if not schema:
            raise ValidationError(f"Entity type '{entity_key}' not defined")

        entity_label = schema["entity"]["label"]

        cypher = f"""
        MATCH (n:{entity_label} {{tenantKey: $tenantKey, key: $key}})
        RETURN n
        """

        with get_session() as session:
            result = session.run(cypher, tenantKey=tenant_key, key=key)
            record = result.single()

            if not record:
                return None

            entity = dict(record["n"])

        # Verificar permisos de lectura
        self._check_permissions(schema, "read", user_context or {}, entity)

        log.debug(
            "entity_retrieved",
            tenant_key=tenant_key,
            entity_key=entity_key,
            key=key,
        )

        return entity

    def list(
        self,
        tenant_key: str,
        entity_key: str,
        filters: dict[str, Any] | None = None,
        sort_by: str | None = None,
        limit: int = 100,
        offset: int = 0,
        user_context: dict[str, Any] | None = None,  # noqa: ARG002
    ) -> list[dict[str, Any]]:
        """
        Lista entidades con filtros dinámicos.

        Args:
            tenant_key: Tenant identifier
            entity_key: Entity type
            filters: Filtros dinámicos (ej: {'status': 'active'})
            sort_by: Campo para ordenar
            limit: Límite de resultados
            offset: Offset para paginación
            user_context: User context

        Returns:
            Lista de entidades
        """
        # Leer schema
        schema = self.meta_schema.get_entity_schema(tenant_key, entity_key)
        if not schema:
            raise ValidationError(f"Entity type '{entity_key}' not defined")

        entity_label = schema["entity"]["label"]

        # Construir WHERE dinámicamente
        where_clauses = ["n.tenantKey = $tenantKey"]
        params = {"tenantKey": tenant_key, "limit": limit, "offset": offset}

        if filters:
            for key, value in filters.items():
                where_clauses.append(f"n.{key} = ${key}")
                params[key] = value

        # Determinar ORDER BY
        if not sort_by:
            # Usar default del schema si existe
            list_view = schema["entity"].get("listView", {})
            sort_by = list_view.get("defaultSort", "createdAt")

        cypher = f"""
        MATCH (n:{entity_label})
        WHERE {' AND '.join(where_clauses)}
        RETURN n
        ORDER BY n.{sort_by} DESC
        SKIP $offset
        LIMIT $limit
        """

        with get_session() as session:
            result = session.run(cypher, **params)
            entities = [dict(record["n"]) for record in result]

        log.debug(
            "entities_listed",
            tenant_key=tenant_key,
            entity_key=entity_key,
            count=len(entities),
        )

        return entities

    def update(
        self,
        tenant_key: str,
        entity_key: str,
        key: str,
        data: dict[str, Any],
        user_context: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Actualiza una entidad.

        Args:
            tenant_key: Tenant identifier
            entity_key: Entity type
            key: Entity key
            data: Datos a actualizar
            user_context: User context

        Returns:
            Entidad actualizada
        """
        # Leer schema
        schema = self.meta_schema.get_entity_schema(tenant_key, entity_key)
        if not schema:
            raise ValidationError(f"Entity type '{entity_key}' not defined")

        # Verificar que existe
        existing = self.get(tenant_key, entity_key, key, user_context)
        if not existing:
            raise ValidationError(f"Entity '{key}' not found")

        # Verificar permisos
        self._check_permissions(schema, "update", user_context or {}, existing)

        # Validar datos
        validated_data = self._validate_data(data, schema["properties"], is_update=True)

        # Construir SET dinámicamente
        entity_label = schema["entity"]["label"]
        set_clauses = ["n.updatedAt = $updatedAt"]
        params = {
            "tenantKey": tenant_key,
            "key": key,
            "updatedAt": now_utc(),
        }

        for prop_key, prop_value in validated_data.items():
            set_clauses.append(f"n.{prop_key} = ${prop_key}")
            params[prop_key] = prop_value

        cypher = f"""
        MATCH (n:{entity_label} {{tenantKey: $tenantKey, key: $key}})
        SET {', '.join(set_clauses)}
        RETURN n
        """

        with get_session() as session:
            result = session.run(cypher, **params)
            record = result.single()
            updated = dict(record["n"])

        log.info(
            "entity_updated",
            tenant_key=tenant_key,
            entity_key=entity_key,
            key=key,
        )

        return updated

    def delete(
        self,
        tenant_key: str,
        entity_key: str,
        key: str,
        user_context: dict[str, Any] | None = None,
    ) -> bool:
        """
        Elimina una entidad.

        Args:
            tenant_key: Tenant identifier
            entity_key: Entity type
            key: Entity key
            user_context: User context

        Returns:
            True si se eliminó, False si no existía
        """
        # Leer schema
        schema = self.meta_schema.get_entity_schema(tenant_key, entity_key)
        if not schema:
            raise ValidationError(f"Entity type '{entity_key}' not defined")

        # Verificar que existe
        existing = self.get(tenant_key, entity_key, key, user_context)
        if not existing:
            return False

        # Verificar permisos
        self._check_permissions(schema, "delete", user_context or {}, existing)

        entity_label = schema["entity"]["label"]

        cypher = f"""
        MATCH (n:{entity_label} {{tenantKey: $tenantKey, key: $key}})
        DETACH DELETE n
        RETURN count(n) as deleted
        """

        with get_session() as session:
            result = session.run(cypher, tenantKey=tenant_key, key=key)
            record = result.single()
            deleted = record["deleted"] > 0

        if deleted:
            log.info(
                "entity_deleted",
                tenant_key=tenant_key,
                entity_key=entity_key,
                key=key,
            )

        return deleted

    # ========================================================================
    # PRIVATE METHODS - Validación y Permisos
    # ========================================================================

    def _validate_data(
        self,
        data: dict[str, Any],
        prop_defs: list[dict[str, Any]],
        is_update: bool = False,
    ) -> dict[str, Any]:
        """Valida datos contra PropDef."""
        validated = {}
        errors = []

        for prop_def in prop_defs:
            key = prop_def["key"]
            value = data.get(key)

            # Check required (solo en create, no en update)
            if not is_update and prop_def.get("required") and value is None:
                errors.append(f"'{key}' is required")
                continue

            # Si no viene el valor en update, skip
            if value is None:
                continue

            # Validate type
            expected_type = prop_def["type"]
            if not self._check_type(value, expected_type):
                errors.append(f"'{key}' must be of type {expected_type}")
                continue

            # Apply validations
            validations = prop_def.get("validations")
            if validations:
                if isinstance(validations, str):
                    validations = json.loads(validations)

                val_errors = self._apply_validations(key, value, validations)
                errors.extend(val_errors)

            validated[key] = value

        if errors:
            raise ValidationError(", ".join(errors))

        return validated

    def _check_type(self, value: Any, expected_type: str) -> bool:
        """Verifica el tipo de un valor."""
        type_checks = {
            "string": lambda v: isinstance(v, str),
            "integer": lambda v: isinstance(v, int),
            "float": lambda v: isinstance(v, int | float),
            "boolean": lambda v: isinstance(v, bool),
            "date": lambda v: isinstance(v, str),  # Simplified
            "datetime": lambda v: isinstance(v, str),  # Simplified
            "json": lambda v: isinstance(v, dict | list),
        }

        checker = type_checks.get(expected_type)
        return checker(value) if checker else True

    def _apply_validations(self, key: str, value: Any, validations: dict[str, Any]) -> list[str]:
        """Aplica validaciones de un PropDef."""
        errors = []

        # Enum validation (works for any type)
        if "enum" in validations:
            allowed_values = validations["enum"]
            if value not in allowed_values:
                errors.append(f"'{key}' must be one of: {', '.join(map(str, allowed_values))}")

        # String validations
        if isinstance(value, str):
            if "minLength" in validations and len(value) < validations["minLength"]:
                errors.append(f"'{key}' must be at least {validations['minLength']} characters")
            if "maxLength" in validations and len(value) > validations["maxLength"]:
                errors.append(f"'{key}' must be at most {validations['maxLength']} characters")
            if "pattern" in validations:
                import re

                if not re.match(validations["pattern"], value):
                    errors.append(f"'{key}' format is invalid")

        # Number validations
        if isinstance(value, int | float):
            if "min" in validations and value < validations["min"]:
                errors.append(f"'{key}' must be at least {validations['min']}")
            if "max" in validations and value > validations["max"]:
                errors.append(f"'{key}' must be at most {validations['max']}")

        return errors

    def _check_permissions(
        self,
        schema: dict[str, Any],
        action: str,
        user_context: dict[str, Any],
        entity_data: dict[str, Any],
    ):
        """Verifica permisos usando Policy nodes."""

        # 1. Check permissions básicas del EntityDef
        permissions = schema["entity"].get("permissions", {})
        if isinstance(permissions, str):
            permissions = json.loads(permissions)

        allowed_roles = permissions.get(action, [])

        user_role = user_context.get("role")
        if allowed_roles and user_role not in allowed_roles:
            log.warning(
                "permission_denied",
                action=action,
                user_role=user_role,
                allowed_roles=allowed_roles,
            )
            raise PermissionDeniedError(f"Role '{user_role}' cannot {action} this entity")

        # 2. Check Policy nodes avanzadas
        policies = schema.get("policies", [])
        for policy in policies:
            if policy.get("action") == action or policy.get("scope") == "entity":
                expression = policy.get("expression")
                if expression:
                    # Preparar contexto para evaluación
                    context = {
                        "user": user_context,
                        "entity": entity_data,
                        "role": user_role,
                    }

                    # Evaluar política
                    allowed = evaluate_policy(expression, context)
                    if not allowed:
                        error_msg = policy.get("errorMessage", "Access denied by policy")
                        raise PermissionDeniedError(error_msg)


# Singleton instance
_dynamic_entity_service = None


def get_dynamic_entity_service() -> DynamicEntityService:
    """Get singleton instance of DynamicEntityService."""
    global _dynamic_entity_service
    if _dynamic_entity_service is None:
        _dynamic_entity_service = DynamicEntityService()
    return _dynamic_entity_service

```

Ahora arreglo los tests:

```python
"""
Tests de Integración - Core Entities con Sistema Dinámico

Demuestra cómo Person, Context, Event funcionan en AMBOS sistemas:
1. Legacy services (upsert_person, etc.)
2. Dynamic API (POST /api/{tenant}/person)

Ambos crean los MISMOS nodos en Neo4j.
"""

import pytest

from packages.core.db.exceptions import PermissionDeniedError, ValidationError
from packages.core.models.context import ContextCreate
from packages.core.models.event import EventCreate
from packages.core.models.person import PersonCreate
from packages.core.services.dynamic_entity import get_dynamic_entity_service
from packages.core.services.events import record_event
from packages.core.services.upsert import upsert_context, upsert_person


@pytest.mark.integration
class TestCoreEntitiesLegacy:
    """Tests con los services legacy (hardcoded)"""

    def test_person_legacy_create(self, clean_db):
        """Crear Person con service legacy"""
        person_data = PersonCreate(
            tenant_key="test_tenant",
            key="alice",
            name="Alice Smith",
            email="alice@example.com",
            phone="+1234567890",
        )

        person = upsert_person(person_data)

        assert person["key"] == "alice"
        assert person["name"] == "Alice Smith"
        assert person["email"] == "alice@example.com"
        assert person["tenantKey"] == "test_tenant"
        assert "createdAt" in person

    def test_context_legacy_create(self, clean_db):
        """Crear Context con service legacy"""
        context_data = ContextCreate(
            tenant_key="test_tenant",
            key="math_101",
            name="Mathematics 101",
            type="course",
            description="Intro to Calculus",
        )

        context = upsert_context(context_data)

        assert context["key"] == "math_101"
        assert context["name"] == "Mathematics 101"
        assert context["type"] == "course"
        assert context["tenantKey"] == "test_tenant"

    def test_event_legacy_create(self, clean_db):
        """Crear Event con service legacy"""
        event_data = EventCreate(
            tenant_key="test_tenant",
            action="test_action",
            actor_key="alice",
            target_type="Person",
            target_key="alice",
            correlation_id="test-001",
        )

        event = record_event(event_data)

        assert event["action"] == "test_action"
        assert event["actorKey"] == "alice"
        assert event["tenantKey"] == "test_tenant"
        assert "id" in event


@pytest.mark.integration
class TestCoreEntitiesDynamic:
    """Tests con el sistema dinámico (data-driven)"""

    def test_person_dynamic_create(self, clean_db):
        """
        Crear Person con sistema dinámico.

        REQUIERE que se haya ejecutado:
        python scripts/bootstrap_core_entities.py
        """
        service = get_dynamic_entity_service()

        person = service.create(
            tenant_key="test_tenant",
            entity_key="person",
            data={
                "key": "bob",
                "name": "Bob Jones",
                "email": "bob@example.com",
                "phone": "+9876543210",
            },
            user_context={"role": "admin"},
        )

        assert person["key"] == "bob"
        assert person["name"] == "Bob Jones"
        assert person["email"] == "bob@example.com"
        assert person["tenantKey"] == "test_tenant"
        assert "createdAt" in person

    def test_context_dynamic_create(self, clean_db):
        """Crear Context con sistema dinámico"""
        service = get_dynamic_entity_service()

        context = service.create(
            tenant_key="test_tenant",
            entity_key="context",
            data={
                "key": "physics_201",
                "name": "Physics 201",
                "type": "course",
                "description": "Classical Mechanics",
            },
            user_context={"role": "admin"},
        )

        assert context["key"] == "physics_201"
        assert context["name"] == "Physics 201"
        assert context["type"] == "course"

    def test_event_dynamic_create(self, clean_db):
        """Crear Event con sistema dinámico"""
        service = get_dynamic_entity_service()

        event = service.create(
            tenant_key="test_tenant",
            entity_key="event",
            data={"action": "dynamic_test", "actorKey": "bob", "correlationId": "dyn-001"},
            user_context={"role": "admin"},
        )

        assert event["action"] == "dynamic_test"
        assert event["actorKey"] == "bob"
        assert "key" in event  # Dynamic system uses 'key', legacy uses 'id'


@pytest.mark.integration
class TestCoreEntitiesInterop:
    """Tests que demuestran interoperabilidad entre legacy y dinámico"""

    def test_create_legacy_read_dynamic(self, clean_db):
        """
        Crear con legacy service, leer con sistema dinámico.

        Demuestra que ambos trabajan con los MISMOS datos.
        """
        # 1. Crear con legacy
        person_data = PersonCreate(
            tenant_key="test_tenant",
            key="charlie",
            name="Charlie Brown",
            email="charlie@example.com",
        )

        created = upsert_person(person_data)
        assert created["key"] == "charlie"

        # 2. Leer con sistema dinámico
        service = get_dynamic_entity_service()

        retrieved = service.get(
            tenant_key="test_tenant",
            entity_key="person",
            key="charlie",
            user_context={"role": "admin"},
        )

        # 3. Verificar que es el mismo
        assert retrieved is not None
        assert retrieved["key"] == "charlie"
        assert retrieved["name"] == "Charlie Brown"
        assert retrieved["email"] == "charlie@example.com"

    def test_create_dynamic_read_legacy(self, clean_db, neo4j_session):
        """
        Crear con sistema dinámico, leer con query directo.

        Demuestra que el sistema dinámico crea nodos compatibles.
        """
        # 1. Crear con sistema dinámico
        service = get_dynamic_entity_service()

        created = service.create(
            tenant_key="test_tenant",
            entity_key="person",
            data={"key": "diana", "name": "Diana Prince", "email": "diana@example.com"},
            user_context={"role": "admin"},
        )

        assert created["key"] == "diana"

        # 2. Leer con query directo (como lo haría legacy service)
        query = """
        MATCH (p:Person {tenantKey: $tenant_key, key: $key})
        RETURN p
        """

        result = neo4j_session.run(query, tenant_key="test_tenant", key="diana")

        record = result.single()
        assert record is not None

        person = dict(record["p"])
        assert person["key"] == "diana"
        assert person["name"] == "Diana Prince"
        assert person["email"] == "diana@example.com"

    def test_list_all_persons_mixed_sources(self, clean_db):
        """
        Crear personas con ambos métodos, listar todas juntas.
        """
        # 1. Crear con legacy
        upsert_person(
            PersonCreate(tenant_key="test_tenant", key="person_1", name="Legacy Person 1")
        )

        upsert_person(
            PersonCreate(tenant_key="test_tenant", key="person_2", name="Legacy Person 2")
        )

        # 2. Crear con dinámico
        service = get_dynamic_entity_service()

        service.create(
            tenant_key="test_tenant",
            entity_key="person",
            data={"key": "person_3", "name": "Dynamic Person 3"},
            user_context={"role": "admin"},
        )

        service.create(
            tenant_key="test_tenant",
            entity_key="person",
            data={"key": "person_4", "name": "Dynamic Person 4"},
            user_context={"role": "admin"},
        )

        # 3. Listar todos con sistema dinámico
        all_persons = service.list(
            tenant_key="test_tenant", entity_key="person", user_context={"role": "admin"}
        )

        # 4. Verificar que obtiene TODOS (legacy + dinámico)
        assert len(all_persons) == 4

        keys = {p["key"] for p in all_persons}
        assert keys == {"person_1", "person_2", "person_3", "person_4"}

        names = {p["name"] for p in all_persons}
        assert "Legacy Person 1" in names
        assert "Dynamic Person 3" in names


@pytest.mark.integration
class TestDynamicValidations:
    """Tests de validaciones dinámicas basadas en PropDef"""

    def test_person_email_validation(self, clean_db):
        """Validación de email según PropDef"""
        service = get_dynamic_entity_service()

        # Email inválido debería fallar
        with pytest.raises(Exception):  # ValidationError
            service.create(
                tenant_key="test_tenant",
                entity_key="person",
                data={
                    "key": "invalid",
                    "name": "Invalid Email",
                    "email": "not-an-email",  # Falla pattern validation
                },
                user_context={"role": "admin"},
            )

    def test_person_name_required(self, clean_db):
        """Campo requerido según PropDef"""
        service = get_dynamic_entity_service()

        # Falta 'name' que es required
        with pytest.raises(Exception):  # ValidationError
            service.create(
                tenant_key="test_tenant",
                entity_key="person",
                data={
                    "key": "no_name",
                    # name falta!
                    "email": "test@example.com",
                },
                user_context={"role": "admin"},
            )

    def test_context_type_enum_validation(self, clean_db):
        """Validación de enum según PropDef"""
        service = get_dynamic_entity_service()

        # Tipo inválido (no está en enum)
        with pytest.raises(Exception):  # ValidationError
            service.create(
                tenant_key="test_tenant",
                entity_key="context",
                data={
                    "key": "invalid_type",
                    "name": "Test Context",
                    "type": "invalid_type",  # No está en enum
                },
                user_context={"role": "admin"},
            )


@pytest.mark.integration
class TestDynamicPermissions:
    """Tests de permisos dinámicos basados en Policy"""

    def test_person_create_permission_denied(self, clean_db):
        """Solo admin/teacher pueden crear Person"""
        service = get_dynamic_entity_service()

        # Student NO puede crear Person
        with pytest.raises(Exception):  # PermissionDeniedError
            service.create(
                tenant_key="test_tenant",
                entity_key="person",
                data={"key": "unauthorized", "name": "Unauthorized"},
                user_context={"role": "student"},  # No tiene permiso
            )

    def test_person_create_permission_allowed(self, clean_db):
        """Admin puede crear Person"""
        service = get_dynamic_entity_service()

        # Admin SÍ puede crear
        person = service.create(
            tenant_key="test_tenant",
            entity_key="person",
            data={"key": "authorized", "name": "Authorized Person"},
            user_context={"role": "admin"},  # Tiene permiso
        )

        assert person["key"] == "authorized"

```

```python
"""
Tests de Integración - Core Entities con Sistema Dinámico

Demuestra cómo Person, Context, Event funcionan en AMBOS sistemas:
1. Legacy services (upsert_person, etc.)
2. Dynamic API (POST /api/{tenant}/person)

Ambos crean los MISMOS nodos en Neo4j.
"""

import pytest

from packages.core.db.exceptions import PermissionDeniedError, ValidationError
from packages.core.models.context import ContextCreate
from packages.core.models.event import EventCreate
from packages.core.models.person import PersonCreate
from packages.core.services.dynamic_entity import get_dynamic_entity_service
from packages.core.services.events import record_event
from packages.core.services.upsert import upsert_context, upsert_person


@pytest.mark.integration
class TestCoreEntitiesLegacy:
    """Tests con los services legacy (hardcoded)"""

    def test_person_legacy_create(self, clean_db):
        """Crear Person con service legacy"""
        person_data = PersonCreate(
            tenant_key="test_tenant",
            key="alice",
            name="Alice Smith",
            email="alice@example.com",
            phone="+1234567890",
        )

        person = upsert_person(person_data)

        assert person["key"] == "alice"
        assert person["name"] == "Alice Smith"
        assert person["email"] == "alice@example.com"
        assert person["tenantKey"] == "test_tenant"
        assert "createdAt" in person

    def test_context_legacy_create(self, clean_db):
        """Crear Context con service legacy"""
        context_data = ContextCreate(
            tenant_key="test_tenant",
            key="math_101",
            name="Mathematics 101",
            type="course",
            description="Intro to Calculus",
        )

        context = upsert_context(context_data)

        assert context["key"] == "math_101"
        assert context["name"] == "Mathematics 101"
        assert context["type"] == "course"
        assert context["tenantKey"] == "test_tenant"

    def test_event_legacy_create(self, clean_db):
        """Crear Event con service legacy"""
        event_data = EventCreate(
            tenant_key="test_tenant",
            action="test_action",
            actor_key="alice",
            target_type="Person",
            target_key="alice",
            correlation_id="test-001",
        )

        event = record_event(event_data)

        assert event["action"] == "test_action"
        assert event["actorKey"] == "alice"
        assert event["tenantKey"] == "test_tenant"
        assert "id" in event


@pytest.mark.integration
class TestCoreEntitiesDynamic:
    """Tests con el sistema dinámico (data-driven)"""

    def test_person_dynamic_create(self, clean_db):
        """
        Crear Person con sistema dinámico.

        REQUIERE que se haya ejecutado:
        python scripts/bootstrap_core_entities.py
        """
        service = get_dynamic_entity_service()

        person = service.create(
            tenant_key="test_tenant",
            entity_key="person",
            data={
                "key": "bob",
                "name": "Bob Jones",
                "email": "bob@example.com",
                "phone": "+9876543210",
            },
            user_context={"role": "admin"},
        )

        assert person["key"] == "bob"
        assert person["name"] == "Bob Jones"
        assert person["email"] == "bob@example.com"
        assert person["tenantKey"] == "test_tenant"
        assert "createdAt" in person

    def test_context_dynamic_create(self, clean_db):
        """Crear Context con sistema dinámico"""
        service = get_dynamic_entity_service()

        context = service.create(
            tenant_key="test_tenant",
            entity_key="context",
            data={
                "key": "physics_201",
                "name": "Physics 201",
                "type": "course",
                "description": "Classical Mechanics",
            },
            user_context={"role": "admin"},
        )

        assert context["key"] == "physics_201"
        assert context["name"] == "Physics 201"
        assert context["type"] == "course"

    def test_event_dynamic_create(self, clean_db):
        """Crear Event con sistema dinámico"""
        service = get_dynamic_entity_service()

        event = service.create(
            tenant_key="test_tenant",
            entity_key="event",
            data={"action": "dynamic_test", "actorKey": "bob", "correlationId": "dyn-001"},
            user_context={"role": "admin"},
        )

        assert event["action"] == "dynamic_test"
        assert event["actorKey"] == "bob"
        assert "key" in event  # Dynamic system uses 'key', legacy uses 'id'


@pytest.mark.integration
class TestCoreEntitiesInterop:
    """Tests que demuestran interoperabilidad entre legacy y dinámico"""

    def test_create_legacy_read_dynamic(self, clean_db):
        """
        Crear con legacy service, leer con sistema dinámico.

        Demuestra que ambos trabajan con los MISMOS datos.
        """
        # 1. Crear con legacy
        person_data = PersonCreate(
            tenant_key="test_tenant",
            key="charlie",
            name="Charlie Brown",
            email="charlie@example.com",
        )

        created = upsert_person(person_data)
        assert created["key"] == "charlie"

        # 2. Leer con sistema dinámico
        service = get_dynamic_entity_service()

        retrieved = service.get(
            tenant_key="test_tenant",
            entity_key="person",
            key="charlie",
            user_context={"role": "admin"},
        )

        # 3. Verificar que es el mismo
        assert retrieved is not None
        assert retrieved["key"] == "charlie"
        assert retrieved["name"] == "Charlie Brown"
        assert retrieved["email"] == "charlie@example.com"

    def test_create_dynamic_read_legacy(self, clean_db, neo4j_session):
        """
        Crear con sistema dinámico, leer con query directo.

        Demuestra que el sistema dinámico crea nodos compatibles.
        """
        # 1. Crear con sistema dinámico
        service = get_dynamic_entity_service()

        created = service.create(
            tenant_key="test_tenant",
            entity_key="person",
            data={"key": "diana", "name": "Diana Prince", "email": "diana@example.com"},
            user_context={"role": "admin"},
        )

        assert created["key"] == "diana"

        # 2. Leer con query directo (como lo haría legacy service)
        query = """
        MATCH (p:Person {tenantKey: $tenant_key, key: $key})
        RETURN p
        """

        result = neo4j_session.run(query, tenant_key="test_tenant", key="diana")

        record = result.single()
        assert record is not None

        person = dict(record["p"])
        assert person["key"] == "diana"
        assert person["name"] == "Diana Prince"
        assert person["email"] == "diana@example.com"

    def test_list_all_persons_mixed_sources(self, clean_db):
        """
        Crear personas con ambos métodos, listar todas juntas.
        """
        # 1. Crear con legacy
        upsert_person(
            PersonCreate(tenant_key="test_tenant", key="person_1", name="Legacy Person 1")
        )

        upsert_person(
            PersonCreate(tenant_key="test_tenant", key="person_2", name="Legacy Person 2")
        )

        # 2. Crear con dinámico
        service = get_dynamic_entity_service()

        service.create(
            tenant_key="test_tenant",
            entity_key="person",
            data={"key": "person_3", "name": "Dynamic Person 3"},
            user_context={"role": "admin"},
        )

        service.create(
            tenant_key="test_tenant",
            entity_key="person",
            data={"key": "person_4", "name": "Dynamic Person 4"},
            user_context={"role": "admin"},
        )

        # 3. Listar todos con sistema dinámico
        all_persons = service.list(
            tenant_key="test_tenant", entity_key="person", user_context={"role": "admin"}
        )

        # 4. Verificar que obtiene TODOS (legacy + dinámico)
        assert len(all_persons) == 4

        keys = {p["key"] for p in all_persons}
        assert keys == {"person_1", "person_2", "person_3", "person_4"}

        names = {p["name"] for p in all_persons}
        assert "Legacy Person 1" in names
        assert "Dynamic Person 3" in names


@pytest.mark.integration
class TestDynamicValidations:
    """Tests de validaciones dinámicas basadas en PropDef"""

    def test_person_email_validation(self, clean_db):
        """Validación de email según PropDef"""
        service = get_dynamic_entity_service()

        # Email inválido debería fallar
        with pytest.raises(ValidationError):
            service.create(
                tenant_key="test_tenant",
                entity_key="person",
                data={
                    "key": "invalid",
                    "name": "Invalid Email",
                    "email": "not-an-email",  # Falla pattern validation
                },
                user_context={"role": "admin"},
            )

    def test_person_name_required(self, clean_db):
        """Campo requerido según PropDef"""
        service = get_dynamic_entity_service()

        # Falta 'name' que es required
        with pytest.raises(Exception):  # ValidationError
            service.create(
                tenant_key="test_tenant",
                entity_key="person",
                data={
                    "key": "no_name",
                    # name falta!
                    "email": "test@example.com",
                },
                user_context={"role": "admin"},
            )

    def test_context_type_enum_validation(self, clean_db):
        """Validación de enum según PropDef"""
        service = get_dynamic_entity_service()

        # Tipo inválido (no está en enum)
        with pytest.raises(Exception):  # ValidationError
            service.create(
                tenant_key="test_tenant",
                entity_key="context",
                data={
                    "key": "invalid_type",
                    "name": "Test Context",
                    "type": "invalid_type",  # No está en enum
                },
                user_context={"role": "admin"},
            )


@pytest.mark.integration
class TestDynamicPermissions:
    """Tests de permisos dinámicos basados en Policy"""

    def test_person_create_permission_denied(self, clean_db):
        """Solo admin/teacher pueden crear Person"""
        service = get_dynamic_entity_service()

        # Student NO puede crear Person
        with pytest.raises(Exception):  # PermissionDeniedError
            service.create(
                tenant_key="test_tenant",
                entity_key="person",
                data={"key": "unauthorized", "name": "Unauthorized"},
                user_context={"role": "student"},  # No tiene permiso
            )

    def test_person_create_permission_allowed(self, clean_db):
        """Admin puede crear Person"""
        service = get_dynamic_entity_service()

        # Admin SÍ puede crear
        person = service.create(
            tenant_key="test_tenant",
            entity_key="person",
            data={"key": "authorized", "name": "Authorized Person"},
            user_context={"role": "admin"},  # Tiene permiso
        )

        assert person["key"] == "authorized"

```

```python
"""
Tests de Integración - Core Entities con Sistema Dinámico

Demuestra cómo Person, Context, Event funcionan en AMBOS sistemas:
1. Legacy services (upsert_person, etc.)
2. Dynamic API (POST /api/{tenant}/person)

Ambos crean los MISMOS nodos en Neo4j.
"""

import pytest

from packages.core.db.exceptions import PermissionDeniedError, ValidationError
from packages.core.models.context import ContextCreate
from packages.core.models.event import EventCreate
from packages.core.models.person import PersonCreate
from packages.core.services.dynamic_entity import get_dynamic_entity_service
from packages.core.services.events import record_event
from packages.core.services.upsert import upsert_context, upsert_person


@pytest.mark.integration
class TestCoreEntitiesLegacy:
    """Tests con los services legacy (hardcoded)"""

    def test_person_legacy_create(self, clean_db):
        """Crear Person con service legacy"""
        person_data = PersonCreate(
            tenant_key="test_tenant",
            key="alice",
            name="Alice Smith",
            email="alice@example.com",
            phone="+1234567890",
        )

        person = upsert_person(person_data)

        assert person["key"] == "alice"
        assert person["name"] == "Alice Smith"
        assert person["email"] == "alice@example.com"
        assert person["tenantKey"] == "test_tenant"
        assert "createdAt" in person

    def test_context_legacy_create(self, clean_db):
        """Crear Context con service legacy"""
        context_data = ContextCreate(
            tenant_key="test_tenant",
            key="math_101",
            name="Mathematics 101",
            type="course",
            description="Intro to Calculus",
        )

        context = upsert_context(context_data)

        assert context["key"] == "math_101"
        assert context["name"] == "Mathematics 101"
        assert context["type"] == "course"
        assert context["tenantKey"] == "test_tenant"

    def test_event_legacy_create(self, clean_db):
        """Crear Event con service legacy"""
        event_data = EventCreate(
            tenant_key="test_tenant",
            action="test_action",
            actor_key="alice",
            target_type="Person",
            target_key="alice",
            correlation_id="test-001",
        )

        event = record_event(event_data)

        assert event["action"] == "test_action"
        assert event["actorKey"] == "alice"
        assert event["tenantKey"] == "test_tenant"
        assert "id" in event


@pytest.mark.integration
class TestCoreEntitiesDynamic:
    """Tests con el sistema dinámico (data-driven)"""

    def test_person_dynamic_create(self, clean_db):
        """
        Crear Person con sistema dinámico.

        REQUIERE que se haya ejecutado:
        python scripts/bootstrap_core_entities.py
        """
        service = get_dynamic_entity_service()

        person = service.create(
            tenant_key="test_tenant",
            entity_key="person",
            data={
                "key": "bob",
                "name": "Bob Jones",
                "email": "bob@example.com",
                "phone": "+9876543210",
            },
            user_context={"role": "admin"},
        )

        assert person["key"] == "bob"
        assert person["name"] == "Bob Jones"
        assert person["email"] == "bob@example.com"
        assert person["tenantKey"] == "test_tenant"
        assert "createdAt" in person

    def test_context_dynamic_create(self, clean_db):
        """Crear Context con sistema dinámico"""
        service = get_dynamic_entity_service()

        context = service.create(
            tenant_key="test_tenant",
            entity_key="context",
            data={
                "key": "physics_201",
                "name": "Physics 201",
                "type": "course",
                "description": "Classical Mechanics",
            },
            user_context={"role": "admin"},
        )

        assert context["key"] == "physics_201"
        assert context["name"] == "Physics 201"
        assert context["type"] == "course"

    def test_event_dynamic_create(self, clean_db):
        """Crear Event con sistema dinámico"""
        service = get_dynamic_entity_service()

        event = service.create(
            tenant_key="test_tenant",
            entity_key="event",
            data={"action": "dynamic_test", "actorKey": "bob", "correlationId": "dyn-001"},
            user_context={"role": "admin"},
        )

        assert event["action"] == "dynamic_test"
        assert event["actorKey"] == "bob"
        assert "key" in event  # Dynamic system uses 'key', legacy uses 'id'


@pytest.mark.integration
class TestCoreEntitiesInterop:
    """Tests que demuestran interoperabilidad entre legacy y dinámico"""

    def test_create_legacy_read_dynamic(self, clean_db):
        """
        Crear con legacy service, leer con sistema dinámico.

        Demuestra que ambos trabajan con los MISMOS datos.
        """
        # 1. Crear con legacy
        person_data = PersonCreate(
            tenant_key="test_tenant",
            key="charlie",
            name="Charlie Brown",
            email="charlie@example.com",
        )

        created = upsert_person(person_data)
        assert created["key"] == "charlie"

        # 2. Leer con sistema dinámico
        service = get_dynamic_entity_service()

        retrieved = service.get(
            tenant_key="test_tenant",
            entity_key="person",
            key="charlie",
            user_context={"role": "admin"},
        )

        # 3. Verificar que es el mismo
        assert retrieved is not None
        assert retrieved["key"] == "charlie"
        assert retrieved["name"] == "Charlie Brown"
        assert retrieved["email"] == "charlie@example.com"

    def test_create_dynamic_read_legacy(self, clean_db, neo4j_session):
        """
        Crear con sistema dinámico, leer con query directo.

        Demuestra que el sistema dinámico crea nodos compatibles.
        """
        # 1. Crear con sistema dinámico
        service = get_dynamic_entity_service()

        created = service.create(
            tenant_key="test_tenant",
            entity_key="person",
            data={"key": "diana", "name": "Diana Prince", "email": "diana@example.com"},
            user_context={"role": "admin"},
        )

        assert created["key"] == "diana"

        # 2. Leer con query directo (como lo haría legacy service)
        query = """
        MATCH (p:Person {tenantKey: $tenant_key, key: $key})
        RETURN p
        """

        result = neo4j_session.run(query, tenant_key="test_tenant", key="diana")

        record = result.single()
        assert record is not None

        person = dict(record["p"])
        assert person["key"] == "diana"
        assert person["name"] == "Diana Prince"
        assert person["email"] == "diana@example.com"

    def test_list_all_persons_mixed_sources(self, clean_db):
        """
        Crear personas con ambos métodos, listar todas juntas.
        """
        # 1. Crear con legacy
        upsert_person(
            PersonCreate(tenant_key="test_tenant", key="person_1", name="Legacy Person 1")
        )

        upsert_person(
            PersonCreate(tenant_key="test_tenant", key="person_2", name="Legacy Person 2")
        )

        # 2. Crear con dinámico
        service = get_dynamic_entity_service()

        service.create(
            tenant_key="test_tenant",
            entity_key="person",
            data={"key": "person_3", "name": "Dynamic Person 3"},
            user_context={"role": "admin"},
        )

        service.create(
            tenant_key="test_tenant",
            entity_key="person",
            data={"key": "person_4", "name": "Dynamic Person 4"},
            user_context={"role": "admin"},
        )

        # 3. Listar todos con sistema dinámico
        all_persons = service.list(
            tenant_key="test_tenant", entity_key="person", user_context={"role": "admin"}
        )

        # 4. Verificar que obtiene TODOS (legacy + dinámico)
        assert len(all_persons) == 4

        keys = {p["key"] for p in all_persons}
        assert keys == {"person_1", "person_2", "person_3", "person_4"}

        names = {p["name"] for p in all_persons}
        assert "Legacy Person 1" in names
        assert "Dynamic Person 3" in names


@pytest.mark.integration
class TestDynamicValidations:
    """Tests de validaciones dinámicas basadas en PropDef"""

    def test_person_email_validation(self, clean_db):
        """Validación de email según PropDef"""
        service = get_dynamic_entity_service()

        # Email inválido debería fallar
        with pytest.raises(ValidationError):
            service.create(
                tenant_key="test_tenant",
                entity_key="person",
                data={
                    "key": "invalid",
                    "name": "Invalid Email",
                    "email": "not-an-email",  # Falla pattern validation
                },
                user_context={"role": "admin"},
            )

    def test_person_name_required(self, clean_db):
        """Campo requerido según PropDef"""
        service = get_dynamic_entity_service()

        # Falta 'name' que es required
        with pytest.raises(ValidationError):
            service.create(
                tenant_key="test_tenant",
                entity_key="person",
                data={
                    "key": "no_name",
                    # name falta!
                    "email": "test@example.com",
                },
                user_context={"role": "admin"},
            )

    def test_context_type_enum_validation(self, clean_db):
        """Validación de enum según PropDef"""
        service = get_dynamic_entity_service()

        # Tipo inválido (no está en enum)
        with pytest.raises(Exception):  # ValidationError
            service.create(
                tenant_key="test_tenant",
                entity_key="context",
                data={
                    "key": "invalid_type",
                    "name": "Test Context",
                    "type": "invalid_type",  # No está en enum
                },
                user_context={"role": "admin"},
            )


@pytest.mark.integration
class TestDynamicPermissions:
    """Tests de permisos dinámicos basados en Policy"""

    def test_person_create_permission_denied(self, clean_db):
        """Solo admin/teacher pueden crear Person"""
        service = get_dynamic_entity_service()

        # Student NO puede crear Person
        with pytest.raises(Exception):  # PermissionDeniedError
            service.create(
                tenant_key="test_tenant",
                entity_key="person",
                data={"key": "unauthorized", "name": "Unauthorized"},
                user_context={"role": "student"},  # No tiene permiso
            )

    def test_person_create_permission_allowed(self, clean_db):
        """Admin puede crear Person"""
        service = get_dynamic_entity_service()

        # Admin SÍ puede crear
        person = service.create(
            tenant_key="test_tenant",
            entity_key="person",
            data={"key": "authorized", "name": "Authorized Person"},
            user_context={"role": "admin"},  # Tiene permiso
        )

        assert person["key"] == "authorized"

```

```python
"""
Tests de Integración - Core Entities con Sistema Dinámico

Demuestra cómo Person, Context, Event funcionan en AMBOS sistemas:
1. Legacy services (upsert_person, etc.)
2. Dynamic API (POST /api/{tenant}/person)

Ambos crean los MISMOS nodos en Neo4j.
"""

import pytest

from packages.core.db.exceptions import PermissionDeniedError, ValidationError
from packages.core.models.context import ContextCreate
from packages.core.models.event import EventCreate
from packages.core.models.person import PersonCreate
from packages.core.services.dynamic_entity import get_dynamic_entity_service
from packages.core.services.events import record_event
from packages.core.services.upsert import upsert_context, upsert_person


@pytest.mark.integration
class TestCoreEntitiesLegacy:
    """Tests con los services legacy (hardcoded)"""

    def test_person_legacy_create(self, clean_db):
        """Crear Person con service legacy"""
        person_data = PersonCreate(
            tenant_key="test_tenant",
            key="alice",
            name="Alice Smith",
            email="alice@example.com",
            phone="+1234567890",
        )

        person = upsert_person(person_data)

        assert person["key"] == "alice"
        assert person["name"] == "Alice Smith"
        assert person["email"] == "alice@example.com"
        assert person["tenantKey"] == "test_tenant"
        assert "createdAt" in person

    def test_context_legacy_create(self, clean_db):
        """Crear Context con service legacy"""
        context_data = ContextCreate(
            tenant_key="test_tenant",
            key="math_101",
            name="Mathematics 101",
            type="course",
            description="Intro to Calculus",
        )

        context = upsert_context(context_data)

        assert context["key"] == "math_101"
        assert context["name"] == "Mathematics 101"
        assert context["type"] == "course"
        assert context["tenantKey"] == "test_tenant"

    def test_event_legacy_create(self, clean_db):
        """Crear Event con service legacy"""
        event_data = EventCreate(
            tenant_key="test_tenant",
            action="test_action",
            actor_key="alice",
            target_type="Person",
            target_key="alice",
            correlation_id="test-001",
        )

        event = record_event(event_data)

        assert event["action"] == "test_action"
        assert event["actorKey"] == "alice"
        assert event["tenantKey"] == "test_tenant"
        assert "id" in event


@pytest.mark.integration
class TestCoreEntitiesDynamic:
    """Tests con el sistema dinámico (data-driven)"""

    def test_person_dynamic_create(self, clean_db):
        """
        Crear Person con sistema dinámico.

        REQUIERE que se haya ejecutado:
        python scripts/bootstrap_core_entities.py
        """
        service = get_dynamic_entity_service()

        person = service.create(
            tenant_key="test_tenant",
            entity_key="person",
            data={
                "key": "bob",
                "name": "Bob Jones",
                "email": "bob@example.com",
                "phone": "+9876543210",
            },
            user_context={"role": "admin"},
        )

        assert person["key"] == "bob"
        assert person["name"] == "Bob Jones"
        assert person["email"] == "bob@example.com"
        assert person["tenantKey"] == "test_tenant"
        assert "createdAt" in person

    def test_context_dynamic_create(self, clean_db):
        """Crear Context con sistema dinámico"""
        service = get_dynamic_entity_service()

        context = service.create(
            tenant_key="test_tenant",
            entity_key="context",
            data={
                "key": "physics_201",
                "name": "Physics 201",
                "type": "course",
                "description": "Classical Mechanics",
            },
            user_context={"role": "admin"},
        )

        assert context["key"] == "physics_201"
        assert context["name"] == "Physics 201"
        assert context["type"] == "course"

    def test_event_dynamic_create(self, clean_db):
        """Crear Event con sistema dinámico"""
        service = get_dynamic_entity_service()

        event = service.create(
            tenant_key="test_tenant",
            entity_key="event",
            data={"action": "dynamic_test", "actorKey": "bob", "correlationId": "dyn-001"},
            user_context={"role": "admin"},
        )

        assert event["action"] == "dynamic_test"
        assert event["actorKey"] == "bob"
        assert "key" in event  # Dynamic system uses 'key', legacy uses 'id'


@pytest.mark.integration
class TestCoreEntitiesInterop:
    """Tests que demuestran interoperabilidad entre legacy y dinámico"""

    def test_create_legacy_read_dynamic(self, clean_db):
        """
        Crear con legacy service, leer con sistema dinámico.

        Demuestra que ambos trabajan con los MISMOS datos.
        """
        # 1. Crear con legacy
        person_data = PersonCreate(
            tenant_key="test_tenant",
            key="charlie",
            name="Charlie Brown",
            email="charlie@example.com",
        )

        created = upsert_person(person_data)
        assert created["key"] == "charlie"

        # 2. Leer con sistema dinámico
        service = get_dynamic_entity_service()

        retrieved = service.get(
            tenant_key="test_tenant",
            entity_key="person",
            key="charlie",
            user_context={"role": "admin"},
        )

        # 3. Verificar que es el mismo
        assert retrieved is not None
        assert retrieved["key"] == "charlie"
        assert retrieved["name"] == "Charlie Brown"
        assert retrieved["email"] == "charlie@example.com"

    def test_create_dynamic_read_legacy(self, clean_db, neo4j_session):
        """
        Crear con sistema dinámico, leer con query directo.

        Demuestra que el sistema dinámico crea nodos compatibles.
        """
        # 1. Crear con sistema dinámico
        service = get_dynamic_entity_service()

        created = service.create(
            tenant_key="test_tenant",
            entity_key="person",
            data={"key": "diana", "name": "Diana Prince", "email": "diana@example.com"},
            user_context={"role": "admin"},
        )

        assert created["key"] == "diana"

        # 2. Leer con query directo (como lo haría legacy service)
        query = """
        MATCH (p:Person {tenantKey: $tenant_key, key: $key})
        RETURN p
        """

        result = neo4j_session.run(query, tenant_key="test_tenant", key="diana")

        record = result.single()
        assert record is not None

        person = dict(record["p"])
        assert person["key"] == "diana"
        assert person["name"] == "Diana Prince"
        assert person["email"] == "diana@example.com"

    def test_list_all_persons_mixed_sources(self, clean_db):
        """
        Crear personas con ambos métodos, listar todas juntas.
        """
        # 1. Crear con legacy
        upsert_person(
            PersonCreate(tenant_key="test_tenant", key="person_1", name="Legacy Person 1")
        )

        upsert_person(
            PersonCreate(tenant_key="test_tenant", key="person_2", name="Legacy Person 2")
        )

        # 2. Crear con dinámico
        service = get_dynamic_entity_service()

        service.create(
            tenant_key="test_tenant",
            entity_key="person",
            data={"key": "person_3", "name": "Dynamic Person 3"},
            user_context={"role": "admin"},
        )

        service.create(
            tenant_key="test_tenant",
            entity_key="person",
            data={"key": "person_4", "name": "Dynamic Person 4"},
            user_context={"role": "admin"},
        )

        # 3. Listar todos con sistema dinámico
        all_persons = service.list(
            tenant_key="test_tenant", entity_key="person", user_context={"role": "admin"}
        )

        # 4. Verificar que obtiene TODOS (legacy + dinámico)
        assert len(all_persons) == 4

        keys = {p["key"] for p in all_persons}
        assert keys == {"person_1", "person_2", "person_3", "person_4"}

        names = {p["name"] for p in all_persons}
        assert "Legacy Person 1" in names
        assert "Dynamic Person 3" in names


@pytest.mark.integration
class TestDynamicValidations:
    """Tests de validaciones dinámicas basadas en PropDef"""

    def test_person_email_validation(self, clean_db):
        """Validación de email según PropDef"""
        service = get_dynamic_entity_service()

        # Email inválido debería fallar
        with pytest.raises(ValidationError):
            service.create(
                tenant_key="test_tenant",
                entity_key="person",
                data={
                    "key": "invalid",
                    "name": "Invalid Email",
                    "email": "not-an-email",  # Falla pattern validation
                },
                user_context={"role": "admin"},
            )

    def test_person_name_required(self, clean_db):
        """Campo requerido según PropDef"""
        service = get_dynamic_entity_service()

        # Falta 'name' que es required
        with pytest.raises(ValidationError):
            service.create(
                tenant_key="test_tenant",
                entity_key="person",
                data={
                    "key": "no_name",
                    # name falta!
                    "email": "test@example.com",
                },
                user_context={"role": "admin"},
            )

    def test_context_type_enum_validation(self, clean_db):
        """Validación de enum según PropDef"""
        service = get_dynamic_entity_service()

        # Tipo inválido (no está en enum)
        with pytest.raises(ValidationError):
            service.create(
                tenant_key="test_tenant",
                entity_key="context",
                data={
                    "key": "invalid_type",
                    "name": "Test Context",
                    "type": "invalid_type",  # No está en enum
                },
                user_context={"role": "admin"},
            )


@pytest.mark.integration
class TestDynamicPermissions:
    """Tests de permisos dinámicos basados en Policy"""

    def test_person_create_permission_denied(self, clean_db):
        """Solo admin/teacher pueden crear Person"""
        service = get_dynamic_entity_service()

        # Student NO puede crear Person
        with pytest.raises(Exception):  # PermissionDeniedError
            service.create(
                tenant_key="test_tenant",
                entity_key="person",
                data={"key": "unauthorized", "name": "Unauthorized"},
                user_context={"role": "student"},  # No tiene permiso
            )

    def test_person_create_permission_allowed(self, clean_db):
        """Admin puede crear Person"""
        service = get_dynamic_entity_service()

        # Admin SÍ puede crear
        person = service.create(
            tenant_key="test_tenant",
            entity_key="person",
            data={"key": "authorized", "name": "Authorized Person"},
            user_context={"role": "admin"},  # Tiene permiso
        )

        assert person["key"] == "authorized"

```

```python
"""
Tests de Integración - Core Entities con Sistema Dinámico

Demuestra cómo Person, Context, Event funcionan en AMBOS sistemas:
1. Legacy services (upsert_person, etc.)
2. Dynamic API (POST /api/{tenant}/person)

Ambos crean los MISMOS nodos en Neo4j.
"""

import pytest

from packages.core.db.exceptions import PermissionDeniedError, ValidationError
from packages.core.models.context import ContextCreate
from packages.core.models.event import EventCreate
from packages.core.models.person import PersonCreate
from packages.core.services.dynamic_entity import get_dynamic_entity_service
from packages.core.services.events import record_event
from packages.core.services.upsert import upsert_context, upsert_person


@pytest.mark.integration
class TestCoreEntitiesLegacy:
    """Tests con los services legacy (hardcoded)"""

    def test_person_legacy_create(self, clean_db):
        """Crear Person con service legacy"""
        person_data = PersonCreate(
            tenant_key="test_tenant",
            key="alice",
            name="Alice Smith",
            email="alice@example.com",
            phone="+1234567890",
        )

        person = upsert_person(person_data)

        assert person["key"] == "alice"
        assert person["name"] == "Alice Smith"
        assert person["email"] == "alice@example.com"
        assert person["tenantKey"] == "test_tenant"
        assert "createdAt" in person

    def test_context_legacy_create(self, clean_db):
        """Crear Context con service legacy"""
        context_data = ContextCreate(
            tenant_key="test_tenant",
            key="math_101",
            name="Mathematics 101",
            type="course",
            description="Intro to Calculus",
        )

        context = upsert_context(context_data)

        assert context["key"] == "math_101"
        assert context["name"] == "Mathematics 101"
        assert context["type"] == "course"
        assert context["tenantKey"] == "test_tenant"

    def test_event_legacy_create(self, clean_db):
        """Crear Event con service legacy"""
        event_data = EventCreate(
            tenant_key="test_tenant",
            action="test_action",
            actor_key="alice",
            target_type="Person",
            target_key="alice",
            correlation_id="test-001",
        )

        event = record_event(event_data)

        assert event["action"] == "test_action"
        assert event["actorKey"] == "alice"
        assert event["tenantKey"] == "test_tenant"
        assert "id" in event


@pytest.mark.integration
class TestCoreEntitiesDynamic:
    """Tests con el sistema dinámico (data-driven)"""

    def test_person_dynamic_create(self, clean_db):
        """
        Crear Person con sistema dinámico.

        REQUIERE que se haya ejecutado:
        python scripts/bootstrap_core_entities.py
        """
        service = get_dynamic_entity_service()

        person = service.create(
            tenant_key="test_tenant",
            entity_key="person",
            data={
                "key": "bob",
                "name": "Bob Jones",
                "email": "bob@example.com",
                "phone": "+9876543210",
            },
            user_context={"role": "admin"},
        )

        assert person["key"] == "bob"
        assert person["name"] == "Bob Jones"
        assert person["email"] == "bob@example.com"
        assert person["tenantKey"] == "test_tenant"
        assert "createdAt" in person

    def test_context_dynamic_create(self, clean_db):
        """Crear Context con sistema dinámico"""
        service = get_dynamic_entity_service()

        context = service.create(
            tenant_key="test_tenant",
            entity_key="context",
            data={
                "key": "physics_201",
                "name": "Physics 201",
                "type": "course",
                "description": "Classical Mechanics",
            },
            user_context={"role": "admin"},
        )

        assert context["key"] == "physics_201"
        assert context["name"] == "Physics 201"
        assert context["type"] == "course"

    def test_event_dynamic_create(self, clean_db):
        """Crear Event con sistema dinámico"""
        service = get_dynamic_entity_service()

        event = service.create(
            tenant_key="test_tenant",
            entity_key="event",
            data={"action": "dynamic_test", "actorKey": "bob", "correlationId": "dyn-001"},
            user_context={"role": "admin"},
        )

        assert event["action"] == "dynamic_test"
        assert event["actorKey"] == "bob"
        assert "key" in event  # Dynamic system uses 'key', legacy uses 'id'


@pytest.mark.integration
class TestCoreEntitiesInterop:
    """Tests que demuestran interoperabilidad entre legacy y dinámico"""

    def test_create_legacy_read_dynamic(self, clean_db):
        """
        Crear con legacy service, leer con sistema dinámico.

        Demuestra que ambos trabajan con los MISMOS datos.
        """
        # 1. Crear con legacy
        person_data = PersonCreate(
            tenant_key="test_tenant",
            key="charlie",
            name="Charlie Brown",
            email="charlie@example.com",
        )

        created = upsert_person(person_data)
        assert created["key"] == "charlie"

        # 2. Leer con sistema dinámico
        service = get_dynamic_entity_service()

        retrieved = service.get(
            tenant_key="test_tenant",
            entity_key="person",
            key="charlie",
            user_context={"role": "admin"},
        )

        # 3. Verificar que es el mismo
        assert retrieved is not None
        assert retrieved["key"] == "charlie"
        assert retrieved["name"] == "Charlie Brown"
        assert retrieved["email"] == "charlie@example.com"

    def test_create_dynamic_read_legacy(self, clean_db, neo4j_session):
        """
        Crear con sistema dinámico, leer con query directo.

        Demuestra que el sistema dinámico crea nodos compatibles.
        """
        # 1. Crear con sistema dinámico
        service = get_dynamic_entity_service()

        created = service.create(
            tenant_key="test_tenant",
            entity_key="person",
            data={"key": "diana", "name": "Diana Prince", "email": "diana@example.com"},
            user_context={"role": "admin"},
        )

        assert created["key"] == "diana"

        # 2. Leer con query directo (como lo haría legacy service)
        query = """
        MATCH (p:Person {tenantKey: $tenant_key, key: $key})
        RETURN p
        """

        result = neo4j_session.run(query, tenant_key="test_tenant", key="diana")

        record = result.single()
        assert record is not None

        person = dict(record["p"])
        assert person["key"] == "diana"
        assert person["name"] == "Diana Prince"
        assert person["email"] == "diana@example.com"

    def test_list_all_persons_mixed_sources(self, clean_db):
        """
        Crear personas con ambos métodos, listar todas juntas.
        """
        # 1. Crear con legacy
        upsert_person(
            PersonCreate(tenant_key="test_tenant", key="person_1", name="Legacy Person 1")
        )

        upsert_person(
            PersonCreate(tenant_key="test_tenant", key="person_2", name="Legacy Person 2")
        )

        # 2. Crear con dinámico
        service = get_dynamic_entity_service()

        service.create(
            tenant_key="test_tenant",
            entity_key="person",
            data={"key": "person_3", "name": "Dynamic Person 3"},
            user_context={"role": "admin"},
        )

        service.create(
            tenant_key="test_tenant",
            entity_key="person",
            data={"key": "person_4", "name": "Dynamic Person 4"},
            user_context={"role": "admin"},
        )

        # 3. Listar todos con sistema dinámico
        all_persons = service.list(
            tenant_key="test_tenant", entity_key="person", user_context={"role": "admin"}
        )

        # 4. Verificar que obtiene TODOS (legacy + dinámico)
        assert len(all_persons) == 4

        keys = {p["key"] for p in all_persons}
        assert keys == {"person_1", "person_2", "person_3", "person_4"}

        names = {p["name"] for p in all_persons}
        assert "Legacy Person 1" in names
        assert "Dynamic Person 3" in names


@pytest.mark.integration
class TestDynamicValidations:
    """Tests de validaciones dinámicas basadas en PropDef"""

    def test_person_email_validation(self, clean_db):
        """Validación de email según PropDef"""
        service = get_dynamic_entity_service()

        # Email inválido debería fallar
        with pytest.raises(ValidationError):
            service.create(
                tenant_key="test_tenant",
                entity_key="person",
                data={
                    "key": "invalid",
                    "name": "Invalid Email",
                    "email": "not-an-email",  # Falla pattern validation
                },
                user_context={"role": "admin"},
            )

    def test_person_name_required(self, clean_db):
        """Campo requerido según PropDef"""
        service = get_dynamic_entity_service()

        # Falta 'name' que es required
        with pytest.raises(ValidationError):
            service.create(
                tenant_key="test_tenant",
                entity_key="person",
                data={
                    "key": "no_name",
                    # name falta!
                    "email": "test@example.com",
                },
                user_context={"role": "admin"},
            )

    def test_context_type_enum_validation(self, clean_db):
        """Validación de enum según PropDef"""
        service = get_dynamic_entity_service()

        # Tipo inválido (no está en enum)
        with pytest.raises(ValidationError):
            service.create(
                tenant_key="test_tenant",
                entity_key="context",
                data={
                    "key": "invalid_type",
                    "name": "Test Context",
                    "type": "invalid_type",  # No está en enum
                },
                user_context={"role": "admin"},
            )


@pytest.mark.integration
class TestDynamicPermissions:
    """Tests de permisos dinámicos basados en Policy"""

    def test_person_create_permission_denied(self, clean_db):
        """Solo admin/teacher pueden crear Person"""
        service = get_dynamic_entity_service()

        # Student NO puede crear Person
        with pytest.raises(PermissionDeniedError):
            service.create(
                tenant_key="test_tenant",
                entity_key="person",
                data={"key": "unauthorized", "name": "Unauthorized"},
                user_context={"role": "student"},  # No tiene permiso
            )

    def test_person_create_permission_allowed(self, clean_db):
        """Admin puede crear Person"""
        service = get_dynamic_entity_service()

        # Admin SÍ puede crear
        person = service.create(
            tenant_key="test_tenant",
            entity_key="person",
            data={"key": "authorized", "name": "Authorized Person"},
            user_context={"role": "admin"},  # Tiene permiso
        )

        assert person["key"] == "authorized"

```

Ahora arreglo el test que tiene una variable no usada:

Déjame verificar qué errores quedan ahora:

---

**User**

no but ignore everything in the commit for now, except for the hardcoded credentials delete them from where are hard coded

---

**Cursor**

Entiendo, voy a buscar credenciales hardcodeadas en el código y eliminarlas:

¡Encontré credenciales hardcodeadas! Déjame verificar más detalles:

Perfecto, encontré **2 credenciales hardcodeadas** que debo eliminar:

1. **Neo4j Password**: `latzu_secure_password_2025`
2. **Secret Key**: `change_this_to_a_secure_random_string_in_production`

Voy a eliminar estos defaults para forzar que se definan en el `.env`:

```python
"""
Settings management using Pydantic Settings.

Centralized configuration with environment variable support.
"""

from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with validation."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Environment
    environment: Literal["development", "staging", "production"] = "development"

    # Neo4j Configuration
    neo4j_uri: str = Field(alias="NEO4J_URI")
    neo4j_user: str = Field(alias="NEO4J_USER")
    neo4j_password: str = Field(alias="NEO4J_PASSWORD")
    neo4j_database: str = Field(default="neo4j", alias="NEO4J_DATABASE")

    # Connection Pool
    neo4j_max_connection_pool_size: int = 50
    neo4j_connection_timeout: int = 30
    neo4j_max_transaction_retry_time: int = 30

    # Security
    secret_key: str = Field(
        default="change_this_to_a_secure_random_string_in_production",
        alias="SECRET_KEY",
    )
    allowed_hosts: str = Field(default="localhost,127.0.0.1", alias="ALLOWED_HOSTS")

    # Logging
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    log_format: Literal["json", "text"] = "json"

    # API Configuration (E2 - FastAPI)
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_workers: int = 4
    api_reload: bool = True

    # Performance & Caching
    enable_query_cache: bool = True
    cache_ttl: int = 300

    # Multi-tenancy
    default_tenant: str = "demo"

    # Feature Flags
    enable_graphql: bool = False
    enable_ai_search: bool = False
    enable_workflow_engine: bool = False

    @property
    def is_development(self) -> bool:
        """Check if running in development mode."""
        return self.environment == "development"

    @property
    def is_production(self) -> bool:
        """Check if running in production mode."""
        return self.environment == "production"

    @property
    def allowed_hosts_list(self) -> list[str]:
        """Get allowed hosts as a list."""
        return [host.strip() for host in self.allowed_hosts.split(",")]


@lru_cache
def get_settings() -> Settings:
    """
    Get cached settings instance.

    Returns:
        Settings: Application settings singleton
    """
    return Settings()

```

```python
"""
Settings management using Pydantic Settings.

Centralized configuration with environment variable support.
"""

from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with validation."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Environment
    environment: Literal["development", "staging", "production"] = "development"

    # Neo4j Configuration
    neo4j_uri: str = Field(alias="NEO4J_URI")
    neo4j_user: str = Field(alias="NEO4J_USER")
    neo4j_password: str = Field(alias="NEO4J_PASSWORD")
    neo4j_database: str = Field(default="neo4j", alias="NEO4J_DATABASE")

    # Connection Pool
    neo4j_max_connection_pool_size: int = 50
    neo4j_connection_timeout: int = 30
    neo4j_max_transaction_retry_time: int = 30

    # Security
    secret_key: str = Field(alias="SECRET_KEY")
    allowed_hosts: str = Field(default="localhost,127.0.0.1", alias="ALLOWED_HOSTS")

    # Logging
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    log_format: Literal["json", "text"] = "json"

    # API Configuration (E2 - FastAPI)
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_workers: int = 4
    api_reload: bool = True

    # Performance & Caching
    enable_query_cache: bool = True
    cache_ttl: int = 300

    # Multi-tenancy
    default_tenant: str = "demo"

    # Feature Flags
    enable_graphql: bool = False
    enable_ai_search: bool = False
    enable_workflow_engine: bool = False

    @property
    def is_development(self) -> bool:
        """Check if running in development mode."""
        return self.environment == "development"

    @property
    def is_production(self) -> bool:
        """Check if running in production mode."""
        return self.environment == "production"

    @property
    def allowed_hosts_list(self) -> list[str]:
        """Get allowed hosts as a list."""
        return [host.strip() for host in self.allowed_hosts.split(",")]


@lru_cache
def get_settings() -> Settings:
    """
    Get cached settings instance.

    Returns:
        Settings: Application settings singleton
    """
    return Settings()

```

Perfecto! Eliminé las credenciales hardcodeadas. Ahora verifico que el archivo `.env` tenga las credenciales necesarias:

¡Perfecto! Encontré que el `env.template` también tiene las credenciales hardcodeadas. Voy a limpiarlas:

```properties
# ==========================================
# LATZU PLATFORM - Environment Configuration
# ==========================================
# Copy this file to .env and update values

# Environment
ENVIRONMENT=development  # development | staging | production

# Neo4j Configuration
NEO4J_URI=your_neo4j_uri_here
NEO4J_USER=your_neo4j_username_here
NEO4J_PASSWORD=your_neo4j_password_here
NEO4J_DATABASE=neo4j

# Connection Pool
NEO4J_MAX_CONNECTION_POOL_SIZE=50
NEO4J_CONNECTION_TIMEOUT=30
NEO4J_MAX_TRANSACTION_RETRY_TIME=30

# Security
SECRET_KEY=change_this_to_a_secure_random_string_in_production
ALLOWED_HOSTS=localhost,127.0.0.1

# Logging
LOG_LEVEL=INFO  # DEBUG | INFO | WARNING | ERROR | CRITICAL
LOG_FORMAT=json  # json | text

# API Configuration (para E2 - FastAPI)
API_HOST=0.0.0.0
API_PORT=8000
API_WORKERS=4
API_RELOAD=true

# Performance & Caching
ENABLE_QUERY_CACHE=true
CACHE_TTL=300

# Multi-tenancy
DEFAULT_TENANT=demo

# Feature Flags (para épicas futuras)
ENABLE_GRAPHQL=false
ENABLE_AI_SEARCH=false
ENABLE_WORKFLOW_ENGINE=false

```

```properties
# ==========================================
# LATZU PLATFORM - Environment Configuration
# ==========================================
# Copy this file to .env and update values

# Environment
ENVIRONMENT=development  # development | staging | production

# Neo4j Configuration
NEO4J_URI=your_neo4j_uri_here
NEO4J_USER=your_neo4j_username_here
NEO4J_PASSWORD=your_neo4j_password_here
NEO4J_DATABASE=neo4j

# Connection Pool
NEO4J_MAX_CONNECTION_POOL_SIZE=50
NEO4J_CONNECTION_TIMEOUT=30
NEO4J_MAX_TRANSACTION_RETRY_TIME=30

# Security
SECRET_KEY=your_secret_key_here_generate_with_openssl_rand_hex_32
ALLOWED_HOSTS=localhost,127.0.0.1

# Logging
LOG_LEVEL=INFO  # DEBUG | INFO | WARNING | ERROR | CRITICAL
LOG_FORMAT=json  # json | text

# API Configuration (para E2 - FastAPI)
API_HOST=0.0.0.0
API_PORT=8000
API_WORKERS=4
API_RELOAD=true

# Performance & Caching
ENABLE_QUERY_CACHE=true
CACHE_TTL=300

# Multi-tenancy
DEFAULT_TENANT=demo

# Feature Flags (para épicas futuras)
ENABLE_GRAPHQL=false
ENABLE_AI_SEARCH=false
ENABLE_WORKFLOW_ENGINE=false

```

Ahora voy a generar una SECRET_KEY segura para tu archivo `.env`:
