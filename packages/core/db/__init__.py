"""Database connection and transaction management."""

from packages.core.db.connection import (
    close_driver,
    get_driver,
    verify_connectivity,
)
from packages.core.db.exceptions import (
    DatabaseError,
    DuplicateNodeError,
    InvalidPolicyError,
    NodeNotFoundError,
    PermissionDeniedError,
    TenantNotFoundError,
    TransactionError,
    ValidationError,
)
from packages.core.db.session import (
    get_session,
    run_read_query,
    run_transaction,
    run_write_query,
)

__all__ = [
    # Connection
    "get_driver",
    "close_driver",
    "verify_connectivity",
    # Session
    "get_session",
    "run_read_query",
    "run_write_query",
    "run_transaction",
    # Exceptions
    "DatabaseError",
    "NodeNotFoundError",
    "DuplicateNodeError",
    "TenantNotFoundError",
    "InvalidPolicyError",
    "TransactionError",
    "ValidationError",
    "PermissionDeniedError",
]
