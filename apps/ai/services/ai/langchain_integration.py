"""
LangChain integration for Latzu Platform.

This module provides LangChain wrappers for our existing infrastructure:
- Vertex AI LLM wrapper
- Gemini API wrapper (when using API key)
- Neo4j Graph wrapper

Enables use of LangChain pre-built chains while maintaining
compatibility with existing custom implementations.
"""

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_google_vertexai import VertexAI
from langchain_neo4j import Neo4jGraph

from apps.ai.services.vertex_ai_client import get_vertex_client
from core.db.connection import get_db
from shared.config import get_settings
from shared.logging import get_logger

logger = get_logger(__name__)


def get_langchain_llm(temperature: float = 0.3, max_tokens: int = 2048):
    """
    Get LangChain-compatible LLM using Gemini API or Vertex AI.

    Args:
        temperature: Controls randomness (0.0 = deterministic, 1.0 = creative)
        max_tokens: Maximum tokens in response

    Returns:
        LLM instance compatible with LangChain (ChatGoogleGenerativeAI or VertexAI)

    Raises:
        RuntimeError: If neither Gemini API nor Vertex AI is properly configured
    """
    vertex_client = get_vertex_client()
    settings = get_settings()

    if not vertex_client.is_available():
        logger.warning("AI not configured. LangChain features will fail.")
        logger.info("Set GEMINI_API_KEY or configure Vertex AI in .env to enable")
        raise RuntimeError(
            "AI not configured. Cannot create LangChain LLM. "
            "Please set GEMINI_API_KEY or configure Vertex AI in environment."
        )

    # Check if we're using Gemini API key mode (simpler, no service account needed)
    gemini_api_key = getattr(settings, "gemini_api_key", None) or getattr(
        settings, "ai_api_key", None
    )

    if gemini_api_key:
        # Use Gemini API (simpler, works with just API key)
        logger.info("Using Gemini API for LangChain (API key mode)")
        try:
            llm = ChatGoogleGenerativeAI(
                model=vertex_client.model_name,
                google_api_key=gemini_api_key,
                temperature=temperature,
                max_output_tokens=max_tokens,
            )
            logger.info(f"✅ LangChain LLM initialized: {vertex_client.model_name} (Gemini API)")
            return llm
        except Exception as e:
            logger.error(f"Failed to initialize Gemini API for LangChain: {e}")
            # Fall through to try Vertex AI

    # Try Vertex AI (requires service account credentials)
    project_id = (
        getattr(settings, "vertex_ai_project_id", None)
        or getattr(settings, "google_cloud_project", None)
        or getattr(settings, "gcp_project_id", None)
    )
    location = getattr(settings, "vertex_ai_location", "us-central1")

    if not project_id:
        raise RuntimeError(
            "Neither Gemini API key nor Vertex AI credentials found. "
            "Please set GEMINI_API_KEY in .env for simple setup, or configure "
            "GOOGLE_APPLICATION_CREDENTIALS for Vertex AI."
        )

    try:
        llm = VertexAI(
            model_name=vertex_client.model_name,
            project=project_id,
            location=location,
            temperature=temperature,
            max_output_tokens=max_tokens,
        )

        logger.info(f"✅ LangChain LLM initialized: {vertex_client.model_name} (Vertex AI)")
        return llm

    except Exception as e:
        logger.error(f"Failed to initialize LangChain LLM: {e}")
        raise RuntimeError(
            f"Failed to initialize LangChain LLM: {e}. "
            "If you're using Gemini API, set GEMINI_API_KEY in .env. "
            "For Vertex AI, set GOOGLE_APPLICATION_CREDENTIALS."
        ) from e


