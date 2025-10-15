"""
OAuth Authentication Router - Google OAuth con PKCE

Implementa el flujo de Authorization Code con PKCE para autenticación con Google.
Los datos de usuario se guardan en Neo4j usando el sistema dinámico.
"""

import secrets
from typing import Any
from urllib.parse import urlencode

import httpx
from fastapi import APIRouter, Cookie, HTTPException, Request, Response, status
from fastapi.responses import RedirectResponse

from core.db import get_driver
from shared.config import get_settings
from shared.logging import get_logger
from shared.utils.oauth import (
    create_session_token,
    generate_code_challenge,
    generate_code_verifier,
    generate_state,
    verify_session_token,
)

log = get_logger(__name__)
router = APIRouter()
settings = get_settings()

# Google OAuth endpoints
GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_USERINFO_URL = "https://www.googleapis.com/oauth2/v2/userinfo"

# Session storage (in production, use Redis or DB)
# For now we use a simple dict - replace with Redis in production
_active_oauth_sessions: dict[str, dict[str, Any]] = {}


@router.get("/auth/login")
async def oauth_login(tenant_key: str = "default"):
    """
    Inicia el flujo OAuth de Google.

    Query params:
        tenant_key: Tenant al que pertenecerá el usuario (default: "default")

    Redirige al usuario a Google para autenticación.
    """
    if not settings.google_client_id:
        raise HTTPException(
            status_code=500,
            detail="Google OAuth not configured. Set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET.",
        )

    # Generate PKCE parameters
    code_verifier = generate_code_verifier()
    code_challenge = generate_code_challenge(code_verifier)
    state = generate_state()

    # Store session data (in production use Redis with TTL)
    session_id = secrets.token_urlsafe(32)
    _active_oauth_sessions[session_id] = {
        "code_verifier": code_verifier,
        "state": state,
        "tenant_key": tenant_key,
    }

    # Build authorization URL
    params = {
        "client_id": settings.google_client_id,
        "redirect_uri": settings.google_redirect_uri,
        "response_type": "code",
        "scope": "openid email profile",
        "state": state,
        "code_challenge": code_challenge,
        "code_challenge_method": "S256",
        "access_type": "offline",  # Get refresh token
        "prompt": "consent",  # Force consent to get refresh token
    }

    auth_url = f"{GOOGLE_AUTH_URL}?{urlencode(params)}"

    log.info("oauth_login_initiated", tenant_key=tenant_key)

    # Redirect to Google with session cookie
    response = RedirectResponse(url=auth_url, status_code=302)
    response.set_cookie(
        key="oauth_session",
        value=session_id,
        httponly=True,
        secure=not settings.is_development,  # HTTPS in production
        samesite="lax",
        max_age=600,  # 10 minutes
    )

    return response


@router.get("/auth/callback")
async def oauth_callback(
    request: Request,
    code: str,
    state: str,
    oauth_session: str = Cookie(None),
):
    """
    Callback de Google OAuth.

    Google redirige aquí con el authorization code.
    Intercambiamos el code por tokens y creamos/actualizamos el usuario en Neo4j.
    """
    if not oauth_session or oauth_session not in _active_oauth_sessions:
        log.warning("oauth_callback_invalid_session")
        raise HTTPException(status_code=400, detail="Invalid or expired session")

    session_data = _active_oauth_sessions.pop(oauth_session)

    # Verify state (CSRF protection)
    if state != session_data["state"]:
        log.warning("oauth_callback_state_mismatch")
        raise HTTPException(status_code=400, detail="State mismatch - possible CSRF attack")

    # Exchange authorization code for tokens
    try:
        async with httpx.AsyncClient() as client:
            token_response = await client.post(
                GOOGLE_TOKEN_URL,
                data={
                    "client_id": settings.google_client_id,
                    "client_secret": settings.google_client_secret,
                    "code": code,
                    "code_verifier": session_data["code_verifier"],
                    "grant_type": "authorization_code",
                    "redirect_uri": settings.google_redirect_uri,
                },
            )

            if token_response.status_code != 200:
                log.error("oauth_token_exchange_failed", status=token_response.status_code)
                raise HTTPException(status_code=400, detail="Failed to exchange code for token")

            tokens = token_response.json()
            access_token = tokens.get("access_token")
            refresh_token = tokens.get("refresh_token")  # May be None if not first time

            # Get user info from Google
            userinfo_response = await client.get(
                GOOGLE_USERINFO_URL, headers={"Authorization": f"Bearer {access_token}"}
            )

            if userinfo_response.status_code != 200:
                log.error("oauth_userinfo_failed", status=userinfo_response.status_code)
                raise HTTPException(status_code=400, detail="Failed to get user info")

            userinfo = userinfo_response.json()

    except httpx.HTTPError as e:
        log.error("oauth_http_error", error=str(e))
        raise HTTPException(status_code=500, detail="OAuth authentication failed")

    # Create or update user in Neo4j
    tenant_key = session_data["tenant_key"]
    user_data = await _create_or_update_user(
        tenant_key=tenant_key,
        google_id=userinfo["id"],
        email=userinfo["email"],
        name=userinfo.get("name", userinfo["email"]),
        picture=userinfo.get("picture"),
        access_token=access_token,
        refresh_token=refresh_token,
    )

    # Create session token
    session_token = create_session_token(
        user_data=user_data,
        secret=settings.oauth_session_secret,
    )

    log.info(
        "oauth_login_successful",
        user_key=user_data["key"],
        tenant_key=tenant_key,
        email=userinfo["email"],
    )

    # Redirect to frontend with session cookie
    # In production, redirect to your frontend app
    redirect_url = "/" if settings.is_development else "https://your-frontend-app.com"
    response = RedirectResponse(url=redirect_url, status_code=302)
    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
        secure=not settings.is_development,
        samesite="lax",
        max_age=60 * 60 * 24 * 7,  # 7 days
    )

    # Clear oauth session cookie
    response.delete_cookie("oauth_session")

    return response


