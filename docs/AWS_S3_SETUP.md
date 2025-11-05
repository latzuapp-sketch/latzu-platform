# 🪣 AWS S3 Configuration Guide

## Configurar Bucket S3 para Data Lake

---

## 🎯 Dos Opciones

### Opción A: MinIO Local (Desarrollo) ⭐ Recomendado para empezar

```bash
# Ya está configurado en docker-compose.pulsar.yml
docker-compose -f docker-compose.pulsar.yml up -d minio

# Credenciales default:
# Access Key: minioadmin
# Secret Key: minioadmin
# Endpoint: http://localhost:9000
```

**En .env:**
```bash
USE_AWS_S3=false
S3_ENDPOINT=http://localhost:9000
S3_BUCKET=latzu-data-lake
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin
```

### Opción B: AWS S3 (Producción)

---

## 🔐 Configurar AWS S3

### Paso 1: Crear Bucket en AWS

```bash
# Via AWS CLI
aws s3 mb s3://latzu-data-lake --region us-east-1

# O via AWS Console:
# 1. Ir a https://console.aws.amazon.com/s3/
# 2. Click "Create bucket"
# 3. Nombre: latzu-data-lake
# 4. Region: us-east-1
# 5. Block public access: Enabled (recomendado)
# 6. Create bucket
```

### Paso 2: Crear IAM User con Permisos

```bash
# 1. Ir a IAM Console
# https://console.aws.amazon.com/iam/

# 2. Users → Add user
# Username: latzu-data-lake-user

# 3. Attach policy (inline policy):
```

**Policy JSON:**
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:PutObject",
        "s3:GetObject",
        "s3:DeleteObject",
        "s3:ListBucket"
      ],
      "Resource": [
        "arn:aws:s3:::latzu-data-lake",
        "arn:aws:s3:::latzu-data-lake/*"
      ]
    }
  ]
}
```

### Paso 3: Generar Access Keys

```bash
# En IAM User → Security credentials
# Click "Create access key"
# Tipo: Application running outside AWS
# Download CSV con:
# - Access Key ID
# - Secret Access Key
```

### Paso 4: Configurar en .env

```bash
# Cambiar a AWS S3
USE_AWS_S3=true

# Bucket name
S3_BUCKET=latzu-data-lake

# Region
AWS_REGION=us-east-1

# Credenciales del IAM User
AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE
AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY

# NO poner S3_ENDPOINT (se usa endpoint de AWS automáticamente)
```

---

## 🔒 Métodos de Autenticación

### Método 1: Access Keys (Más Simple)

**En .env:**
```bash
USE_AWS_S3=true
AWS_ACCESS_KEY_ID=tu-access-key-id
AWS_SECRET_ACCESS_KEY=tu-secret-access-key
```

**Ventajas:**
- Fácil de configurar
- Funciona en cualquier lugar

**Desventajas:**
- Keys en archivo (menos seguro)
- Necesitas rotar keys periódicamente

### Método 2: IAM Role (Recomendado en EC2/ECS)

**En .env:**
```bash
USE_AWS_S3=true
# NO poner AWS_ACCESS_KEY_ID ni AWS_SECRET_ACCESS_KEY
# boto3 usa el IAM role automáticamente
```

**Configurar IAM Role:**
```bash
# 1. Crear IAM Role para EC2
# 2. Attach la policy de S3 (del Paso 2)
# 3. Attach role a tu instancia EC2
# 4. boto3 detecta credenciales automáticamente
```

**Ventajas:**
- Más seguro (no hay keys en archivos)
- Credenciales rotadas automáticamente
- Best practice de AWS

### Método 3: AWS SSO / Temporary Credentials

**En .env:**
```bash
USE_AWS_S3=true
AWS_ACCESS_KEY_ID=ASIAIOSFODNN7EXAMPLE
AWS_SECRET_ACCESS_KEY=temporal-secret
AWS_SESSION_TOKEN=tu-session-token-temporal
```

**Obtener credentials:**
```bash
# Via AWS SSO
aws sso login --profile my-profile
aws configure export-credentials --profile my-profile

# O via assume-role
aws sts assume-role --role-arn arn:aws:iam::123:role/MyRole
```

**Ventajas:**
- Muy seguro
- Credentials temporales (expiran)
- Audit trail completo

---

## 🧪 Verificar Conexión

### Test Local (MinIO)

```python
from apps.ai.services.data_lake import get_data_lake