def get_neo4j_graph() -> Neo4jGraph:
    """
    Get LangChain-compatible Neo4j graph.

    This provides schema introspection and query execution
    capabilities for LangChain chains like GraphCypherQAChain.

    Returns:
        Neo4jGraph instance

    Raises:
        RuntimeError: If Neo4j connection fails
    """
    # Get connection details from settings
    settings = get_settings()

    # Ensure Neo4j is configured
    db = get_db()  # This will initialize the driver if needed

    try:
        graph = Neo4jGraph(
            url=settings.neo4j_uri,
            username=settings.neo4j_user,
            password=settings.neo4j_password,
        )

        logger.info("✅ LangChain Neo4j Graph initialized")

        # Refresh schema to get current graph structure
        try:
            graph.refresh_schema()
            schema_info = get_graph_schema_info(graph)
            logger.info(
                f"   Schema loaded: {schema_info['node_count']} node types, "
                f"{schema_info['relationship_count']} relationship types"
            )
            logger.debug(f"   Node types: {', '.join(schema_info['node_types'][:10])}")
        except Exception as e:
            logger.warning(f"Could not refresh schema: {e}")

        return graph

    except Exception as e:
        logger.error(f"Failed to initialize Neo4j Graph: {e}")
        raise RuntimeError(f"Failed to initialize Neo4j Graph: {e}") from e


def get_graph_schema_info(graph: Neo4jGraph) -> dict:
    """
    Get detailed schema information from graph.

    Useful for debugging and understanding your graph structure.

    Args:
        graph: Neo4jGraph instance

    Returns:
        Dict with node types, relationships, and properties
    """
    try:
        schema = graph.get_structured_schema

        return {
            "node_types": list(schema.get("node_props", {}).keys()),
            "relationship_types": list(schema.get("rel_props", {}).keys()),
            "node_count": len(schema.get("node_props", {})),
            "relationship_count": len(schema.get("rel_props", {})),
            "node_properties": schema.get("node_props", {}),
            "relationship_properties": schema.get("rel_props", {}),
        }
    except Exception as e:
        logger.error(f"Error getting schema info: {e}")
        return {
            "node_types": [],
            "relationship_types": [],
            "node_count": 0,
            "relationship_count": 0,
            "error": str(e),
        }


def test_langchain_connection() -> dict:
    """
    Test LangChain integrations.

    Returns:
        Dict with test results
    """
    results = {
        "llm": False,
        "neo4j": False,
        "overall": False,
        "errors": [],
    }

    # Test LLM
    try:
        llm = get_langchain_llm()
        results["llm"] = True
        logger.info("✅ LLM connection test passed")
    except Exception as e:
        results["errors"].append(f"LLM: {str(e)}")
        logger.error(f"❌ LLM connection test failed: {e}")

    # Test Neo4j
    try:
        graph = get_neo4j_graph()
        results["neo4j"] = True
        logger.info("✅ Neo4j connection test passed")
    except Exception as e:
        results["errors"].append(f"Neo4j: {str(e)}")
        logger.error(f"❌ Neo4j connection test failed: {e}")

    results["overall"] = results["llm"] and results["neo4j"]

    return results


# Singleton instances (lazy initialization)
_langchain_llm: VertexAI | None = None
_neo4j_graph: Neo4jGraph | None = None


def get_cached_langchain_llm(temperature: float = 0.3) -> VertexAI:
    """
    Get cached LangChain LLM instance (singleton pattern).

    Use this for better performance when reusing the same LLM.
    """
    global _langchain_llm

    if _langchain_llm is None:
        _langchain_llm = get_langchain_llm(temperature=temperature)

    return _langchain_llm


def get_cached_neo4j_graph() -> Neo4jGraph:
    """
    Get cached Neo4j graph instance (singleton pattern).

    Use this for better performance when reusing the same graph.
    """
    global _neo4j_graph

    if _neo4j_graph is None:
        _neo4j_graph = get_neo4j_graph()

    return _neo4j_graph


def reset_cached_instances():
    """
    Reset cached instances (useful for testing).
    """
    global _langchain_llm, _neo4j_graph
    _langchain_llm = None
    _neo4j_graph = None
    logger.info("Reset cached LangChain instances")