@router.post("/auth/logout")
async def logout(response: Response):
    """
    Cierra la sesión del usuario.

    Elimina la cookie de sesión.
    """
    response.delete_cookie("session_token")
    return {"message": "Logged out successfully"}


@router.get("/auth/me")
async def get_current_user_info(session_token: str = Cookie(None)):
    """
    Obtiene información del usuario actual desde el token de sesión.

    Returns:
        User data si está autenticado

    Raises:
        401 si no está autenticado o token inválido
    """
    if not session_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")

    user_data = verify_session_token(session_token, settings.oauth_session_secret)

    if not user_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired session"
        )

    return user_data


async def _create_or_update_user(
    tenant_key: str,
    google_id: str,
    email: str,
    name: str,
    picture: str | None,
    access_token: str,
    refresh_token: str | None,
) -> dict[str, Any]:
    """
    Crea o actualiza un usuario en Neo4j con datos de Google OAuth.

    Estructura en Neo4j:
    - Nodo User con propiedades del usuario
    - Conectado al Tenant correspondiente
    - Almacena tokens OAuth (encriptados en producción)

    Args:
        tenant_key: Tenant al que pertenece el usuario
        google_id: Google user ID (sub)
        email: Email del usuario
        name: Nombre completo
        picture: URL de foto de perfil
        access_token: Google access token
        refresh_token: Google refresh token (puede ser None)

    Returns:
        User data dictionary
    """
    driver = get_driver()

    # Generate user key from email (sanitize)
    user_key = email.split("@")[0].lower().replace(".", "_")

    query = """
    // Asegurar que existe el tenant
    MERGE (t:Tenant {key: $tenant_key})
    ON CREATE SET
        t.name = $tenant_key,
        t.createdAt = datetime()

    // Crear o actualizar usuario OAuth
    MERGE (u:User {tenantKey: $tenant_key, googleId: $google_id})
    ON CREATE SET
        u.key = $user_key,
        u.email = $email,
        u.name = $name,
        u.picture = $picture,
        u.role = 'user',
        u.provider = 'google',
        u.createdAt = datetime(),
        u.lastLoginAt = datetime()
    ON MATCH SET
        u.name = $name,
        u.picture = $picture,
        u.lastLoginAt = datetime(),
        u.updatedAt = datetime()

    // Almacenar tokens OAuth (en producción, encriptar estos valores)
    SET u.accessToken = $access_token

    // Solo actualizar refresh token si se proporciona (primera vez)
    WITH u
    WHERE $refresh_token IS NOT NULL
    SET u.refreshToken = $refresh_token

    // Conectar usuario al tenant
    WITH u, t
    MERGE (u)-[:BELONGS_TO]->(t)

    // Retornar datos del usuario
    RETURN u {
        .key,
        .email,
        .name,
        .picture,
        .role,
        .provider,
        tenant_key: $tenant_key
    } as user
    """

    with driver.session(database=settings.neo4j_database) as session:
        result = session.run(
            query,
            tenant_key=tenant_key,
            google_id=google_id,
            user_key=user_key,
            email=email,
            name=name,
            picture=picture,
            access_token=access_token,
            refresh_token=refresh_token,
        )

        record = result.single()

        if not record:
            log.error("user_creation_failed", email=email, tenant_key=tenant_key)
            raise HTTPException(status_code=500, detail="Failed to create user")

        user_data = record["user"]

        log.info(
            "user_created_or_updated",
            user_key=user_data["key"],
            email=email,
            tenant_key=tenant_key,
        )

        return user_data


# Dependency para proteger endpoints que requieren autenticación
async def require_auth(session_token: str = Cookie(None)) -> dict[str, Any]:
    """
    FastAPI dependency para endpoints protegidos.

    Usage:
        @router.get("/protected")
        async def protected_endpoint(user: dict = Depends(require_auth)):
            return {"message": f"Hello {user['name']}"}
    """
    if not session_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_data = verify_session_token(session_token, settings.oauth_session_secret)

    if not user_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired session",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user_data
