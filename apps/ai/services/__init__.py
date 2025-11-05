"""AI Services - Core functionality."""

from apps.ai.services.chat_service import ChatService
from apps.ai.services.interaction_service import InteractionService
from apps.ai.services.mcp_service import MCPService
from apps.ai.services.optimization_service import OptimizationService

# New LangChain-based services
try:
    from apps.ai.services import langchain_integration
    from apps.ai.services import cypher_qa_service
    from apps.ai.services import embedding_service
    _LANGCHAIN_SERVICES_AVAILABLE = True
except ImportError:
    _LANGCHAIN_SERVICES_AVAILABLE = False

__all__ = [
    "ChatService",
    "InteractionService",
    "MCPService",
    "OptimizationService",
]

if _LANGCHAIN_SERVICES_AVAILABLE:
    __all__.extend([
        "langchain_integration",
        "cypher_qa_service",
        "embedding_service",
    ])

