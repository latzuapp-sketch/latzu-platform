"""OAuth utilities - PKCE and token management."""

import hashlib
import secrets
from base64 import urlsafe_b64encode
from datetime import datetime, timedelta
from typing import Any

import jwt


def generate_code_verifier() -> str:
    """Generate PKCE code verifier (43-128 chars)."""
    return urlsafe_b64encode(secrets.token_bytes(32)).decode("utf-8").rstrip("=")


def generate_code_challenge(verifier: str) -> str:
    """Generate PKCE code challenge from verifier using S256."""
    digest = hashlib.sha256(verifier.encode("utf-8")).digest()
    return urlsafe_b64encode(digest).decode("utf-8").rstrip("=")


def generate_state() -> str:
    """Generate random state for CSRF protection."""
    return secrets.token_urlsafe(32)


def create_session_token(
    user_data: dict[str, Any],
    secret: str,
    expires_in_hours: int = 24 * 7,  # 7 days default
) -> str:
    """
    Create JWT session token for authenticated user.

    Args:
        user_data: User information to encode
        secret: Secret key for signing
        expires_in_hours: Token expiration time

    Returns:
        JWT token string
    """
    payload = {
        "user_key": user_data.get("key"),
        "email": user_data.get("email"),
        "name": user_data.get("name"),
        "tenant_key": user_data.get("tenant_key", "default"),
        "role": user_data.get("role", "user"),
        "exp": datetime.utcnow() + timedelta(hours=expires_in_hours),
        "iat": datetime.utcnow(),
    }
    return jwt.encode(payload, secret, algorithm="HS256")


def verify_session_token(token: str, secret: str) -> dict[str, Any] | None:
    """
    Verify and decode JWT session token.

    Args:
        token: JWT token to verify
        secret: Secret key for verification

    Returns:
        Decoded payload or None if invalid
    """
    try:
        payload = jwt.decode(token, secret, algorithms=["HS256"])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None
