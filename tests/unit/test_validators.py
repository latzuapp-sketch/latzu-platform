"""
Unit tests for validation utilities.
"""

import pytest

from shared.utils.validators import (
    validate_node_key,
    validate_tenant_key,
    validate_uuid,
)


@pytest.mark.unit
class TestUUIDValidation:
    """Tests for UUID validation."""

    def test_valid_uuid(self):
        """Test valid UUID formats."""
        assert validate_uuid("550e8400-e29b-41d4-a716-446655440000") is True
        assert validate_uuid("6ba7b810-9dad-11d1-80b4-00c04fd430c8") is True

    def test_invalid_uuid(self):
        """Test invalid UUID formats."""
        assert validate_uuid("not-a-uuid") is False
        assert validate_uuid("550e8400-e29b-41d4-a716") is False
        assert validate_uuid("") is False
        assert validate_uuid("123") is False

    def test_uuid_with_none(self):
        """Test UUID validation with None."""
        assert validate_uuid(None) is False  # type: ignore


@pytest.mark.unit
class TestTenantKeyValidation:
    """Tests for tenant key validation."""

    def test_valid_tenant_keys(self):
        """Test valid tenant key formats (lowercase, numbers, underscores)."""
        assert validate_tenant_key("edu_2024") is True
        assert validate_tenant_key("sales_crm") is True
        assert validate_tenant_key("myapp123") is True
        assert validate_tenant_key("a" * 50) is True  # Max length

    def test_invalid_tenant_keys(self):
        """Test invalid tenant key formats."""
        # Too short
        assert validate_tenant_key("ab") is False

        # Starts with number
        assert validate_tenant_key("123abc") is False

        # Special characters (only underscores allowed)
        assert validate_tenant_key("app@2024") is False
        assert validate_tenant_key("app.name") is False
        assert validate_tenant_key("app-name") is False  # Hyphens not allowed
        assert validate_tenant_key("AppName") is False  # Uppercase not allowed

        # Too long
        assert validate_tenant_key("a" * 51) is False

        # Empty
        assert validate_tenant_key("") is False

    def test_tenant_key_edge_cases(self):
        """Test edge cases for tenant keys."""
        assert validate_tenant_key("a_b") is True  # Min valid length


@pytest.mark.unit
class TestNodeKeyValidation:
    """Tests for node key validation."""

    def test_valid_node_keys(self):
        """Test valid node key formats."""
        assert validate_node_key("user123") is True
        assert validate_node_key("course-101") is True
        assert validate_node_key("id_with_underscores") is True
        assert validate_node_key("ABC-123") is True

    def test_invalid_node_keys(self):
        """Test invalid node key formats."""
        # Special characters not allowed (except _ and -)
        assert validate_node_key("key@value") is False
        assert validate_node_key("key/value") is False
        assert validate_node_key("key value") is False  # Spaces
        assert validate_node_key("key.value") is False  # Dots not allowed

        # Empty
        assert validate_node_key("") is False

    def test_node_key_length_constraints(self):
        """Test node key length validation."""
        # Default: 1-255 characters
        assert validate_node_key("a") is True
        assert validate_node_key("a" * 255) is True
        assert validate_node_key("a" * 256) is False
