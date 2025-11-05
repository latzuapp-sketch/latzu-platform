"""Neo4j database connection management."""

from typing import Any

from neo4j import GraphDatabase

from shared.config import get_settings

_driver = None
_db_instance = None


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


class Database:
    """Helper class for database operations."""

    def __init__(self):
        self.driver = get_driver()

    async def execute_query(self, query: str, parameters: dict[str, Any] | None = None):
        """Execute a Cypher query and return results."""
        try:
            with self.driver.session() as session:
                result = session.run(query, parameters or {})
                records = []
                for record in result:
                    records.append(dict(record))
                return records
        except Exception as e:
            # If Neo4j is not available, log and return empty
            from shared.logging import get_logger
            logger = get_logger(__name__)
            logger.warning(f"Neo4j query failed (DB might not be running): {e}")
            return []


def get_db() -> Database:
    """Get database helper instance."""
    global _db_instance
    if _db_instance is None:
        _db_instance = Database()
    return _db_instance
