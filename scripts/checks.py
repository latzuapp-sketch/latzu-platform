#!/usr/bin/env python3
"""
Health checks and system verification.

Verifies database connectivity, indexes, and data integrity.
"""

import sys
from typing import Any

from packages.core.db import close_driver, get_driver, verify_connectivity
from packages.shared.config import get_settings
from packages.shared.logging import get_logger, setup_logging

setup_logging()
log = get_logger(__name__)


def check_neo4j_connectivity() -> bool:
    """
    Check Neo4j connectivity.

    Returns:
        bool: True if connected
    """
    log.info("checking_neo4j_connectivity")

    if not verify_connectivity():
        log.error("neo4j_not_reachable")
        return False

    log.info("neo4j_connected")
    return True


def check_neo4j_version() -> dict[str, Any]:
    """
    Get Neo4j version information.

    Returns:
        dict: Version info
    """
    log.info("checking_neo4j_version")

    settings = get_settings()
    driver = get_driver()

    with driver.session(database=settings.neo4j_database) as session:
        result = session.run(
            """
            CALL dbms.components()
            YIELD name, versions, edition
            WHERE name = 'Neo4j Kernel'
            RETURN versions[0] as version, edition
            """
        )
        record = result.single()

        version_info = {
            "version": record["version"],
            "edition": record["edition"],
        }

        log.info("neo4j_version", **version_info)
        return version_info


def check_constraints() -> int:
    """
    Count database constraints.

    Returns:
        int: Number of constraints
    """
    log.info("checking_constraints")

    settings = get_settings()
    driver = get_driver()

    with driver.session(database=settings.neo4j_database) as session:
        result = session.run("SHOW CONSTRAINTS")
        constraints = list(result)

        log.info("constraints_found", count=len(constraints))

        for constraint in constraints:
            log.debug(
                "constraint",
                name=constraint.get("name"),
                type=constraint.get("type"),
            )

        return len(constraints)


def check_indexes() -> int:
    """
    Count database indexes.

    Returns:
        int: Number of indexes
    """
    log.info("checking_indexes")

    settings = get_settings()
    driver = get_driver()

    with driver.session(database=settings.neo4j_database) as session:
        result = session.run("SHOW INDEXES")
        indexes = list(result)

        log.info("indexes_found", count=len(indexes))

        for index in indexes:
            log.debug(
                "index",
                name=index.get("name"),
                type=index.get("type"),
                state=index.get("state"),
            )

        return len(indexes)


def check_node_counts() -> dict[str, int]:
    """
    Count nodes by label.

    Returns:
        dict: Label counts
    """
    log.info("checking_node_counts")

    settings = get_settings()
    driver = get_driver()

    counts = {}

    with driver.session(database=settings.neo4j_database) as session:
        # Get all labels
        result = session.run("CALL db.labels()")
        labels = [record["label"] for record in result]

        # Count nodes for each label
        for label in labels:
            count_result = session.run(f"MATCH (n:{label}) RETURN count(n) as count")
            count = count_result.single()["count"]
            counts[label] = count

    log.info("node_counts", **counts)
    return counts


def check_relationship_counts() -> dict[str, int]:
    """
    Count relationships by type.

    Returns:
        dict: Relationship type counts
    """
    log.info("checking_relationship_counts")

    settings = get_settings()
    driver = get_driver()

    counts = {}

    with driver.session(database=settings.neo4j_database) as session:
        # Get all relationship types
        result = session.run("CALL db.relationshipTypes()")
        types = [record["relationshipType"] for record in result]

        # Count relationships for each type
        for rel_type in types:
            count_result = session.run(f"MATCH ()-[r:{rel_type}]->() RETURN count(r) as count")
            count = count_result.single()["count"]
            counts[rel_type] = count

    log.info("relationship_counts", **counts)
    return counts


def run_all_checks() -> bool:
    """
    Run all health checks.

    Returns:
        bool: True if all checks pass
    """

    try:
        # Check connectivity
        if not check_neo4j_connectivity():
            return False

        # Check version
        version_info = check_neo4j_version()
        if not version_info["version"].startswith("5"):
            log.warning(
                "neo4j_version_unexpected",
                expected="5.x",
                actual=version_info["version"],
            )

        # Check constraints
        constraint_count = check_constraints()
        if constraint_count == 0:
            log.warning("no_constraints_found")

        # Check indexes
        index_count = check_indexes()
        if index_count == 0:
            log.warning("no_indexes_found")

        # Check data
        node_counts = check_node_counts()
        rel_counts = check_relationship_counts()

        # Summary
        log.info(
            "health_check_summary",
            version=version_info["version"],
            constraints=constraint_count,
            indexes=index_count,
            total_nodes=sum(node_counts.values()),
            total_relationships=sum(rel_counts.values()),
        )

        log.info("all_checks_passed")
        return True

    except Exception as e:
        log.error(
            "health_check_failed",
            error=str(e),
            error_type=type(e).__name__,
        )
        return False


def main():
    """Main health check execution."""
    try:
        settings = get_settings()

        log.info(
            "starting_health_checks",
            environment=settings.environment,
            neo4j_uri=settings.neo4j_uri,
        )

        if not run_all_checks():
            log.error("health_checks_failed")
            sys.exit(1)

        log.info("health_checks_completed_successfully")
        sys.exit(0)

    except KeyboardInterrupt:
        log.warning("health_check_interrupted")
        sys.exit(130)

    except Exception as e:
        log.error(
            "health_check_error",
            error=str(e),
            error_type=type(e).__name__,
        )
        sys.exit(1)

    finally:
        close_driver()


if __name__ == "__main__":
    main()
