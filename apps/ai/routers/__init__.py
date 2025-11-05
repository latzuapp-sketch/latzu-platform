"""AI API Routers."""

from apps.ai.routers.chat import router as chat_router
from apps.ai.routers.mcp import router as mcp_router
from apps.ai.routers.optimization import router as optimization_router
from apps.ai.routers.cypher_qa import router as cypher_qa_router

__all__ = ["chat_router", "mcp_router", "optimization_router", "cypher_qa_router"]

