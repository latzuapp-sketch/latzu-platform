"""
Neo4j session management with context managers.

Provides session creation and transaction helpers with proper cleanup.
"""

from collections.abc import Callable, Generator
from contextlib import contextmanager
from typing import Any

from neo4j import ManagedTransaction, Session
from neo4j.exceptions import ServiceUnavailable, TransientError

from packages.core.db.connection import get_driver
from packages.shared.config import get_settings
from packages.shared.logging import get_logger

log = get_logger(__name__)


@contextmanager
def get_session(database: str | None = None) -> Generator[Session, None, None]:
    """
    Get Neo4j session with automatic cleanup.

    Args:
        database: Database name (defaults to config value)

    Yields:
        Session: Neo4j session

    Example:
        >>> with get_session() as session:
        ...     result = session.run("MATCH (n) RETURN count(n)")
    """
    settings = get_settings()
    driver = get_driver()
    db_name = database or settings.neo4j_database

    session = driver.session(database=db_name)

    try:
        yield session
    finally:
        session.close()


def run_read_query(
    query: str,
    parameters: dict[str, Any] | None = None,
    database: str | None = None,
) -> list[dict[str, Any]]:
    """
    Execute a read query and return results.

    Args:
        query: Cypher query
        parameters: Query parameters
        database: Database name

    Returns:
        list: Query results as list of dicts

    Example:
        >>> results = run_read_query(
        ...     "MATCH (p:Person {key: $key}) RETURN p",
        ...     {"key": "john_doe"}
        ... )
    """
    with get_session(database) as session:
        result = session.run(query, parameters or {})
        return [record.data() for record in result]


def run_write_query(
    query: str,
    parameters: dict[str, Any] | None = None,
    database: str | None = None,
) -> list[dict[str, Any]]:
    """
    Execute a write query and return results.

    Args:
        query: Cypher query
        parameters: Query parameters
        database: Database name

    Returns:
        list: Query results as list of dicts
    """
    with get_session(database) as session:
        result = session.run(query, parameters or {})
        return [record.data() for record in result]


def run_transaction(
    tx_function: Callable[[ManagedTransaction], Any],
    database: str | None = None,
    retries: int = 3,
) -> Any:
    """
    Execute a transaction function with retry logic.

    Automatically retries on transient errors.

    Args:
        tx_function: Function that takes a transaction and returns a result
        database: Database name
        retries: Number of retry attempts

    Returns:
        Any: Result from transaction function

    Raises:
        Exception: If all retries fail

    Example:
        >>> def create_person(tx, name):
        ...     result = tx.run(
        ...         "CREATE (p:Person {name: $name}) RETURN p",
        ...         name=name
        ...     )
        ...     return result.single()["p"]
        >>>
        >>> person = run_transaction(
        ...     lambda tx: create_person(tx, "John")
        ... )
    """
    attempt = 0
    last_error = None

    while attempt < retries:
        try:
            with get_session(database) as session:
                return session.execute_write(tx_function)

        except (TransientError, ServiceUnavailable) as e:
            attempt += 1
            last_error = e

            log.warning(
                "transaction_retry",
                attempt=attempt,
                max_retries=retries,
                error=str(e),
            )

            if attempt >= retries:
                log.error(
                    "transaction_failed_after_retries",
                    attempts=attempt,
                    error=str(e),
                )
                raise

        except Exception as e:
            log.error("transaction_failed", error=str(e), error_type=type(e).__name__)
            raise

    # Should never reach here, but for type safety
    if last_error:
        raise last_error
    raise RuntimeError("Transaction failed without error")
