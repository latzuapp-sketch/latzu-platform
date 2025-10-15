"""Neo4j database connection management."""

from neo4j import GraphDatabase

from shared.config import get_settings

_driver = None


def get_driver():
    """Get or create Neo4j driver instance."""
    global _driver
    if _driver is None:
        settings = get_settings()
        _driver = GraphDatabase.driver(
            settings.neo4j_uri,
            auth=(settings.neo4j_user, settings.neo4j_password),
            max_connection_pool_size=settings.neo4j_max_connection_pool_size,
            connection_timeout=settings.neo4j_connection_timeout,
            max_transaction_retry_time=settings.neo4j_max_transaction_retry_time,
        )
    return _driver


def close_driver():
    """Close Neo4j driver."""
    global _driver
    if _driver is not None:
        _driver.close()
        _driver = None


def verify_connectivity() -> bool:
    """Verify Neo4j connectivity."""
    try:
        driver = get_driver()
        driver.verify_connectivity()
        return True
    except Exception:
        return False
