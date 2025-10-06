"""
Custom exceptions for database operations.
"""


class DatabaseError(Exception):
    """Base exception for database errors."""

    pass


class NodeNotFoundError(DatabaseError):
    """Raised when a node is not found."""

    def __init__(self, node_type: str, key: str):
        self.node_type = node_type
        self.key = key
        super().__init__(f"{node_type} with key '{key}' not found")


class DuplicateNodeError(DatabaseError):
    """Raised when attempting to create a duplicate node."""

    def __init__(self, node_type: str, key: str):
        self.node_type = node_type
        self.key = key
        super().__init__(f"{node_type} with key '{key}' already exists")


class TenantNotFoundError(DatabaseError):
    """Raised when a tenant is not found."""

    def __init__(self, tenant_key: str):
        self.tenant_key = tenant_key
        super().__init__(f"Tenant '{tenant_key}' not found")


class InvalidPolicyError(DatabaseError):
    """Raised when a policy expression is invalid."""

    def __init__(self, expression: str, reason: str):
        self.expression = expression
        self.reason = reason
        super().__init__(f"Invalid policy expression '{expression}': {reason}")


class TransactionError(DatabaseError):
    """Raised when a transaction fails."""

    pass


class ValidationError(DatabaseError):
    """Raised when data validation fails."""

    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


class PermissionDeniedError(DatabaseError):
    """Raised when a user doesn't have permission to perform an action."""

    def __init__(self, message: str):
        self.message = message
        super().__init__(message)
