"""
Neo4j driver connection management with retry logic.

Singleton pattern for driver instance with proper lifecycle management.
"""


from neo4j import Driver, GraphDatabase
from neo4j.exceptions import ServiceUnavailable

from packages.shared.config import get_settings
from packages.shared.logging import get_logger

log = get_logger(__name__)

# Global driver instance (singleton)
_driver: Driver | None = None


def get_driver() -> Driver:
    """
    Get or create Neo4j driver instance (singleton).

    Returns:
        Driver: Neo4j driver instance

    Raises:
        ServiceUnavailable: If Neo4j is not reachable
    """
    global _driver

    if _driver is None:
        settings = get_settings()

        try:
            _driver = GraphDatabase.driver(
                settings.neo4j_uri,
                auth=(settings.neo4j_user, settings.neo4j_password),
                max_connection_pool_size=settings.neo4j_max_connection_pool_size,
                connection_timeout=settings.neo4j_connection_timeout,
                max_transaction_retry_time=settings.neo4j_max_transaction_retry_time,
            )

            # Verify connectivity
            _driver.verify_connectivity()

            log.info(
                "neo4j_driver_initialized",
                uri=settings.neo4j_uri,
                database=settings.neo4j_database,
                pool_size=settings.neo4j_max_connection_pool_size,
            )

        except ServiceUnavailable as e:
            log.error(
                "neo4j_connection_failed",
                uri=settings.neo4j_uri,
                error=str(e),
            )
            raise

    return _driver


def close_driver() -> None:
    """
    Close Neo4j driver and cleanup connections.

    Should be called on application shutdown.
    """
    global _driver

    if _driver is not None:
        _driver.close()
        _driver = None
        log.info("neo4j_driver_closed")


def verify_connectivity() -> bool:
    """
    Verify Neo4j connectivity.

    Returns:
        bool: True if connected, False otherwise
    """
    try:
        driver = get_driver()
        driver.verify_connectivity()
        return True
    except Exception as e:
        log.error("neo4j_connectivity_check_failed", error=str(e))
        return False
