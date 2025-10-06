"""
Pytest configuration and shared fixtures.
"""

import pytest
from neo4j import GraphDatabase

from packages.shared.config import get_settings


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
    # Clean test tenant data before test
    # This is safe for Aura because we only delete test_tenant data
    # Note: Most nodes use 'tenantKey' (camelCase), Tenant uses 'key'
    neo4j_session.run(
        """
        MATCH (n)
        WHERE n.tenantKey = 'test_tenant' OR n.key = 'test_tenant'
        DETACH DELETE n
        """
    )

    # Create test_tenant for tests
    neo4j_session.run(
        """
        MERGE (t:Tenant {key: 'test_tenant'})
        SET t.name = 'Test Tenant',
            t.createdAt = coalesce(t.createdAt, datetime()),
            t.updatedAt = datetime()
        """
    )

    # Create basic EntityDef for test_tenant (person, context, event)
    neo4j_session.run(
        """
        MATCH (t:Tenant {key: 'test_tenant'})

        // Person EntityDef
        MERGE (t)-[:DEFINES]->(e:EntityDef {tenantKey: 'test_tenant', key: 'person'})
        SET e.label = 'Person',
            e.icon = '👤',
            e.permissions = '{"create": ["admin"], "read": ["admin"]}',
            e.createdAt = coalesce(e.createdAt, datetime())

        WITH t, e
        MERGE (e)-[:HAS_PROP]->(p1:PropDef {tenantKey: 'test_tenant', entityKey: 'person', key: 'name'})
        SET p1.type = 'string',
            p1.required = true,
            p1.validations = '{}',
            p1.ui = '{"widget": "text-input", "label": "Name", "order": 1}'

        WITH t, e
        MERGE (e)-[:HAS_PROP]->(p2:PropDef {tenantKey: 'test_tenant', entityKey: 'person', key: 'email'})
        SET p2.type = 'string',
            p2.required = false,
            p2.validations = '{"pattern": "^[\\\\w.-]+@[\\\\w.-]+\\\\.[\\\\w]+$"}',
            p2.ui = '{"widget": "email-input", "label": "Email", "order": 2}'

        WITH t, e
        MERGE (e)-[:HAS_PROP]->(p3:PropDef {tenantKey: 'test_tenant', entityKey: 'person', key: 'phone'})
        SET p3.type = 'string',
            p3.required = false,
            p3.validations = '{}',
            p3.ui = '{"widget": "text-input", "label": "Phone", "order": 3}'

        WITH t
        // Context EntityDef
        MERGE (t)-[:DEFINES]->(c:EntityDef {tenantKey: 'test_tenant', key: 'context'})
        SET c.label = 'Context',
            c.icon = '🏢',
            c.permissions = '{"create": ["admin"], "read": ["admin"]}',
            c.createdAt = coalesce(c.createdAt, datetime())

        WITH t, c
        MERGE (c)-[:HAS_PROP]->(c1:PropDef {tenantKey: 'test_tenant', entityKey: 'context', key: 'name'})
        SET c1.type = 'string',
            c1.required = true,
            c1.validations = '{}',
            c1.ui = '{"widget": "text-input", "label": "Name", "order": 1}'

        WITH t, c
        MERGE (c)-[:HAS_PROP]->(c2:PropDef {tenantKey: 'test_tenant', entityKey: 'context', key: 'type'})
        SET c2.type = 'string',
            c2.required = true,
            c2.validations = '{"enum": ["course", "organization", "department", "project", "group"]}',
            c2.ui = '{"widget": "select", "label": "Type", "order": 2}'

        WITH t, c
        MERGE (c)-[:HAS_PROP]->(c3:PropDef {tenantKey: 'test_tenant', entityKey: 'context', key: 'description'})
        SET c3.type = 'string',
            c3.required = false,
            c3.validations = '{}',
            c3.ui = '{"widget": "textarea", "label": "Description", "order": 3}'

        WITH t
        // Event EntityDef
        MERGE (t)-[:DEFINES]->(ev:EntityDef {tenantKey: 'test_tenant', key: 'event'})
        SET ev.label = 'Event',
            ev.icon = '📋',
            ev.permissions = '{"create": ["admin"], "read": ["admin"]}',
            ev.createdAt = coalesce(ev.createdAt, datetime())

        WITH t, ev
        MERGE (ev)-[:HAS_PROP]->(e1:PropDef {tenantKey: 'test_tenant', entityKey: 'event', key: 'action'})
        SET e1.type = 'string',
            e1.required = true,
            e1.validations = '{}',
            e1.ui = '{"widget": "text-input", "label": "Action", "order": 1}'

        WITH t, ev
        MERGE (ev)-[:HAS_PROP]->(e2:PropDef {tenantKey: 'test_tenant', entityKey: 'event', key: 'actorKey'})
        SET e2.type = 'string',
            e2.required = false,
            e2.validations = '{}',
            e2.ui = '{"widget": "text-input", "label": "Actor Key", "order": 2}'

        WITH t, ev
        MERGE (ev)-[:HAS_PROP]->(e3:PropDef {tenantKey: 'test_tenant', entityKey: 'event', key: 'correlationId'})
        SET e3.type = 'string',
            e3.required = false,
            e3.validations = '{}',
            e3.ui = '{"widget": "text-input", "label": "Correlation ID", "order": 3}'
        """
    )

    yield

    # Cleanup after test - delete test tenant data
    neo4j_session.run(
        """
        MATCH (n)
        WHERE n.tenantKey = 'test_tenant' OR n.key = 'test_tenant'
        DETACH DELETE n
        """
    )
