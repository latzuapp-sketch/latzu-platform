"""Model Context Protocol (MCP) models."""

from datetime import datetime
from enum import Enum
from typing import Any, Callable, Optional

from pydantic import BaseModel, Field


class MCPToolType(str, Enum):
    """Type of MCP tool."""

    DATABASE_QUERY = "database_query"
    API_CALL = "api_call"
    DATA_TRANSFORMATION = "data_transformation"
    VALIDATION = "validation"
    COMPUTATION = "computation"
    EXTERNAL_SERVICE = "external_service"


class MCPTool(BaseModel):
    """Represents a tool in the MCP architecture."""

    tool_id: str
    name: str
    description: str
    tool_type: MCPToolType
    parameters: dict[str, Any] = Field(default_factory=dict)
    required_permissions: list[str] = Field(default_factory=list)
    enabled: bool = True
    metadata: dict[str, Any] = Field(default_factory=dict)

    # Note: The actual handler function is not stored in the model
    # It's registered separately in the MCPRegistry


class MCPContext(BaseModel):
    """Context for MCP operations."""

    tenant_id: str
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    available_tools: list[str] = Field(default_factory=list)
    context_data: dict[str, Any] = Field(default_factory=dict)
    permissions: list[str] = Field(default_factory=list)
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class MCPRequest(BaseModel):
    """Request to execute an MCP tool."""

    tool_id: str
    parameters: dict[str, Any] = Field(default_factory=dict)
    context: MCPContext
    timeout_seconds: Optional[int] = 30
    metadata: dict[str, Any] = Field(default_factory=dict)


class MCPResponse(BaseModel):
    """Response from an MCP tool execution."""

    tool_id: str
    success: bool
    result: Any = None
    error: Optional[str] = None
    duration_ms: float = 0.0
    metadata: dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=datetime.utcnow)

