# 🔐 Configuración de Credenciales AWS

## ¿Dónde Poner las Credenciales?

### Archivo: `.env`

---

## 🏠 Para Desarrollo Local (MinIO)

```bash
# En .env (ya está configurado):

# Usar MinIO local (no AWS)
USE_AWS_S3=false

# MinIO endpoint (Docker)
S3_ENDPOINT=http://localhost:9000

# Bucket name
S3_BUCKET=latzu-data-lake

# Credenciales MinIO (default)
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin

# Region (para compatibilidad)
AWS_REGION=us-east-1
```

**El sistema automáticamente:**
1. ✅ Conecta a MinIO en Docker
2. ✅ Crea el bucket `latzu-data-lake` si no existe
3. ✅ Listo para usar

---

## ☁️ Para Producción (AWS S3)

### Opción 1: Access Keys (Desarrollo/Testing)

```bash
# En .env:

# Usar AWS S3
USE_AWS_S3=true

# Bucket en AWS (debe existir o se creará)
S3_BUCKET=latzu-data-lake-prod

# Region de AWS
AWS_REGION=us-east-1

# Credenciales AWS
AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE
AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY

# NO poner S3_ENDPOINT (usa endpoint de AWS automáticamente)
```

### Opción 2: IAM Role (Recomendado en EC2)

```bash
# En .env:

USE_AWS_S3=true
S3_BUCKET=latzu-data-lake-prod
AWS_REGION=us-east-1

# NO poner AWS_ACCESS_KEY_ID ni AWS_SECRET_ACCESS_KEY
# boto3 usará el IAM Role de la instancia EC2 automáticamente
```

### Opción 3: AWS Profile

```bash
# En .env:

USE_AWS_S3=true
S3_BUCKET=latzu-data-lake-prod
AWS_REGION=us-east-1
AWS_PROFILE=mi-profile  # Usa perfil de ~/.aws/credentials
```

---

## 🪣 Creación Automática de Bucket

### MinIO (Local)

**El sistema automáticamente:**
```python
# Si bucket no existe:
→ Conecta a MinIO (localhost:9000)
→ Crea bucket "latzu-data-lake"
→ Listo para usar ✅
```

No necesitas hacer nada, se crea solo.

### AWS S3

**Opción A: Creación Automática**

```python
# El código intenta crear el bucket si no existe:
→ Si tienes permisos s3:CreateBucket
→ Se crea automáticamente en la region configurada
→ Listo ✅
```

**Opción B: Crear Manualmente (Recomendado)**

```bash
# Via AWS CLI
aws s3 mb s3://latzu-data-lake-prod --region us-east-1

# Via Console
# 1. Ir a https://console.aws.amazon.com/s3/
# 2. "Create bucket"
# 3. Name: latzu-data-lake-prod
# 4. Region: us-east-1
# 5. Create
```

---

## 📝 Tu .env Actual (Ya Configurado)

```bash
# Ya tienes esto configurado ✅:
USE_AWS_S3=false           # Usando MinIO local
S3_ENDPOINT=http://localhost:9000
S3_BUCKET=latzu-data-lake
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin
```

**Esto significa:**
- ✅ Usa MinIO en Docker (no AWS)
- ✅ Bucket se crea automáticamente
- ✅ No necesitas AWS credentials
- ✅ Gratis y local

---

## 🔧 Para Cambiar a AWS S3

Si quieres usar AWS S3 real:

### Paso 1: Obtener Credenciales AWS

**Método A: IAM User**
```bash
# 1. AWS Console → IAM → Users
# 2. Create user: "latzu-s3-user"
# 3. Attach policy: AmazonS3FullAccess (o custom)
# 4. Security credentials → Create access key
# 5. Download CSV con:
#    - Access Key ID
#    - Secret Access Key
```

**Método B: IAM Role (en EC2)**
```bash
# 1. AWS Console → IAM → Roles
# 2. Create role for EC2
# 3. Attach AmazonS3FullAccess
# 4. Attach role a tu EC2 instance
# (No necesitas poner keys en .env)
```

### Paso 2: Actualizar .env

```bash
# Cambiar estas líneas en .env:

USE_AWS_S3=true  # ← Cambiar de false a true

# Añadir credentials (solo si NO usas IAM role):
AWS_ACCESS_KEY_ID=AKIA...
AWS_SECRET_ACCESS_KEY=...

# Opcional: Cambiar bucket
S3_BUCKET=mi-bucket-prod

# Región
AWS_REGION=us-east-1
```

### Paso 3: Reiniciar

```bash
# Reiniciar API para cargar nueva config
# Ctrl+C y luego:
uvicorn apps.api.main:app --reload
```

---

## ✅ Verificación

### Test MinIO Local

```bash
# 1. Verificar MinIO corre
curl http://localhost:9000/minio/health/live

# 2. Test Data Lake
python3 -c "
import sys
sys.path.insert(0, '.')
from apps.ai.services.data_lake import get_data_lake

dl = get_data_lake()
print(f'✓ Using: {'AWS S3' if dl.use_aws else 'MinIO'}')
print(f'✓ Bucket: {dl.bucket}')
print(f'✓ Client initialized: {dl.s3_client is not None}')
"
```

### Test AWS S3 (cuando configures)

```bash
# Test conexión
aws s3 ls s3://tu-bucket --region us-east-1

# Test con boto3
python3 -c "
import boto3
s3 = boto3.client('s3')
buckets = s3.list_buckets()
print('Buckets:', [b['Name'] for b in buckets['Buckets']])
"
```

---

## 🎯 Resumen

### Dónde van las credenciales:

**Archivo:** `.env` (root del proyecto)

### Para MinIO (tu config actual):
```bash
USE_AWS_S3=false
S3_ENDPOINT=http://localhost:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin
```

### Para AWS S3:
```bash
USE_AWS_S3=true
AWS_ACCESS_KEY_ID=AKIA...
AWS_SECRET_ACCESS_KEY=...
AWS_REGION=us-east-1
```

### Creación de bucket:
- **MinIO:** ✅ Automático
- **AWS S3:** ✅ Automático (si tienes permisos) o crear manualmente

---

**Credenciales configuradas en .env, bucket se crea automáticamente.** 🔐✅

