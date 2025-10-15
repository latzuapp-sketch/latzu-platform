# 🔐 Google OAuth Implementation

## Quick Start

1. **Instalar dependencias nuevas**:
```bash
poetry add httpx PyJWT
# o
poetry install
```

2. **Configurar variables de entorno** en `.env`:
```bash
GOOGLE_CLIENT_ID=tu_client_id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=tu_client_secret
GOOGLE_REDIRECT_URI=http://localhost:8000/auth/callback
OAUTH_SESSION_SECRET=$(openssl rand -hex 32)
```

3. **Iniciar API**:
```bash
make api
```

4. **Probar OAuth**:
   - Visita: `http://localhost:8000/docs`
   - Prueba el endpoint: `GET /auth/login?tenant_key=demo`
   - Completa el flujo de Google
   - Verifica tu sesión: `GET /auth/me`

## Endpoints Nuevos

### `GET /auth/login?tenant_key={tenant}`
Inicia el flujo OAuth con Google (con PKCE).

### `GET /auth/callback`
Callback automático de Google (no llamar manualmente).

### `GET /auth/me`
Obtiene información del usuario autenticado.

### `POST /auth/logout`
Cierra la sesión.

## Arquitectura

### Flujo OAuth Completo

```
1. Usuario → /auth/login
   ↓
2. API genera PKCE (code_verifier + code_challenge)
   ↓
3. Redirige a Google con code_challenge
   ↓
4. Google autentica usuario
   ↓
5. Google → /auth/callback con authorization code
   ↓
6. API intercambia code por tokens usando code_verifier (PKCE)
   ↓
7. API obtiene info del usuario desde Google
   ↓
8. API crea/actualiza usuario en Neo4j
   ↓
9. API genera JWT de sesión
   ↓
10. API establece cookie HttpOnly segura
    ↓
11. Usuario redirigido a app con sesión activa ✅
```

### Estructura en Neo4j

```cypher
// Nodo User con OAuth
(u:User {
    tenantKey: "demo",
    key: "john_doe",
    googleId: "1234567890",
    email: "john@example.com",
    name: "John Doe",
    picture: "https://...",
    role: "user",
    provider: "google",
    accessToken: "ya29...",
    refreshToken: "1//0g...",
    createdAt: datetime(),
    lastLoginAt: datetime()
})-[:BELONGS_TO]->(t:Tenant {key: "demo"})
```

## Integración en tus Endpoints

### Antes (mock):
```python
async def get_current_user():
    return {"user_key": "mock", "role": "teacher"}
```

### Después (OAuth real):
```python
from apps.api.routers.auth import require_auth

@router.post("/api/{tenant_key}/{entity_key}")
async def create_entity(
    user: dict = Depends(require_auth)  # ← Real OAuth user
):
    # user contiene:
    # {
    #   "user_key": "john_doe",
    #   "email": "john@example.com",
    #   "name": "John Doe",
    #   "tenant_key": "demo",
    #   "role": "user"
    # }
```

## Seguridad Implementada ✅

- ✅ **PKCE** (Proof Key for Code Exchange)
- ✅ **State parameter** (protección CSRF)
- ✅ **HttpOnly cookies** (tokens no accesibles desde JS)
- ✅ **Secure flag** (HTTPS en producción)
- ✅ **SameSite=Lax** (protección CSRF adicional)
- ✅ **JWT con expiración** (7 días)
- ✅ **Multi-tenancy** (usuarios aislados por tenant)

## Para Producción 🚨

1. **Encriptar tokens en Neo4j**: Usa `cryptography` para encriptar `accessToken` y `refreshToken`
2. **Redis para sesiones OAuth**: Reemplaza `_active_oauth_sessions` dict
3. **HTTPS obligatorio**: Configura `secure=True` en todas las cookies
4. **Rate limiting**: Limita intentos de login
5. **Renovación de tokens**: Implementa refresh token rotation

## Documentación Completa

- 📖 [Guía de Setup Completa](docs/OAUTH_SETUP.md)
- 💻 [Ejemplos de Integración](docs/OAUTH_EXAMPLE.md)

## Troubleshooting

### "redirect_uri_mismatch"
→ Verifica que `GOOGLE_REDIRECT_URI` coincida EXACTAMENTE con Google Console

### Cookie no se envía
→ Usa `credentials: 'include'` en fetch del frontend

### "Invalid session"
→ El token JWT expiró o es inválido, redirigir a `/auth/login`

## Testing

```bash
# 1. Iniciar API
make api

# 2. Abrir navegador
open http://localhost:8000/docs

# 3. Probar login
curl http://localhost:8000/auth/login?tenant_key=demo

# 4. Ver usuarios en Neo4j
docker exec -it latzu_neo4j cypher-shell -u neo4j -p password
> MATCH (u:User {provider: 'google'}) RETURN u;
```

## Multi-Tenancy

Cada usuario pertenece a un tenant específico:

```bash
# Usuario en tenant "edu_demo"
/auth/login?tenant_key=edu_demo

# Usuario en tenant "sales_crm"
/auth/login?tenant_key=sales_crm
```

El `tenant_key` se guarda en Neo4j y en el JWT.

## Next Steps

- [ ] Implementar más providers (GitHub, Microsoft, etc.)
- [ ] Refresh token rotation
- [ ] 2FA
- [ ] SSO corporativo (SAML)
- [ ] Roles y permisos granulares
