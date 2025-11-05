"""Knowledge Graph API endpoints."""

import io
from typing import Optional

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from pydantic import BaseModel

from apps.ai.models.knowledge_graph import ExtractionConfig, KnowledgeGraph
from apps.ai.services.knowledge_extraction import KnowledgeExtractionService
from shared.logging import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/ai/knowledge-graph", tags=["Knowledge Graph"])

# Initialize service
kg_service = KnowledgeExtractionService()


class ExtractFromTextRequest(BaseModel):
    """Request to extract knowledge from text."""

    tenant_id: str
    title: str
    text: str
    config: Optional[ExtractionConfig] = None


class KnowledgeGraphResponse(BaseModel):
    """Response with knowledge graph summary."""

    graph_id: str
    title: str
    num_nodes: int
    num_edges: int
    num_inferred: int
    created_at: str


@router.post("/extract/text", response_model=KnowledgeGraphResponse)
async def extract_from_text(request: ExtractFromTextRequest):
    """
    Extract knowledge graph from plain text.

    The system will:
    1. Chunk the text
    2. Extract SPO triples using LLM
    3. Standardize entities
    4. Infer additional relationships
    5. Save to Neo4j
    """
    try:
        logger.info(f"Extracting knowledge from text: '{request.title}'")

        graph = await kg_service.extract_from_text(
            text=request.text,
            tenant_id=request.tenant_id,
            title=request.title,
            config=request.config,
        )

        return KnowledgeGraphResponse(
            graph_id=graph.graph_id,
            title=graph.title,
            num_nodes=graph.num_nodes,
            num_edges=graph.num_edges,
            num_inferred=graph.num_inferred,
            created_at=graph.created_at.isoformat(),
        )
    except Exception as e:
        logger.error(f"Error extracting knowledge: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/extract/file", response_model=KnowledgeGraphResponse)
async def extract_from_file(
    tenant_id: str = Form(...),
    title: str = Form(...),
    file: UploadFile = File(...),
    chunk_size: int = Form(500),
    enable_standardization: bool = Form(True),
    enable_inference: bool = Form(True),
):
    """
    Extract knowledge graph from uploaded file (txt or pdf).

    Supported formats:
    - Plain text (.txt)
    - PDF (.pdf)

    The extraction pipeline:
    1. Reads file content
    2. Chunks text intelligently
    3. Extracts SPO triples with LLM
    4. Standardizes entity names
    5. Infers hidden relationships
    6. Saves to Neo4j for RAG
    """
    try:
        logger.info(f"Processing file: {file.filename}")

        # Read file content
        content = await file.read()

        # Extract text based on file type
        if file.filename.endswith('.txt'):
            text = content.decode('utf-8')
        elif file.filename.endswith('.pdf'):
            text = await _extract_text_from_pdf(content)
        else:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type. Use .txt or .pdf"
            )

        # Create config
        config = ExtractionConfig(
            chunk_size=chunk_size,
            enable_standardization=enable_standardization,
            enable_inference=enable_inference,
        )

        # Extract knowledge graph
        graph = await kg_service.extract_from_text(
            text=text,
            tenant_id=tenant_id,
            title=title,
            config=config,
        )

        logger.info(f"✅ Knowledge graph created: {graph.graph_id}")

        return KnowledgeGraphResponse(
            graph_id=graph.graph_id,
            title=graph.title,
            num_nodes=graph.num_nodes,
            num_edges=graph.num_edges,
            num_inferred=graph.num_inferred,
            created_at=graph.created_at.isoformat(),
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing file: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/graph/{graph_id}")
async def get_graph(graph_id: str):
    """Get knowledge graph details."""
    try:
        graph = await kg_service.get_graph(graph_id)

        if not graph:
            raise HTTPException(status_code=404, detail="Graph not found")

        return graph
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting graph: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/visualize/{graph_id}")
async def visualize_graph(graph_id: str):
    """Get HTML visualization of knowledge graph."""
    try:
        # TODO: Implement visualization generation
        html = await _generate_visualization(graph_id)

        from fastapi.responses import HTMLResponse
        return HTMLResponse(content=html)

    except Exception as e:
        logger.error(f"Error visualizing graph: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/query/{graph_id}")
async def query_graph(graph_id: str, query: str, tenant_id: str = "demo"):
    """
    Query knowledge graph using natural language.

    Uses Text-to-Cypher to convert your question into a database query.
    Full RAG (Retrieval Augmented Generation) with vector search coming in Phase 3.

    This endpoint is a convenience wrapper over /ai/cypher-qa/query.
    For more control, use the Cypher QA endpoint directly.
    """
    try:
        from apps.ai.services.cypher_qa_service import get_cypher_qa_service

        logger.info(f"Query request for graph {graph_id}: {query}")

        # Use Cypher QA service
        service = get_cypher_qa_service()
        result = await service.query(
            question=query,
            graph_id=graph_id,
            tenant_id=tenant_id
        )

        # Format response to match expected structure
        return {
            "query": query,
            "answer": result["answer"],
            "sources": [{
                "type": "cypher_query",
                "generated_cypher": result.get("generated_cypher"),
                "success": result["success"]
            }],
            "note": "Full RAG with vector search coming soon. Currently using Text-to-Cypher."
        }

    except Exception as e:
        logger.error(f"Error querying graph: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check():
    """Health check for knowledge graph service."""
    return {
        "status": "healthy",
        "service": "knowledge_graph",
    }


# Helper functions

async def _extract_text_from_pdf(content: bytes) -> str:
    """Extract text from PDF file."""
    try:
        import PyPDF2

        pdf_file = io.BytesIO(content)
        reader = PyPDF2.PdfReader(pdf_file)

        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"

        return text
    except ImportError:
        logger.error("PyPDF2 not installed. Install with: pip install PyPDF2")
        raise HTTPException(
            status_code=500,
            detail="PDF support not available. Install PyPDF2."
        )
    except Exception as e:
        logger.error(f"Error extracting PDF text: {e}")
        raise HTTPException(status_code=500, detail=f"Error reading PDF: {str(e)}")


async def _generate_visualization(graph_id: str) -> str:
    """Generate HTML visualization of knowledge graph."""
    # TODO: Implement with PyVis or similar
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Knowledge Graph Visualization</title>
    </head>
    <body>
        <h1>Knowledge Graph Visualization</h1>
        <p>Visualization for graph: {graph_id}</p>
        <p>Coming soon...</p>
    </body>
    </html>
    """.format(graph_id=graph_id)

