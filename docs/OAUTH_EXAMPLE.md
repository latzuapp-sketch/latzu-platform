# Ejemplo: Integrar OAuth en tus Endpoints

## Reemplazar Mock Auth con OAuth Real

### Antes (con mock):

```python
# apps/api/routers/dynamic.py
async def get_current_user() -> dict[str, Any]:
    """Placeholder for authentication. Replace with real auth."""
    return {
        "user_key": "current_user",
        "role": "teacher",
    }

@router.post("/api/{tenant_key}/{entity_key}")
async def create_entity(
    tenant_key: str,
    entity_key: str,
    data: dict[str, Any],
    user: dict[str, Any] = Depends(get_current_user),
) -> dict[str, Any]:
    # ...
```

### Después (con OAuth real):

```python
# apps/api/routers/dynamic.py
from apps.api.routers.auth import require_auth

# Elimina la función get_current_user mock

@router.post("/api/{tenant_key}/{entity_key}")
async def create_entity(
    tenant_key: str,
    entity_key: str,
    data: dict[str, Any],
    user: dict[str, Any] = Depends(require_auth),  # ← Cambio aquí
) -> dict[str, Any]:
    # user ahora contiene datos reales del JWT:
    # {
    #   "user_key": "john_doe",
    #   "email": "john@example.com",
    #   "name": "John Doe",
    #   "tenant_key": "demo",
    #   "role": "user"
    # }

    # Opcional: Verificar que el tenant coincida
    if user["tenant_key"] != tenant_key:
        raise HTTPException(
            status_code=403,
            detail="Access denied to this tenant"
        )

    # Resto del código sin cambios
    service = get_dynamic_entity_service()
    result = await service.create(
        tenant_key=tenant_key,
        entity_key=entity_key,
        data=data,
        user_context=user,  # Pasa datos reales del usuario
    )
    return result
```

## Endpoints Públicos vs Protegidos

### Endpoint Público (sin auth)

```python
@router.get("/api/public/info")
async def public_info():
    """Anyone can access this."""
    return {"status": "public"}
```

### Endpoint Protegido (requiere login)

```python
from apps.api.routers.auth import require_auth

@router.get("/api/protected/data")
async def protected_data(user: dict = Depends(require_auth)):
    """Only authenticated users can access this."""
    return {"message": f"Hello {user['name']}"}
```

### Endpoint con Validación de Rol

```python
from apps.api.routers.auth import require_auth
from fastapi import HTTPException

async def require_admin(user: dict = Depends(require_auth)) -> dict:
    """Require admin role."""
    if user.get("role") != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )
    return user

@router.delete("/api/admin/users/{user_key}")
async def delete_user(
    user_key: str,
    admin: dict = Depends(require_admin)  # Solo admins
):
    # ...
```

## Frontend: Llamar Endpoints Protegidos

### Fetch API

```javascript
// Login primero
window.location.href = '/auth/login?tenant_key=demo';

// Después del login, las cookies se envían automáticamente
const response = await fetch('/api/demo/person', {
  method: 'POST',
  credentials: 'include',  // ← IMPORTANTE: incluye cookies
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    name: 'John Doe',
    email: 'john@example.com'
  })
});

if (response.status === 401) {
  // No autenticado, redirigir a login
  window.location.href = '/auth/login';
}
```

### Axios

```javascript
import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000',
  withCredentials: true  // ← Incluye cookies automáticamente
});

// Interceptor para manejar 401
api.interceptors.response.use(
  response => response,
  error => {
    if (error.response?.status === 401) {
      window.location.href = '/auth/login';
    }
    return Promise.reject(error);
  }
);

// Usar el API
try {
  const { data } = await api.post('/api/demo/person', {
    name: 'John Doe',
    email: 'john@example.com'
  });
} catch (error) {
  console.error('Error:', error);
}
```

## Verificar Usuario en Neo4j

```cypher
// Ver usuarios OAuth
MATCH (u:User {provider: 'google'})
RETURN u.key, u.email, u.name, u.tenantKey, u.lastLoginAt
ORDER BY u.lastLoginAt DESC

// Ver usuario específico con su tenant
MATCH (u:User {email: 'john@example.com'})-[:BELONGS_TO]->(t:Tenant)
RETURN u, t

// Actualizar rol de usuario
MATCH (u:User {tenantKey: 'demo', key: 'john_doe'})
SET u.role = 'admin'
RETURN u
```

## Testing con Postman/Thunder Client

1. **Login via Browser**:
   - Visita `http://localhost:8000/auth/login?tenant_key=demo`
   - Completa el flujo de Google
   - Las cookies se guardan automáticamente

2. **Exportar Cookie**:
   - Abre DevTools → Application → Cookies
   - Copia el valor de `session_token`

3. **Usar en Postman**:
   - Headers → Cookie: `session_token=eyJ0eXAiOiJKV1QiLCJhbG...`
   - O usa Postman's Cookie Manager

## Ejemplo Completo: Sistema de Roles

```python
# core/services/roles.py
from enum import Enum
from fastapi import HTTPException

class Role(str, Enum):
    ADMIN = "admin"
    TEACHER = "teacher"
    STUDENT = "student"
    USER = "user"

def require_role(*allowed_roles: Role):
    """Decorator to require specific roles."""
    from apps.api.routers.auth import require_auth
    from fastapi import Depends

    async def check_role(user: dict = Depends(require_auth)) -> dict:
        user_role = user.get("role")
        if user_role not in allowed_roles:
            raise HTTPException(
                status_code=403,
                detail=f"Role '{user_role}' not authorized. Required: {allowed_roles}"
            )
        return user

    return check_role

# Usar en routers
from core.services.roles import Role, require_role

@router.post("/api/{tenant_key}/grades")
async def create_grade(
    tenant_key: str,
    data: dict,
    user: dict = Depends(require_role(Role.TEACHER, Role.ADMIN))
):
    """Solo teachers y admins pueden crear calificaciones."""
    # ...

@router.get("/api/{tenant_key}/students")
async def list_students(
    tenant_key: str,
    user: dict = Depends(require_role(Role.TEACHER))
):
    """Solo teachers pueden ver lista de estudiantes."""
    # ...
```

## Actualizar Rol de Usuario en Neo4j

```python
# Endpoint para admins cambiar roles
@router.patch("/api/admin/users/{user_key}/role")
async def update_user_role(
    user_key: str,
    new_role: str,
    admin: dict = Depends(require_admin)
):
    driver = get_driver()

    query = """
    MATCH (u:User {key: $user_key, tenantKey: $tenant_key})
    SET u.role = $new_role, u.updatedAt = datetime()
    RETURN u
    """

    with driver.session(database=settings.neo4j_database) as session:
        result = session.run(
            query,
            user_key=user_key,
            tenant_key=admin["tenant_key"],
            new_role=new_role
        )

        record = result.single()
        if not record:
            raise HTTPException(status_code=404, detail="User not found")

        return {"message": "Role updated", "user": dict(record["u"])}
```
