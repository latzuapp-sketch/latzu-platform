# Google OAuth Setup Guide

Esta guía te ayudará a configurar Google OAuth en tu aplicación Latzu Platform.

## 1. Configurar Variables de Entorno

Copia tu `.env` desde `env.template` y añade tus credenciales de Google:

```bash
# Google OAuth Configuration
GOOGLE_CLIENT_ID=tu_client_id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=tu_client_secret
GOOGLE_REDIRECT_URI=http://localhost:8000/auth/callback
OAUTH_SESSION_SECRET=genera_un_secreto_random_con_openssl_rand_hex_32
```

### Generar OAUTH_SESSION_SECRET

```bash
openssl rand -hex 32
```

## 2. URLs Autorizadas en Google Console

En tu Google Cloud Console → APIs & Services → Credentials:

### Para Desarrollo (localhost):
- **Authorized redirect URIs**:
  - `http://localhost:8000/auth/callback`
  - `http://127.0.0.1:8000/auth/callback`

- **Authorized JavaScript origins**:
  - `http://localhost:8000`
  - `http://127.0.0.1:8000`

### Para Producción:
- **Authorized redirect URIs**:
  - `https://tu-dominio.com/auth/callback`

- **Authorized JavaScript origins**:
  - `https://tu-dominio.com`

⚠️ **Importante**: Las URIs deben coincidir EXACTAMENTE (esquema, dominio, puerto).

## 3. Instalar Dependencias

```bash
poetry add httpx PyJWT
# o
poetry install
```

## 4. Flujo de Autenticación

### 4.1. Iniciar Login

El usuario hace clic en "Login with Google" en tu frontend:

```javascript
// Frontend
window.location.href = "http://localhost:8000/auth/login?tenant_key=demo";
```

### 4.2. Callback Automático

Google redirige al usuario de vuelta a tu app con un código de autorización.
El endpoint `/auth/callback` automáticamente:

1. ✅ Verifica el state (protección CSRF)
2. ✅ Intercambia el código por tokens usando PKCE
3. ✅ Obtiene información del usuario desde Google
4. ✅ Crea o actualiza el usuario en Neo4j
5. ✅ Genera un JWT de sesión
6. ✅ Establece cookie HttpOnly segura
7. ✅ Redirige al usuario a tu app

### 4.3. Usar la Sesión

Todos los endpoints protegidos reciben automáticamente la sesión vía cookie:

```python
from apps.api.routers.auth import require_auth
from fastapi import Depends

@router.get("/protected")
async def protected_endpoint(user: dict = Depends(require_auth)):
    return {"message": f"Hello {user['name']}"}
```

## 5. Estructura de Datos en Neo4j

### Nodo User

```cypher
CREATE (u:User {
    tenantKey: "demo",
    key: "john_doe",
    googleId: "1234567890",
    email: "john@example.com",
    name: "John Doe",
    picture: "https://lh3.googleusercontent.com/...",
    role: "user",
    provider: "google",
    accessToken: "ya29.a0...",  // Encriptar en producción
    refreshToken: "1//0g...",    // Encriptar en producción
    createdAt: datetime(),
    lastLoginAt: datetime()
})

// Conectado al tenant
(u)-[:BELONGS_TO]->(t:Tenant {key: "demo"})
```

### Propiedades del Usuario

- **tenantKey**: Tenant al que pertenece (multi-tenancy)
- **key**: Identificador único dentro del tenant
- **googleId**: Google User ID (sub claim)
- **email**: Email del usuario
- **name**: Nombre completo
- **picture**: URL de foto de perfil
- **role**: Rol en el sistema (`user`, `admin`, `teacher`, etc.)
- **provider**: Proveedor OAuth (`google`, futuro: `github`, `microsoft`)
- **accessToken**: Token de acceso a Google APIs (⚠️ encriptar en producción)
- **refreshToken**: Token para renovar el access token
- **createdAt**: Fecha de creación
- **lastLoginAt**: Último login

## 6. Endpoints Disponibles

### `GET /auth/login?tenant_key={tenant}`
Inicia el flujo OAuth. Redirige a Google.

**Query params:**
- `tenant_key` (opcional): Tenant al que pertenecerá el usuario (default: "default")

