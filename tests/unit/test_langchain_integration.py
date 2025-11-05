"""
Tests for LangChain integration layer.

Tests the bridge between Vertex AI/Neo4j and LangChain.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock


@pytest.fixture
def mock_vertex_client():
    """Mock Vertex AI client."""
    client = Mock()
    client.is_available.return_value = True
    client.model_name = "gemini-2.0-flash-exp"
    client.project_id = "test-project"
    client.location = "us-central1"
    return client


@pytest.fixture
def mock_db():
    """Mock database connection."""
    db = Mock()
    db.uri = "bolt://localhost:7687"
    db.username = "neo4j"
    db.password = "password"
    return db


class TestLangChainLLM:
    """Tests for LangChain LLM integration."""

    @patch('apps.ai.services.langchain_integration.get_settings')
    @patch('apps.ai.services.langchain_integration.get_vertex_client')
    @patch('apps.ai.services.langchain_integration.VertexAI')
    def test_get_langchain_llm_success(self, mock_vertex_ai, mock_get_client, mock_get_settings, mock_vertex_client):
        """Test successful LLM initialization."""
        from apps.ai.services.langchain_integration import get_langchain_llm

        # Mock settings
        mock_settings = Mock()
        mock_settings.vertex_ai_project_id = "test-project"
        mock_settings.vertex_ai_location = "us-central1"
        mock_get_settings.return_value = mock_settings

        mock_get_client.return_value = mock_vertex_client
        mock_vertex_ai.return_value = Mock()

        llm = get_langchain_llm(temperature=0.5, max_tokens=1024)

        # Verify VertexAI was called with correct parameters
        mock_vertex_ai.assert_called_once()
        call_kwargs = mock_vertex_ai.call_args.kwargs

        assert call_kwargs['model_name'] == "gemini-2.0-flash-exp"
        assert call_kwargs['project'] == "test-project"
        assert call_kwargs['location'] == "us-central1"
        assert call_kwargs['temperature'] == 0.5
        assert call_kwargs['max_output_tokens'] == 1024

    @patch('apps.ai.services.langchain_integration.get_vertex_client')
    def test_get_langchain_llm_not_configured(self, mock_get_client):
        """Test LLM initialization when Vertex AI not configured."""
        from apps.ai.services.langchain_integration import get_langchain_llm

        mock_client = Mock()
        mock_client.is_available.return_value = False
        mock_get_client.return_value = mock_client

        with pytest.raises(RuntimeError, match="Vertex AI not configured"):
            get_langchain_llm()

    @patch('apps.ai.services.langchain_integration.get_vertex_client')
    @patch('apps.ai.services.langchain_integration.VertexAI')
    def test_get_langchain_llm_default_params(self, mock_vertex_ai, mock_get_client, mock_vertex_client):
        """Test LLM initialization with default parameters."""
        from apps.ai.services.langchain_integration import get_langchain_llm

        mock_get_client.return_value = mock_vertex_client
        mock_vertex_ai.return_value = Mock()

        llm = get_langchain_llm()

        call_kwargs = mock_vertex_ai.call_args.kwargs
        assert call_kwargs['temperature'] == 0.3  # default
        assert call_kwargs['max_output_tokens'] == 2048  # default


class TestNeo4jGraph:
    """Tests for Neo4j Graph integration."""

    @patch('apps.ai.services.langchain_integration.get_settings')
    @patch('apps.ai.services.langchain_integration.get_db')
    @patch('apps.ai.services.langchain_integration.Neo4jGraph')
    def test_get_neo4j_graph_success(self, mock_neo4j_graph, mock_get_db, mock_get_settings, mock_db):
        """Test successful Neo4j graph initialization."""
        from apps.ai.services.langchain_integration import get_neo4j_graph

        # Mock settings
        mock_settings = Mock()
        mock_settings.neo4j_uri = "bolt://localhost:7687"
        mock_settings.neo4j_user = "neo4j"
        mock_settings.neo4j_password = "password"
        mock_get_settings.return_value = mock_settings

        mock_get_db.return_value = mock_db
        mock_graph = Mock()
        mock_graph.refresh_schema = Mock()
        mock_graph.get_structured_schema = {"node_props": {}, "rel_props": {}}
        mock_neo4j_graph.return_value = mock_graph

        graph = get_neo4j_graph()

        # Verify Neo4jGraph was called with correct parameters
        mock_neo4j_graph.assert_called_once_with(
            url="bolt://localhost:7687",
            username="neo4j",
            password="password",
        )

        # Verify schema was refreshed
        mock_graph.refresh_schema.assert_called_once()

    @patch('apps.ai.services.langchain_integration.get_db')
    @patch('apps.ai.services.langchain_integration.Neo4jGraph')
    def test_get_neo4j_graph_connection_failure(self, mock_neo4j_graph, mock_get_db, mock_db):
        """Test Neo4j graph initialization failure."""
        from apps.ai.services.langchain_integration import get_neo4j_graph

        mock_get_db.return_value = mock_db
        mock_neo4j_graph.side_effect = Exception("Connection failed")

        with pytest.raises(RuntimeError, match="Failed to initialize Neo4j Graph"):
            get_neo4j_graph()


class TestSchemaInfo:
    """Tests for schema information extraction."""

    def test_get_graph_schema_info_success(self):
        """Test schema info extraction."""
        from apps.ai.services.langchain_integration import get_graph_schema_info

        mock_graph = Mock()
        mock_graph.get_structured_schema = {
            "node_props": {
                "Movie": {"title": "STRING", "released": "INTEGER"},
                "Person": {"name": "STRING", "born": "INTEGER"},
            },
            "rel_props": {
                "ACTED_IN": {"role": "STRING"},
                "DIRECTED": {},
            }
        }

        info = get_graph_schema_info(mock_graph)

        assert info["node_count"] == 2
        assert info["relationship_count"] == 2
        assert "Movie" in info["node_types"]
        assert "Person" in info["node_types"]
        assert "ACTED_IN" in info["relationship_types"]
        assert "DIRECTED" in info["relationship_types"]

    def test_get_graph_schema_info_error(self):
        """Test schema info extraction with error."""
        from apps.ai.services.langchain_integration import get_graph_schema_info

        mock_graph = Mock()
        mock_graph.get_structured_schema = Mock(side_effect=Exception("Schema error"))

        info = get_graph_schema_info(mock_graph)

        assert info["node_count"] == 0
        assert info["relationship_count"] == 0
        assert "error" in info


class TestCachedInstances:
    """Tests for cached instance management."""

    def test_reset_cached_instances(self):
        """Test resetting cached instances."""
        from apps.ai.services.langchain_integration import (
            reset_cached_instances,
            _langchain_llm,
            _neo4j_graph
        )

        # Reset should not raise error even if instances are None
        reset_cached_instances()

    @patch('apps.ai.services.langchain_integration.get_langchain_llm')
    def test_get_cached_langchain_llm(self, mock_get_llm):
        """Test cached LLM retrieval."""
        from apps.ai.services.langchain_integration import (
            get_cached_langchain_llm,
            reset_cached_instances
        )

        reset_cached_instances()  # Start fresh

        mock_llm = Mock()
        mock_get_llm.return_value = mock_llm

        # First call should create instance
        llm1 = get_cached_langchain_llm()

        # Second call should return cached instance
        llm2 = get_cached_langchain_llm()

        # Should only call get_langchain_llm once
        assert mock_get_llm.call_count == 1
        assert llm1 is llm2  # Same instance

    @patch('apps.ai.services.langchain_integration.get_neo4j_graph')
    def test_get_cached_neo4j_graph(self, mock_get_graph):
        """Test cached graph retrieval."""
        from apps.ai.services.langchain_integration import (
            get_cached_neo4j_graph,
            reset_cached_instances
        )

        reset_cached_instances()  # Start fresh

        mock_graph = Mock()
        mock_get_graph.return_value = mock_graph

        # First call should create instance
        graph1 = get_cached_neo4j_graph()

        # Second call should return cached instance
        graph2 = get_cached_neo4j_graph()

        # Should only call get_neo4j_graph once
        assert mock_get_graph.call_count == 1
        assert graph1 is graph2  # Same instance


class TestConnectionTest:
    """Tests for connection testing functionality."""

    @patch('apps.ai.services.langchain_integration.get_langchain_llm')
    @patch('apps.ai.services.langchain_integration.get_neo4j_graph')
    def test_connection_test_all_success(self, mock_get_graph, mock_get_llm):
        """Test connection test when all succeed."""
        from apps.ai.services.langchain_integration import test_langchain_connection

        mock_get_llm.return_value = Mock()
        mock_get_graph.return_value = Mock()

        results = test_langchain_connection()

        assert results["llm"] is True
        assert results["neo4j"] is True
        assert results["overall"] is True
        assert len(results["errors"]) == 0

    @patch('apps.ai.services.langchain_integration.get_langchain_llm')
    @patch('apps.ai.services.langchain_integration.get_neo4j_graph')
    def test_connection_test_llm_failure(self, mock_get_graph, mock_get_llm):
        """Test connection test when LLM fails."""
        from apps.ai.services.langchain_integration import test_langchain_connection

        mock_get_llm.side_effect = Exception("LLM connection failed")
        mock_get_graph.return_value = Mock()

        results = test_langchain_connection()

        assert results["llm"] is False
        assert results["neo4j"] is True
        assert results["overall"] is False
        assert len(results["errors"]) == 1
        assert "LLM" in results["errors"][0]

    @patch('apps.ai.services.langchain_integration.get_langchain_llm')
    @patch('apps.ai.services.langchain_integration.get_neo4j_graph')
    def test_connection_test_neo4j_failure(self, mock_get_graph, mock_get_llm):
        """Test connection test when Neo4j fails."""
        from apps.ai.services.langchain_integration import test_langchain_connection

        mock_get_llm.return_value = Mock()
        mock_get_graph.side_effect = Exception("Neo4j connection failed")

        results = test_langchain_connection()

        assert results["llm"] is True
        assert results["neo4j"] is False
        assert results["overall"] is False
        assert len(results["errors"]) == 1
        assert "Neo4j" in results["errors"][0]

    @patch('apps.ai.services.langchain_integration.get_langchain_llm')
    @patch('apps.ai.services.langchain_integration.get_neo4j_graph')
    def test_connection_test_all_failure(self, mock_get_graph, mock_get_llm):
        """Test connection test when both fail."""
        from apps.ai.services.langchain_integration import test_langchain_connection

        mock_get_llm.side_effect = Exception("LLM failed")
        mock_get_graph.side_effect = Exception("Neo4j failed")

        results = test_langchain_connection()

        assert results["llm"] is False
        assert results["neo4j"] is False
        assert results["overall"] is False
        assert len(results["errors"]) == 2

