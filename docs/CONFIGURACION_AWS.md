    # ⚙️ Configuración Completa - Neo4j Aura + AWS

## Arquitectura de Servicios

```
┌─────────────────────────────────────────────────────────────────┐
│                    SERVICIOS EN DOCKER (Local)                   │
│  • Apache Pulsar (event streaming)                              │
│  • MinIO (S3-compatible storage)                                │
│  • Redis (cache & Celery broker)                                │
│  • Pulsar Manager (UI)                                          │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                    SERVICIOS EN LA NUBE                         │
│  • Neo4j Aura (Graph Database) ⭐                               │
│  • AWS S3 (Data Lake) - Opcional                                │
└─────────────────────────────────────────────────────────────────┘
```

---

## 1️⃣ Configurar Neo4j Aura

### Ya Configurado ✅

Tu Neo4j Aura ya está corriendo. Solo necesitas las credenciales en `.env`:

```bash
# En .env:
NEO4J_URI=neo4j+s://xxxxx.databases.neo4j.io
NEO4J_USER=neo4j
NEO4J_PASSWORD=tu-password-de-aura
```

**Obtener credenciales:**
1. Ir a https://console.neo4j.io
2. Click en tu database
3. Copiar Connection URI
4. Usar password que configuraste

---

## 2️⃣ Configurar MinIO (Docker Local)

### Para Desarrollo ⭐ Recomendado

```bash
# En .env:
USE_AWS_S3=false
S3_ENDPOINT=http://localhost:9000
S3_BUCKET=latzu-data-lake
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin

# Iniciar MinIO
docker-compose -f docker-compose.pulsar.yml up -d minio

# Acceder a console
# http://localhost:9001
# User: minioadmin
# Pass: minioadmin
```

**Ventajas:**
- ✅ Gratis
- ✅ Local y rápido
- ✅ Compatible con S3 API
- ✅ Perfecto para desarrollo

---

## 3️⃣ Migrar a AWS S3 (Producción)

### Cuando Quieras Usar AWS S3 Real

**Paso 1: Crear Bucket**

```bash
# Via AWS CLI
aws s3 mb s3://latzu-data-lake-prod --region us-east-1

# Via Console
# https://console.aws.amazon.com/s3/
```

**Paso 2: Configurar Credentials**

**Opción A: Access Keys (Simple)**
```bash
# En .env:
USE_AWS_S3=true
S3_BUCKET=latzu-data-lake-prod
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=AKIA...
AWS_SECRET_ACCESS_KEY=...
```

**Opción B: IAM Role (Recomendado en EC2)**
```bash
# En .env:
USE_AWS_S3=true
S3_BUCKET=latzu-data-lake-prod
AWS_REGION=us-east-1
# No poner keys - boto3 usa IAM role
```

**Paso 3: Actualizar .env**

```bash
# Cambiar de MinIO a AWS S3
USE_AWS_S3=true  # ← Cambiar esto
```

**Paso 4: Reiniciar Sistema**

```bash
# Reiniciar API para cargar nueva config
uvicorn apps.api.main:app --reload
```

---

## 📋 Configuración Completa Recomendada

### Para Desarrollo

```bash
# .env
ENVIRONMENT=development

# Neo4j Aura (Cloud)
NEO4J_URI=neo4j+s://xxxxx.databases.neo4j.io
NEO4J_PASSWORD=tu-password

# Gemini AI
GEMINI_API_KEY=tu-api-key

# Data Pipeline
ENABLE_DATA_PIPELINE=true

# Pulsar (Docker)
PULSAR_URL=pulsar://localhost:6650

# MinIO (Docker - S3 local)
USE_AWS_S3=false
S3_ENDPOINT=http://localhost:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin

# Redis (Docker)
REDIS_URL=redis://localhost:6379/0
```

### Para Producción

```bash
# .env
ENVIRONMENT=production

# Neo4j Aura (Cloud - mismo)
NEO4J_URI=neo4j+s://xxxxx.databases.neo4j.io
NEO4J_PASSWORD=tu-password

# Gemini AI
GEMINI_API_KEY=tu-api-key

# Data Pipeline
ENABLE_DATA_PIPELINE=true

# Pulsar (puede ser cluster dedicado o AWS MSK)
PULSAR_URL=pulsar://tu-pulsar-cluster:6650

# AWS S3 (Cloud)
USE_AWS_S3=true
S3_BUCKET=latzu-data-lake-prod
AWS_REGION=us-east-1
# Usar IAM Role o access keys

# Redis (puede ser ElastiCache)
REDIS_URL=redis://tu-elasticache:6379/0
```

---

## 🔍 Verificar Configuración

```bash
# Test Neo4j Aura connection
python3 -c "
from core.db.connection import verify_connectivity
if verify_connectivity():
    print('✓ Neo4j Aura connected')
else:
    print('✗ Neo4j Aura connection failed')
"

# Test MinIO (local)
curl http://localhost:9000/minio/health/live

# Test Pulsar
curl http://localhost:8080/admin/v2/brokers/health

# Test complete system
curl http://localhost:8000/health
```

---

## 🚀 Inicio con Neo4j Aura + Docker Local

```bash
# 1. Configurar .env con credenciales de Aura
cp env.example.pulsar .env
# Editar NEO4J_URI con tu Aura instance

# 2. Iniciar servicios Docker (Pulsar + MinIO + Redis)
./START_PULSAR_SYSTEM.sh

# 3. Verificar conexiones
python3 scripts/test_vertex_ai.py

# 4. Usar sistema
./extract_kg.sh arte_guerra.txt -y
```

---

**Configuración híbrida: Neo4j Aura (cloud) + Pulsar/MinIO (Docker local).** ✅

