"""Model Context Protocol (MCP) Service - Core orchestration."""

import time
from typing import Any, Callable, Optional

from apps.ai.models.mcp import (
    MCPContext,
    MCPRequest,
    MCPResponse,
    MCPTool,
    MCPToolType,
)
from shared.logging import get_logger

logger = get_logger(__name__)


class MCPRegistry:
    """Registry for MCP tools."""

    def __init__(self):
        self._tools: dict[str, MCPTool] = {}
        self._handlers: dict[str, Callable] = {}

    def register_tool(
        self,
        tool_id: str,
        name: str,
        description: str,
        tool_type: MCPToolType,
        handler: Callable,
        parameters: Optional[dict[str, Any]] = None,
        required_permissions: Optional[list[str]] = None,
    ) -> MCPTool:
        """Register a new MCP tool."""
        tool = MCPTool(
            tool_id=tool_id,
            name=name,
            description=description,
            tool_type=tool_type,
            parameters=parameters or {},
            required_permissions=required_permissions or [],
        )
        self._tools[tool_id] = tool
        self._handlers[tool_id] = handler
        logger.info(f"Registered MCP tool: {tool_id} ({name})")
        return tool

    def get_tool(self, tool_id: str) -> Optional[MCPTool]:
        """Get a tool by ID."""
        return self._tools.get(tool_id)

    def get_handler(self, tool_id: str) -> Optional[Callable]:
        """Get a tool handler by ID."""
        return self._handlers.get(tool_id)

    def list_tools(
        self, tool_type: Optional[MCPToolType] = None, enabled_only: bool = True
    ) -> list[MCPTool]:
        """List all available tools."""
        tools = list(self._tools.values())

        if tool_type:
            tools = [t for t in tools if t.tool_type == tool_type]

        if enabled_only:
            tools = [t for t in tools if t.enabled]

        return tools

    def disable_tool(self, tool_id: str) -> bool:
        """Disable a tool."""
        if tool_id in self._tools:
            self._tools[tool_id].enabled = False
            logger.info(f"Disabled MCP tool: {tool_id}")
            return True
        return False

    def enable_tool(self, tool_id: str) -> bool:
        """Enable a tool."""
        if tool_id in self._tools:
            self._tools[tool_id].enabled = True
            logger.info(f"Enabled MCP tool: {tool_id}")
            return True
        return False


# Global registry instance
_registry = MCPRegistry()


def get_mcp_registry() -> MCPRegistry:
    """Get the global MCP registry."""
    return _registry


def mcp_tool(
    tool_id: str,
    name: str,
    description: str,
    tool_type: MCPToolType,
    parameters: Optional[dict[str, Any]] = None,
    required_permissions: Optional[list[str]] = None,
):
    """Decorator to register a function as an MCP tool."""

    def decorator(func: Callable):
        _registry.register_tool(
            tool_id=tool_id,
            name=name,
            description=description,
            tool_type=tool_type,
            handler=func,
            parameters=parameters,
            required_permissions=required_permissions,
        )
        return func

    return decorator


class MCPService:
    """Service for executing MCP tools."""

    def __init__(self, registry: Optional[MCPRegistry] = None):
        self.registry = registry or get_mcp_registry()

    def get_available_tools(self, context: MCPContext) -> list[MCPTool]:
        """Get tools available to the current context."""
        all_tools = self.registry.list_tools(enabled_only=True)

        # Filter by permissions
        if context.permissions:
            available_tools = [
                tool
                for tool in all_tools
                if not tool.required_permissions
                or any(perm in context.permissions for perm in tool.required_permissions)
            ]
        else:
            available_tools = [tool for tool in all_tools if not tool.required_permissions]

        return available_tools

    async def execute_tool(self, request: MCPRequest) -> MCPResponse:
        """Execute an MCP tool."""
        start_time = time.time()

        try:
            # Get tool and handler
            tool = self.registry.get_tool(request.tool_id)
            if not tool:
                return MCPResponse(
                    tool_id=request.tool_id,
                    success=False,
                    error=f"Tool not found: {request.tool_id}",
                    duration_ms=0,
                )

            if not tool.enabled:
                return MCPResponse(
                    tool_id=request.tool_id,
                    success=False,
                    error=f"Tool disabled: {request.tool_id}",
                    duration_ms=0,
                )

            # Check permissions
            if tool.required_permissions:
                if not any(
                    perm in request.context.permissions for perm in tool.required_permissions
                ):
                    return MCPResponse(
                        tool_id=request.tool_id,
                        success=False,
                        error="Insufficient permissions",
                        duration_ms=0,
                    )

            handler = self.registry.get_handler(request.tool_id)
            if not handler:
                return MCPResponse(
                    tool_id=request.tool_id,
                    success=False,
                    error="Tool handler not found",
                    duration_ms=0,
                )

            # Execute handler
            logger.info(f"Executing MCP tool: {request.tool_id}")
            result = await handler(request.context, request.parameters)

            duration_ms = (time.time() - start_time) * 1000

            return MCPResponse(
                tool_id=request.tool_id,
                success=True,
                result=result,
                duration_ms=duration_ms,
            )

        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            logger.error(f"Error executing MCP tool {request.tool_id}: {e}")

            return MCPResponse(
                tool_id=request.tool_id,
                success=False,
                error=str(e),
                duration_ms=duration_ms,
            )

    def validate_tool_parameters(
        self, tool_id: str, parameters: dict[str, Any]
    ) -> tuple[bool, Optional[str]]:
        """Validate tool parameters."""
        tool = self.registry.get_tool(tool_id)
        if not tool:
            return False, f"Tool not found: {tool_id}"

        # Basic validation - could be expanded
        required_params = tool.parameters.get("required", [])
        for param in required_params:
            if param not in parameters:
                return False, f"Missing required parameter: {param}"

        return True, None

