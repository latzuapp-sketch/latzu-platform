"""Database exceptions."""


class DatabaseError(Exception):
    """Base exception for all database errors."""

    pass


class ConnectionError(DatabaseError):
    """Raised when database connection fails."""

    pass


class QueryError(DatabaseError):
    """Raised when a query execution fails."""

    pass


class TransactionError(DatabaseError):
    """Raised when a transaction fails."""

    pass


class ConstraintViolationError(DatabaseError):
    """Raised when a database constraint is violated."""

    pass


class ValidationError(DatabaseError):
    """Raised when data validation fails."""

    pass


class PermissionDeniedError(DatabaseError):
    """Raised when permission check fails."""

    pass


class InvalidPolicyError(DatabaseError):
    """Raised when a policy expression is invalid."""

    def __init__(self, expression: str, reason: str):
        self.expression = expression
        self.reason = reason
        super().__init__(f"Invalid policy expression '{expression}': {reason}")
