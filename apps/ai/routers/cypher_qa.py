"""
Cypher QA Router - Natural Language Query Endpoints.

This router provides endpoints for querying knowledge graphs
using natural language questions.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
from apps.ai.services.query.cypher_qa_service import get_cypher_qa_service
from shared.logging import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/ai/cypher-qa", tags=["Cypher QA"])


# Request/Response models

class QueryRequest(BaseModel):
    """Request to query a knowledge graph with natural language."""

    question: str = Field(
        ...,
        description="Natural language question about the knowledge graph",
        examples=[
            "Who are the main characters?",
            "What are the key themes?",
            "Show me the timeline of events",
            "What principles are related to leadership?"
        ]
    )
    graph_id: str = Field(
        ...,
        description="ID of the knowledge graph to query"
    )
    tenant_id: str = Field(
        ...,
        description="Tenant ID for data isolation"
    )
    additional_params: Optional[dict] = Field(
        None,
        description="Additional Cypher parameters (optional)",
        examples=[
            {"character_name": "Raskolnikov"},
            {"topic": "business"},
            {"chapter_name": "chapter 3"}
        ]
    )


class QueryResponse(BaseModel):
    """Response from knowledge graph query."""

    question: str = Field(..., description="The original question")
    answer: str = Field(..., description="Natural language answer")
    generated_cypher: Optional[str] = Field(
        None,
        description="Generated Cypher query (for debugging)"
    )
    success: bool = Field(..., description="Whether query succeeded")
    metadata: dict = Field(
        default_factory=dict,
        description="Additional metadata"
    )
    error: Optional[str] = Field(None, description="Error message if failed")


# Endpoints

@router.post("/query", response_model=QueryResponse)
async def query_graph_natural_language(request: QueryRequest):
    """
    Query a knowledge graph using natural language.

    This endpoint uses an LLM to convert your question into a Cypher query,
    executes it against Neo4j, and returns a natural language answer.

    ## Examples

    ### For Narrative Graphs:
    - "Who are the main characters?"
    - "What is the relationship between Raskolnikov and Sonya?"
    - "Show me the timeline of events"
    - "What are the major themes?"

    ### For Informative Books:
    - "What are the main principles in chapter 3?"
    - "Show me principles related to leadership"
    - "What strategies apply to business?"
    - "How are principles connected?"

    ### For Generic Knowledge Graphs:
    - "What entities are related to X?"
    - "Show me relationships involving Y"

    ## Response

    The response includes:
    - **answer**: Natural language answer to your question
    - **generated_cypher**: The Cypher query that was generated (for debugging)
    - **success**: Whether the query succeeded
    - **metadata**: Additional context (graph_id, tenant_id)

    ## Parameters

    You can pass additional parameters in `additional_params` that will be available
    in the generated Cypher query. For example:

    ```json
    {
        "question": "Find events involving this character",
        "graph_id": "my-narrative",
        "tenant_id": "demo",
        "additional_params": {
            "character_name": "Raskolnikov"
        }
    }
    ```
    """
    try:
        logger.info(f"Received cypher-qa query: '{request.question}' for graph {request.graph_id}")

        # Get service instance
        service = get_cypher_qa_service()

        # Execute query
        result = await service.query(
            question=request.question,
            graph_id=request.graph_id,
            tenant_id=request.tenant_id,
            additional_params=request.additional_params
        )

        return QueryResponse(**result)

    except Exception as e:
        logger.error(f"Error in cypher-qa endpoint: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process query: {str(e)}"
        )


@router.get("/health")
async def health_check():
    """
    Health check for Cypher QA service.

    Returns service status and Neo4j schema information.
    """
    try:
        from apps.ai.services.langchain_integration import (
            get_neo4j_graph,
            get_graph_schema_info
        )

        # Test connection
        graph = get_neo4j_graph()
        graph.refresh_schema()

        # Get schema info
        schema_info = get_graph_schema_info(graph)

        return {
            "status": "healthy",
            "service": "cypher_qa",
            "langchain": "connected",
            "neo4j": "connected",
            "schema": {
                "node_types": schema_info["node_count"],
                "relationship_types": schema_info["relationship_count"],
                "sample_nodes": schema_info["node_types"][:10],
            }
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            "status": "unhealthy",
            "service": "cypher_qa",
            "error": str(e)
        }


@router.get("/examples")
async def get_query_examples():
    """
    Get example queries for different graph types.

    Returns example questions you can ask for narrative graphs,
    informative books, and generic knowledge graphs.

    Useful for:
    - Understanding what questions you can ask
    - Testing the service
    - Building user interfaces
    """
    try:
        service = get_cypher_qa_service()
        examples = service.get_example_queries()

        return {
            "examples": examples,
            "tip": "Replace placeholders like [Character] or [topic] with actual values",
            "note": "Use additional_params to pass values like character names or topics"
        }
    except Exception as e:
        logger.error(f"Error getting examples: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get examples: {str(e)}"
        )


@router.get("/schema/{graph_id}")
async def get_graph_schema(graph_id: str, tenant_id: str):
    """
    Get schema information for a specific graph.

    Returns the node types and relationships available in the graph,
    which can help formulate better questions.

    Args:
        graph_id: ID of the knowledge graph
        tenant_id: Tenant ID for isolation
    """
    try:
        from apps.ai.services.langchain_integration import (
            get_neo4j_graph,
            get_graph_schema_info
        )
        from core.db.connection import get_db

        # Get graph type
        db = get_db()

        # Query to get graph type
        query = """
        MATCH (g)
        WHERE g.graph_id = $graph_id AND g.tenant_id = $tenant_id
        RETURN labels(g) AS labels, properties(g) AS props
        LIMIT 1
        """

        result = await db.execute_query(query, {
            "graph_id": graph_id,
            "tenant_id": tenant_id
        })

        if not result:
            raise HTTPException(
                status_code=404,
                detail=f"Graph not found: {graph_id}"
            )

        graph_type = result[0]["labels"][0] if result[0]["labels"] else "Unknown"

        # Get overall schema
        graph = get_neo4j_graph()
        schema_info = get_graph_schema_info(graph)

        return {
            "graph_id": graph_id,
            "graph_type": graph_type,
            "schema": {
                "node_types": schema_info["node_types"],
                "relationship_types": schema_info["relationship_types"],
            },
            "tips": _get_tips_for_graph_type(graph_type)
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting graph schema: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get schema: {str(e)}"
        )


def _get_tips_for_graph_type(graph_type: str) -> list[str]:
    """Get query tips based on graph type."""
    tips = {
        "NarrativeGraph": [
            "Ask about characters, events, and themes",
            "Use temporal questions: 'what happens first', 'then what'",
            "Ask about character relationships",
            "Request timelines and sequences",
        ],
        "InformativeBook": [
            "Ask about principles and chapters",
            "Query by domain: 'principles for business'",
            "Ask about prerequisites and connections",
            "Request actionable steps",
        ],
        "KnowledgeGraph": [
            "Ask about entity relationships",
            "Request most connected entities",
            "Query by entity name",
            "Ask about relationship types",
        ],
    }

    return tips.get(graph_type, [
        "Ask about the main entities",
        "Request relationships between items",
        "Query by specific names or topics",
    ])


