"""MCP (Model Context Protocol) API endpoints."""

from typing import Any, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from apps.ai.models.mcp import (
    MCPContext,
    MCPRequest,
    MCPResponse,
    MCPTool,
    MCPToolType,
)
from apps.ai.services.mcp_service import MCPService, get_mcp_registry
from shared.logging import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/ai/mcp", tags=["AI MCP"])

# Request/Response models


class ExecuteToolRequest(BaseModel):
    """Request to execute an MCP tool."""

    tool_id: str
    tenant_id: str
    parameters: dict[str, Any]
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    permissions: list[str] = []


# Initialize service
mcp_service = MCPService()
mcp_registry = get_mcp_registry()


@router.get("/tools", response_model=list[MCPTool])
async def list_tools(
    tenant_id: str,
    tool_type: Optional[MCPToolType] = None,
    enabled_only: bool = True,
):
    """List available MCP tools."""
    try:
        tools = mcp_registry.list_tools(tool_type=tool_type, enabled_only=enabled_only)
        return tools
    except Exception as e:
        logger.error(f"Error listing tools: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/tools/{tool_id}", response_model=MCPTool)
async def get_tool(tool_id: str):
    """Get details of a specific tool."""
    try:
        tool = mcp_registry.get_tool(tool_id)

        if not tool:
            raise HTTPException(status_code=404, detail="Tool not found")

        return tool
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting tool: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/execute", response_model=MCPResponse)
async def execute_tool(request: ExecuteToolRequest):
    """Execute an MCP tool."""
    try:
        # Create MCP context
        context = MCPContext(
            tenant_id=request.tenant_id,
            user_id=request.user_id,
            session_id=request.session_id,
            permissions=request.permissions,
        )

        # Create MCP request
        mcp_request = MCPRequest(
            tool_id=request.tool_id,
            parameters=request.parameters,
            context=context,
        )

        # Execute
        response = await mcp_service.execute_tool(mcp_request)

        return response
    except Exception as e:
        logger.error(f"Error executing tool: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/tools/{tool_id}/enable")
async def enable_tool(tool_id: str):
    """Enable a tool."""
    try:
        success = mcp_registry.enable_tool(tool_id)

        if not success:
            raise HTTPException(status_code=404, detail="Tool not found")

        return {"status": "success", "tool_id": tool_id, "enabled": True}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error enabling tool: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/tools/{tool_id}/disable")
async def disable_tool(tool_id: str):
    """Disable a tool."""
    try:
        success = mcp_registry.disable_tool(tool_id)

        if not success:
            raise HTTPException(status_code=404, detail="Tool not found")

        return {"status": "success", "tool_id": tool_id, "enabled": False}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error disabling tool: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check():
    """Health check for MCP service."""
    tools = mcp_registry.list_tools(enabled_only=False)

    return {
        "status": "healthy",
        "service": "ai_mcp",
        "total_tools": len(tools),
        "enabled_tools": len([t for t in tools if t.enabled]),
    }

