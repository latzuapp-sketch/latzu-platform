"""
Integration tests for Neo4j connection.
"""

import pytest


@pytest.mark.integration
class TestNeo4jConnection:
    """Tests for Neo4j database connection."""

    def test_driver_connection(self, neo4j_driver):
        """Test that driver can connect to Neo4j."""
        assert neo4j_driver is not None

        # Verify connection
        with neo4j_driver.session() as session:
            result = session.run("RETURN 1 as num")
            assert result.single()["num"] == 1

    def test_session_creation(self, neo4j_session):
        """Test session creation and basic query."""
        result = neo4j_session.run("RETURN 'Hello, Neo4j!' as greeting")
        record = result.single()

        assert record is not None
        assert record["greeting"] == "Hello, Neo4j!"

    def test_database_version(self, neo4j_session):
        """Test Neo4j version is 5.x."""
        result = neo4j_session.run(
            "CALL dbms.components() YIELD name, versions, edition "
            "WHERE name = 'Neo4j Kernel' "
            "RETURN versions[0] as version"
        )
        record = result.single()

        assert record is not None
        version = record["version"]
        assert version.startswith("5."), f"Expected Neo4j 5.x, got {version}"

    def test_create_and_delete_node(self, neo4j_session):
        """Test basic CRUD operations."""
        # Create
        create_result = neo4j_session.run(
            """
            CREATE (n:TestNode {key: 'test_123', name: 'Test', test_marker: true})
            RETURN n
            """
        )
        node = create_result.single()["n"]

        assert node["key"] == "test_123"
        assert node["name"] == "Test"

        # Read
        read_result = neo4j_session.run("MATCH (n:TestNode {key: 'test_123'}) RETURN n")
        assert read_result.single() is not None

        # Delete
        neo4j_session.run("MATCH (n:TestNode {key: 'test_123'}) DELETE n")

        # Verify deleted
        verify_result = neo4j_session.run("MATCH (n:TestNode {key: 'test_123'}) RETURN n")
        assert verify_result.single() is None

    def test_transaction_rollback(self, neo4j_driver, settings):
        """Test transaction rollback on error."""
        with neo4j_driver.session(database=settings.neo4j_database) as session:
            try:
                with session.begin_transaction() as tx:
                    tx.run("CREATE (n:TestNode {key: 'rollback_test', test_marker: true})")
                    # Force an error
                    raise Exception("Intentional error for rollback test")
            except Exception:
                pass  # Expected

            # Verify node was NOT created (transaction rolled back)
            result = session.run("MATCH (n:TestNode {key: 'rollback_test'}) RETURN n")
            assert result.single() is None
