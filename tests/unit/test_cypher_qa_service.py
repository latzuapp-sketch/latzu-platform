"""
Tests for Cypher QA Service.

Tests the natural language to Cypher query generation.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock


@pytest.fixture
def mock_llm():
    """Mock LangChain LLM."""
    return Mock()


@pytest.fixture
def mock_graph():
    """Mock Neo4j Graph."""
    graph = Mock()
    graph.get_structured_schema = {
        "node_props": {
            "NarrativeGraph": {},
            "Character": {},
            "TimelineEvent": {},
        },
        "rel_props": {
            "HAS_CHARACTER": {},
            "HAS_EVENT": {},
        }
    }
    return graph


@pytest.fixture
def mock_chain():
    """Mock GraphCypherQAChain."""
    chain = Mock()
    chain.invoke = Mock(return_value={
        "result": "The main characters are Raskolnikov, Sonya, and Porfiry.",
        "intermediate_steps": [{
            "query": "MATCH (ng:NarrativeGraph {graph_id: $graph_id})-[:HAS_CHARACTER]->(c:Character) RETURN c.name"
        }]
    })
    return chain


class TestCypherQAService:
    """Tests for CypherQAService."""

    @patch('apps.ai.services.langchain_integration.get_langchain_llm')
    @patch('apps.ai.services.langchain_integration.get_neo4j_graph')
    @patch('langchain_neo4j.GraphCypherQAChain.from_llm')
    async def test_query_success(self, mock_chain_class, mock_get_graph, mock_get_llm,
                                 mock_llm, mock_graph, mock_chain):
        """Test successful query execution."""
        from apps.ai.services.cypher_qa_service import CypherQAService

        mock_get_llm.return_value = mock_llm
        mock_get_graph.return_value = mock_graph
        mock_chain_class.return_value = mock_chain

        service = CypherQAService()

        result = await service.query(
            question="Who are the main characters?",
            graph_id="test-narrative",
            tenant_id="demo"
        )

        assert result["success"] is True
        assert "Raskolnikov" in result["answer"]
        assert result["generated_cypher"] is not None
        assert result["metadata"]["graph_id"] == "test-narrative"
        assert result["metadata"]["tenant_id"] == "demo"

    @patch('apps.ai.services.langchain_integration.get_langchain_llm')
    @patch('apps.ai.services.langchain_integration.get_neo4j_graph')
    @patch('langchain_neo4j.GraphCypherQAChain.from_llm')
    async def test_query_with_additional_params(self, mock_chain_class, mock_get_graph,
                                                mock_get_llm, mock_llm, mock_graph, mock_chain):
        """Test query with additional parameters."""
        from apps.ai.services.cypher_qa_service import CypherQAService

        mock_get_llm.return_value = mock_llm
        mock_get_graph.return_value = mock_graph
        mock_chain_class.return_value = mock_chain

        service = CypherQAService()

        result = await service.query(
            question="Find events involving this character",
            graph_id="test-narrative",
            tenant_id="demo",
            additional_params={"character_name": "Raskolnikov"}
        )

        assert result["success"] is True

        # Verify invoke was called with additional params
        assert mock_chain.invoke.called
        call_args = mock_chain.invoke.call_args[0][0]
        assert "character_name" in call_args
        assert call_args["character_name"] == "Raskolnikov"

    @patch('apps.ai.services.langchain_integration.get_langchain_llm')
    @patch('apps.ai.services.langchain_integration.get_neo4j_graph')
    @patch('langchain_neo4j.GraphCypherQAChain.from_llm')
    async def test_query_failure(self, mock_chain_class, mock_get_graph,
                                 mock_get_llm, mock_llm, mock_graph):
        """Test query execution failure."""
        from apps.ai.services.cypher_qa_service import CypherQAService

        mock_get_llm.return_value = mock_llm
        mock_get_graph.return_value = mock_graph

        # Make chain raise exception
        failing_chain = Mock()
        failing_chain.invoke = Mock(side_effect=Exception("Cypher generation failed"))
        mock_chain_class.return_value = failing_chain

        service = CypherQAService()

        result = await service.query(
            question="Invalid question",
            graph_id="test-narrative",
            tenant_id="demo"
        )

        assert result["success"] is False
        assert "error" in result
        assert result["generated_cypher"] is None

    @patch('apps.ai.services.cypher_qa_service.get_langchain_llm')
    @patch('apps.ai.services.cypher_qa_service.get_neo4j_graph')
    def test_initialization_success(self, mock_get_graph, mock_get_llm, mock_llm, mock_graph):
        """Test successful service initialization."""
        from apps.ai.services.cypher_qa_service import CypherQAService

        mock_get_llm.return_value = mock_llm
        mock_get_graph.return_value = mock_graph

        service = CypherQAService(temperature=0.3)

        assert service.llm is not None
        assert service.graph is not None
        assert service.cypher_prompt is not None
        mock_get_llm.assert_called_once_with(temperature=0.3, max_tokens=2048)

    @patch('apps.ai.services.cypher_qa_service.get_langchain_llm')
    @patch('apps.ai.services.cypher_qa_service.get_neo4j_graph')
    def test_initialization_failure(self, mock_get_graph, mock_get_llm):
        """Test service initialization failure."""
        from apps.ai.services.cypher_qa_service import CypherQAService

        mock_get_llm.side_effect = RuntimeError("LLM initialization failed")

        with pytest.raises(RuntimeError, match="LLM initialization failed"):
            CypherQAService()

    @patch('apps.ai.services.cypher_qa_service.get_langchain_llm')
    @patch('apps.ai.services.cypher_qa_service.get_neo4j_graph')
    def test_get_example_queries(self, mock_get_graph, mock_get_llm, mock_llm, mock_graph):
        """Test getting example queries."""
        from apps.ai.services.cypher_qa_service import CypherQAService

        mock_get_llm.return_value = mock_llm
        mock_get_graph.return_value = mock_graph

        service = CypherQAService()
        examples = service.get_example_queries()

        assert "narrative_graphs" in examples
        assert "informative_books" in examples
        assert "generic_knowledge_graphs" in examples
        assert isinstance(examples["narrative_graphs"]["examples"], list)
        assert len(examples["narrative_graphs"]["examples"]) > 0


class TestCypherPromptTemplate:
    """Tests for Cypher generation prompt template."""

    def test_prompt_has_required_sections(self):
        """Test that prompt has all required sections."""
        from apps.ai.services.cypher_qa_service import CYPHER_GENERATION_TEMPLATE

        # Check for critical sections
        assert "CRITICAL RULES" in CYPHER_GENERATION_TEMPLATE
        assert "SCHEMA" in CYPHER_GENERATION_TEMPLATE
        assert "EXAMPLE QUERIES" in CYPHER_GENERATION_TEMPLATE
        assert "tenant_id" in CYPHER_GENERATION_TEMPLATE
        assert "graph_id" in CYPHER_GENERATION_TEMPLATE

    def test_prompt_has_examples(self):
        """Test that prompt includes few-shot examples."""
        from apps.ai.services.cypher_qa_service import CYPHER_GENERATION_TEMPLATE

        # Should have multiple examples
        assert CYPHER_GENERATION_TEMPLATE.count("```cypher") >= 5

    def test_prompt_has_placeholders(self):
        """Test that prompt has required placeholders."""
        from apps.ai.services.cypher_qa_service import CYPHER_GENERATION_TEMPLATE

        assert "{schema}" in CYPHER_GENERATION_TEMPLATE


class TestSingleton:
    """Test singleton pattern for service."""

    @patch('apps.ai.services.cypher_qa_service.get_langchain_llm')
    @patch('apps.ai.services.cypher_qa_service.get_neo4j_graph')
    def test_get_cypher_qa_service_singleton(self, mock_get_graph, mock_get_llm):
        """Test that get_cypher_qa_service returns singleton instance."""
        from apps.ai.services.cypher_qa_service import get_cypher_qa_service, _cypher_qa_service
        import apps.ai.services.cypher_qa_service as module

        # Reset singleton
        module._cypher_qa_service = None

        mock_get_llm.return_value = Mock()
        mock_get_graph.return_value = Mock()

        service1 = get_cypher_qa_service()
        service2 = get_cypher_qa_service()

        assert service1 is service2
