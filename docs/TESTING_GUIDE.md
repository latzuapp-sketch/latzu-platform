# 🧪 Testing Guide - Sistema Completo

## Tests Comprehensivos del Sistema

Suite completa de tests para verificar que TODO funciona con servicios reales.

---

## ⚡ Quick Test (1 comando)

```bash
./RUN_ALL_TESTS.sh
```

Esto ejecuta **9 tests** que verifican:
1. ✅ Neo4j Aura connection
2. ✅ Gemini AI
3. ✅ Apache Pulsar
4. ✅ MinIO (S3)
5. ✅ Redis
6. ✅ Knowledge Extraction
7. ✅ Chat Service
8. ✅ Personalization Engine
9. ✅ Complete Pipeline Integration

---

## 📋 Pre-requisitos

### 1. Servicios Docker Corriendo

```bash
# Iniciar Pulsar, MinIO, Redis
./START_PULSAR_SYSTEM.sh

# Verificar
docker ps
# Debes ver: latzu-pulsar, latzu-minio, latzu-redis
```

### 2. Configuración .env

```bash
# Debe estar configurado con:
# - Neo4j Aura URI y password
# - Gemini API key
# - Pulsar, MinIO, Redis (localhost)

cat .env | grep -E "NEO4J_URI|GEMINI_API_KEY|PULSAR_URL"
```

---

## 🧪 Tests Individuales

### Test 1: Neo4j Aura

```bash
python3 -c "
import sys
sys.path.insert(0, '.')
from core.db.connection import verify_connectivity

if verify_connectivity():
    print('✅ Neo4j Aura connected')
else:
    print('❌ Connection failed')
"
```

### Test 2: Gemini AI

```bash
python3.12 scripts/test_vertex_ai.py
```

### Test 3: Pulsar

```bash
curl http://localhost:8080/admin/v2/brokers/health
```

### Test 4: MinIO

```bash
curl http://localhost:9000/minio/health/live
```

### Test 5: Suite Completa

```bash
python3.12 tests/test_complete_system.py
```

---

## 📊 Output Esperado

```
╔════════════════════════════════════════════════════════════════════╗
║                                                                    ║
║         🧪 LATZU PLATFORM - COMPLETE SYSTEM TEST SUITE 🧪         ║
║                                                                    ║
╚════════════════════════════════════════════════════════════════════╝

Testing with:
  • Neo4j Aura (cloud)
  • Gemini AI
  • Pulsar (Docker)
  • MinIO (Docker)
  • Redis (Docker)

======================================================================
🧪 Test 1: Neo4j Aura Connection
======================================================================
   Testing Neo4j Aura connection...
   ✓ Connected to Neo4j Aura
   ✓ Write test successful
   ✓ Cleanup successful
✅ PASSED: Neo4j Aura Connection

======================================================================
🧪 Test 2: Gemini AI Connection
======================================================================
   Testing Gemini AI...
   ✓ Gemini client initialized
   ✓ Generation test successful
      Response: Hello there, friend! How are you?
✅ PASSED: Gemini AI Connection

... (continúa para todos los tests)

═══════════════════════════════════════════════════════════════════
📊 TEST RESULTS
═══════════════════════════════════════════════════════════════════
✅ PASS - Neo4j Aura Connection
✅ PASS - Gemini AI Connection
✅ PASS - Pulsar Connection
✅ PASS - MinIO/S3 Connection
✅ PASS - Knowledge Extraction
✅ PASS - Chat Service
✅ PASS - Personalization Engine
✅ PASS - Data Lake Write & Read
✅ PASS - Complete Pipeline Integration

═══════════════════════════════════════════════════════════════════
Total: 9/9 tests passed
Success rate: 100.0%
═══════════════════════════════════════════════════════════════════
```

---

## 🔧 Troubleshooting

### Si falla Neo4j Aura

```bash
# Verificar credenciales en .env
echo $NEO4J_URI
echo $NEO4J_PASSWORD

# Test manual
python3 -c "
from neo4j import GraphDatabase
driver = GraphDatabase.driver(
    'neo4j+s://dbd17c36.databases.neo4j.io',
    auth=('neo4j', 'tu-password')
)
driver.verify_connectivity()
print('✓ OK')
"
```

### Si falla Pulsar/MinIO

```bash
# Verificar que estén corriendo
docker ps | grep -E "pulsar|minio"

# Reiniciar si es necesario
./START_PULSAR_SYSTEM.sh
```

### Si falla Gemini

```bash
# Verificar API key
echo $GEMINI_API_KEY

# Test directo
python3.12 scripts/test_vertex_ai.py
```

---

## 🎯 Tests por Componente

### Backend Dinámico

```bash
# Tests unitarios
pytest tests/unit/

# Tests de integración
pytest tests/integration/
```

### Sistema AI

```bash
# AI Core
python3.12 scripts/test_ai_core.py

# Gemini client
python3.12 scripts/test_vertex_ai.py

# Knowledge extraction
python3.12 tests/test_complete_system.py
```

### Data Pipeline

```bash
# Test Pulsar
curl http://localhost:8080/admin/v2/brokers/health

# Test MinIO
curl http://localhost:9000/minio/health/live

# Test completo
./RUN_ALL_TESTS.sh
```

---

## ✅ Checklist de Verificación

Antes de tests:
- [ ] Docker services running (`docker ps`)
- [ ] .env configured with Aura credentials
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Dependencies pipeline installed (`pip install -r requirements-pulsar.txt`)

Después de tests exitosos:
- [x] Neo4j Aura conectado
- [x] Gemini AI funcionando
- [x] Pulsar recibiendo eventos
- [x] MinIO guardando datos
- [x] Pipeline integrado
- [x] Sistema listo para uso

---

**Suite de tests completa implementada.** 🧪✅

**Ejecuta:** `./RUN_ALL_TESTS.sh`

