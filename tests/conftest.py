"""
Pytest configuration and shared fixtures.
"""

import pytest
from neo4j import GraphDatabase

from shared.config import get_settings


@pytest.fixture(scope="session")
def settings():
    """Provide settings for tests."""
    return get_settings()


@pytest.fixture(scope="session")
def neo4j_driver(settings):
    """Provide Neo4j driver for tests."""
    driver = GraphDatabase.driver(
        settings.neo4j_uri,
        auth=(settings.neo4j_user, settings.neo4j_password),
    )
    yield driver
    driver.close()


@pytest.fixture(scope="function")
def neo4j_session(neo4j_driver, settings):
    """Provide Neo4j session for each test."""
    with neo4j_driver.session(database=settings.neo4j_database) as session:
        yield session


@pytest.fixture(scope="function")
def clean_db(neo4j_session):
    """Clean database before test."""
    # Clean test tenant entity INSTANCES only (not EntityDefs/PropDefs)
    # This is safe for Aura because we only delete test_tenant data instances
    # Note: Most nodes use 'tenantKey' (camelCase), Tenant uses 'key'
    neo4j_session.run(
        """
        MATCH (n)
        WHERE (n.tenantKey = 'test_tenant' OR n.key = 'test_tenant')
          AND NOT n:EntityDef
          AND NOT n:PropDef
          AND NOT n:Tenant
        DETACH DELETE n
        """
    )

    # Create test_tenant for tests if it doesn't exist
    neo4j_session.run(
        """
        MERGE (t:Tenant {key: 'test_tenant'})
        SET t.name = 'Test Tenant',
            t.createdAt = coalesce(t.createdAt, datetime()),
            t.updatedAt = datetime()
        """
    )

    # Ensure edu_demo tenant exists (for integration tests)
    neo4j_session.run(
        """
        MERGE (t:Tenant {key: 'edu_demo'})
        SET t.name = 'Education Demo',
            t.createdAt = coalesce(t.createdAt, datetime()),
            t.updatedAt = datetime()
        """
    )

    # Note: EntityDefs are created by bootstrap script, not here

    yield

    # Cleanup after test - delete test tenant entity instances only (not EntityDefs)
    neo4j_session.run(
        """
        MATCH (n)
        WHERE (n.tenantKey = 'test_tenant' OR n.tenantKey = 'edu_demo')
          AND NOT n:EntityDef
          AND NOT n:PropDef
          AND NOT n:Tenant
        DETACH DELETE n
        """
    )
