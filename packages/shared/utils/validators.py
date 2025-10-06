"""Validation utilities."""

import re
from uuid import UUID


def validate_uuid(value: str) -> bool:
    """
    Validate UUID format.

    Args:
        value: String to validate

    Returns:
        bool: True if valid UUID, False otherwise
    """
    if value is None:
        return False
    try:
        UUID(value)
        return True
    except (ValueError, AttributeError, TypeError):
        return False


def validate_tenant_key(key: str) -> bool:
    """
    Validate tenant key format.

    Rules:
    - 3-50 characters
    - Alphanumeric, underscore, hyphen only
    - Must start with letter

    Args:
        key: Tenant key to validate

    Returns:
        bool: True if valid, False otherwise
    """
    if not key or len(key) < 3 or len(key) > 50:
        return False

    pattern = r"^[a-zA-Z][a-zA-Z0-9_-]*$"
    return bool(re.match(pattern, key))


def validate_node_key(key: str, min_length: int = 1, max_length: int = 100) -> bool:
    """
    Validate node key format.

    Args:
        key: Node key to validate
        min_length: Minimum key length
        max_length: Maximum key length

    Returns:
        bool: True if valid, False otherwise
    """
    if not key or len(key) < min_length or len(key) > max_length:
        return False

    # Allow alphanumeric, underscore, hyphen, dot
    pattern = r"^[a-zA-Z0-9_.-]+$"
    return bool(re.match(pattern, key))