### `GET /auth/callback`
Callback de Google. Maneja automáticamente el intercambio de tokens.

**No lo llames manualmente** - Google redirige aquí automáticamente.

### `GET /auth/me`
Obtiene información del usuario actual.

**Returns:**
```json
{
    "user_key": "john_doe",
    "email": "john@example.com",
    "name": "John Doe",
    "tenant_key": "demo",
    "role": "user",
    "exp": 1234567890,
    "iat": 1234567890
}
```

### `POST /auth/logout`
Cierra la sesión del usuario.

## 7. Seguridad

### Implementado ✅

1. **PKCE (Proof Key for Code Exchange)**: Protege contra interceptación del código
2. **State parameter**: Protección CSRF
3. **HttpOnly cookies**: Tokens no accesibles desde JavaScript
4. **Secure flag**: Cookies solo por HTTPS en producción
5. **SameSite=Lax**: Protección contra CSRF
6. **JWT con expiración**: Tokens expiran en 7 días

### Para Producción 🚨

1. **Encriptar tokens en Neo4j**: No guardes `accessToken` y `refreshToken` en texto plano
2. **Usar Redis para sesiones OAuth**: Reemplaza el diccionario `_active_oauth_sessions`
3. **HTTPS obligatorio**: Configura `secure=True` en cookies
4. **Rate limiting**: Limita intentos de login
5. **Logging de seguridad**: Audita todos los logins
6. **Renovar tokens**: Usa `refreshToken` para obtener nuevos access tokens

## 8. Ejemplo de Integración Frontend

### React/Next.js

```javascript
// Login button
<button onClick={() => window.location.href = '/auth/login?tenant_key=demo'}>
  Login with Google
</button>

// Get current user
const response = await fetch('/auth/me', {
  credentials: 'include' // Importante: incluye cookies
});
const user = await response.json();

// Logout
await fetch('/auth/logout', {
  method: 'POST',
  credentials: 'include'
});
```

### Vue.js

```javascript
// composables/useAuth.js
export const useAuth = () => {
  const login = (tenantKey = 'demo') => {
    window.location.href = `/auth/login?tenant_key=${tenantKey}`;
  };

  const logout = async () => {
    await $fetch('/auth/logout', { method: 'POST' });
  };

  const { data: user } = useFetch('/auth/me');

  return { login, logout, user };
};
```

## 9. Testing

### Test Users

En Google Console, añade "Test Users" para probar en modo desarrollo.

### Probar el flujo completo

1. Inicia tu API: `make api`
2. Visita: `http://localhost:8000/docs`
3. Prueba el endpoint: `GET /auth/login?tenant_key=test_tenant`
4. Completa el flujo de Google
5. Verifica en Neo4j:

```cypher
MATCH (u:User {provider: 'google'})
RETURN u
```

## 10. Troubleshooting

### Error: "redirect_uri_mismatch"
- Verifica que `GOOGLE_REDIRECT_URI` coincida EXACTAMENTE con lo configurado en Google Console
- Incluye el esquema (http/https), dominio y puerto exactos

### Error: "invalid_grant"
- El código de autorización expiró (10 minutos)
- El code_verifier no coincide con code_challenge

### Error: "access_denied"
- El usuario canceló el login
- El usuario no está en la lista de Test Users (modo desarrollo)

### Cookie no se envía
- Asegúrate de usar `credentials: 'include'` en fetch
- Verifica que el dominio de la cookie coincida

## 11. Multi-Tenancy

Cada usuario pertenece a un tenant específico. Puedes tener el mismo email en diferentes tenants:

```cypher
// Usuario en tenant "edu_demo"
(u1:User {tenantKey: "edu_demo", email: "john@example.com"})

// Mismo usuario en tenant "sales_crm"
(u2:User {tenantKey: "sales_crm", email: "john@example.com"})
```

El `tenant_key` se especifica en la URL de login y se guarda en el JWT.

## 12. Próximos Pasos

- [ ] Implementar refresh token rotation
- [ ] Añadir más proveedores OAuth (GitHub, Microsoft)
- [ ] Implementar 2FA
- [ ] Sistema de roles y permisos granulares
- [ ] SSO corporativo (SAML)
