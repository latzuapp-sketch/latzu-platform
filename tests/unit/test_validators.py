"""
Unit tests for validation utilities.
"""

import pytest

from packages.shared.utils.validators import (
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
        """Test valid tenant key formats."""
        assert validate_tenant_key("edu_2024") is True
        assert validate_tenant_key("sales-crm") is True
        assert validate_tenant_key("MyApp123") is True
        assert validate_tenant_key("a" * 50) is True  # Max length

    def test_invalid_tenant_keys(self):
        """Test invalid tenant key formats."""
        # Too short
        assert validate_tenant_key("ab") is False

        # Starts with number
        assert validate_tenant_key("123abc") is False

        # Special characters
        assert validate_tenant_key("app@2024") is False
        assert validate_tenant_key("app.name") is False

        # Too long
        assert validate_tenant_key("a" * 51) is False

        # Empty
        assert validate_tenant_key("") is False

    def test_tenant_key_edge_cases(self):
        """Test edge cases for tenant keys."""
        assert validate_tenant_key("a_b") is True  # Min valid length
        assert validate_tenant_key("A-B-C") is True
        assert validate_tenant_key("App_123-test") is True


@pytest.mark.unit
class TestNodeKeyValidation:
    """Tests for node key validation."""

    def test_valid_node_keys(self):
        """Test valid node key formats."""
        assert validate_node_key("user123") is True
        assert validate_node_key("doc.2024.01") is True
        assert validate_node_key("course-101") is True
        assert validate_node_key("id_with_underscores") is True

    def test_invalid_node_keys(self):
        """Test invalid node key formats."""
        # Special characters not allowed
        assert validate_node_key("key@value") is False
        assert validate_node_key("key/value") is False
        assert validate_node_key("key value") is False  # Spaces

        # Empty
        assert validate_node_key("") is False

    def test_node_key_length_constraints(self):
        """Test node key length validation."""
        # Default: 1-100 characters
        assert validate_node_key("a") is True
        assert validate_node_key("a" * 100) is True
        assert validate_node_key("a" * 101) is False

        # Custom length
        assert validate_node_key("ab", min_length=3) is False
        assert validate_node_key("abc", min_length=3) is True
        assert validate_node_key("a" * 50, max_length=50) is True
        assert validate_node_key("a" * 51, max_length=50) is False
