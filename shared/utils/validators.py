"""Validation utilities."""

import re
from uuid import UUID


def validate_email(email: str) -> bool:
    """Validate email format."""
    pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    return bool(re.match(pattern, email))


def validate_url(url: str) -> bool:
    """Validate URL format."""
    pattern = r"^https?://[\w\.-]+(:\d+)?(/.*)?$"
    return bool(re.match(pattern, url))


def validate_uuid(value: str) -> bool:
    """Validate if a string is a valid UUID."""
    if value is None:
        return False
    try:
        UUID(value)
        return True
    except (ValueError, AttributeError, TypeError):
        return False


def validate_tenant_key(key: str) -> bool:
    """
    Validate if a string is a valid tenant key.
    - Must be lowercase alphanumeric or underscore
    - Must start with a letter
    - Length between 3 and 50 characters
    """
    if not isinstance(key, str):
        return False
    if not (3 <= len(key) <= 50):
        return False
    return bool(re.fullmatch(r"^[a-z][a-z0-9_]*$", key))


def validate_node_key(key: str) -> bool:
    """
    Validate if a string is a valid node key.
    - Must be alphanumeric, underscore, or hyphen
    - Length between 1 and 255 characters
    """
    if not isinstance(key, str):
        return False
    if not (1 <= len(key) <= 255):
        return False
    return bool(re.fullmatch(r"^[a-zA-Z0-9_-]+$", key))