data_lake = get_data_lake()

# Test write
await data_lake.write_raw_events(
    events=[{"test": "data"}],
    event_type="test"
)

# Si funciona → ✅ MinIO configurado correctamente
```

### Test AWS S3

```bash
# Via AWS CLI (test credenciales)
aws s3 ls s3://latzu-data-lake --region us-east-1

# Via Python
python3 -c "
import boto3
s3 = boto3.client('s3', region_name='us-east-1')
response = s3.list_buckets()
print('✓ Buckets:', [b['Name'] for b in response['Buckets']])
"
```

---

## 🔧 Configuración Completa

### Desarrollo Local

```bash
# .env para desarrollo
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

### Producción AWS

```bash
# .env para producción

# Método 1: Access Keys
USE_AWS_S3=true
S3_BUCKET=latzu-data-lake-prod
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE
AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY

# Método 2: IAM Role (en EC2)
USE_AWS_S3=true
S3_BUCKET=latzu-data-lake-prod
AWS_REGION=us-east-1
# (No poner access keys, usa IAM role)
```

---

## 🛡️ Seguridad Best Practices

### 1. Usar IAM Roles en Producción

```bash
# En EC2/ECS/Lambda
# NO usar access keys en .env
# SÍ usar IAM role attached a la instancia
```

### 2. Principle of Least Privilege

```json
// Solo permisos necesarios
{
  "Action": [
    "s3:PutObject",      // Write
    "s3:GetObject",      // Read
    "s3:ListBucket"      // List
  ]
  // NO dar s3:* (demasiado permiso)
}
```

### 3. Usar AWS Secrets Manager (Avanzado)

```python
# En vez de .env, obtener de Secrets Manager
import boto3

secrets = boto3.client('secretsmanager')
secret = secrets.get_secret_value(SecretId='latzu/s3-credentials')

# Usar secrets en vez de environment variables
```

### 4. Rotar Credenciales

```bash
# Rotar access keys cada 90 días
# Usar temporary credentials cuando sea posible
```

---

## 📊 Costos AWS S3

### Estimaciones

**Desarrollo (bajo volumen):**
```
1,000 eventos/día × 30 días = 30,000 eventos/mes
Tamaño: ~1KB por evento = 30 MB/mes
Costo: $0.02/mes (casi gratis)
```

**Producción (alto volumen):**
```
100,000 eventos/día × 30 días = 3M eventos/mes
Tamaño: ~1KB por evento = 3 GB/mes
Costo: $0.07/mes (storage) + $0.01 (requests) = ~$0.10/mes
```

**Delta Lake (tablas):**
```
Adicional: ~$0.05/mes
Total: ~$0.15/mes (muy económico)
```

---

## ✅ Configuración Recomendada

### Para Desarrollo

```bash
# .env
USE_AWS_S3=false
S3_ENDPOINT=http://localhost:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin
```

**Ventajas:**
- Gratis
- Rápido
- No necesitas cuenta AWS
- Perfecto para testing

### Para Producción

```bash
# .env
USE_AWS_S3=true
S3_BUCKET=latzu-data-lake-prod
AWS_REGION=us-east-1

# En EC2: Usar IAM Role (no poner keys)

# Fuera de EC2: Usar access keys
AWS_ACCESS_KEY_ID=AKIA...
AWS_SECRET_ACCESS_KEY=...
```

**Ventajas:**
- Escalable
- Durable (99.999999999%)
- Integración con servicios AWS
- Backup automático

---

## 🎯 Quick Setup

```bash
# 1. Editar .env
cp env.template .env
# Edita según necesites (MinIO local o AWS S3)

# 2. Si usas MinIO local
docker-compose -f docker-compose.pulsar.yml up -d minio

# 3. Si usas AWS S3
# - Crear bucket en AWS
# - Configurar credentials en .env

# 4. Test
python3 -c "
from apps.ai.services.data_lake import get_data_lake
import asyncio

async def test():
    dl = get_data_lake()
    print('✓ Data Lake initialized')
    print(f'  Using: {'AWS S3' if dl.use_aws else 'MinIO'}')
    print(f'  Bucket: {dl.bucket}')

asyncio.run(test())
"
```

---

**Configuración de S3/MinIO lista.** 🪣✨

