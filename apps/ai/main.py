"""AI Application - Main entry point and setup."""

from apps.ai.routers import chat_router, mcp_router, optimization_router, cypher_qa_router
from apps.ai.services.mcp_service import mcp_tool, get_mcp_registry
from apps.ai.models.mcp import MCPContext, MCPToolType
from fastapi import FastAPI
from shared.logging import get_logger

logger = get_logger(__name__)


def create_ai_app() -> FastAPI:
    """Create and configure the AI application."""
    app = FastAPI(
        title="Latzu AI Core",
        description="AI Core with MCP Architecture, Interactive Chat, Auto-Optimization, and Text-to-Cypher",
        version="1.0.0",
    )

    # Include routers
    app.include_router(chat_router)
    app.include_router(mcp_router)
    app.include_router(optimization_router)
    app.include_router(cypher_qa_router)

    # Register default MCP tools
    register_default_tools()

    return app


def register_default_tools():
    """Register default MCP tools."""

    @mcp_tool(
        tool_id="query_database",
        name="Query Database",
        description="Execute a Cypher query on Neo4j",
        tool_type=MCPToolType.DATABASE_QUERY,
        parameters={
            "required": ["query"],
            "properties": {
                "query": {"type": "string", "description": "Cypher query to execute"},
                "params": {"type": "object", "description": "Query parameters"},
            },
        },
        required_permissions=["database.read"],
    )
    async def query_database(context: MCPContext, parameters: dict):
        """Execute a database query."""
        from core.db.connection import get_db

        db = get_db()
        query = parameters.get("query")
        params = parameters.get("params", {})

        # Add tenant filtering
        params["tenant_id"] = context.tenant_id

        result = await db.execute_query(query, params)
        return {"status": "success", "records": result, "count": len(result)}

    @mcp_tool(
        tool_id="create_entity",
        name="Create Entity",
        description="Create a new entity in the system",
        tool_type=MCPToolType.API_CALL,
        parameters={
            "required": ["entity_type", "data"],
            "properties": {
                "entity_type": {"type": "string", "description": "Type of entity to create"},
                "data": {"type": "object", "description": "Entity data"},
            },
        },
        required_permissions=["entity.create"],
    )
    async def create_entity(context: MCPContext, parameters: dict):
        """Create an entity."""
        from core.services.dynamic_entity import DynamicEntityService

        service = DynamicEntityService()
        entity_type = parameters.get("entity_type")
        data = parameters.get("data", {})

        result = await service.create(
            tenant_id=context.tenant_id,
            entity_type=entity_type,
            data=data,
        )

        return {"status": "success", "entity": result}

    @mcp_tool(
        tool_id="validate_data",
        name="Validate Data",
        description="Validate data against a schema",
        tool_type=MCPToolType.VALIDATION,
        parameters={
            "required": ["schema", "data"],
            "properties": {
                "schema": {"type": "object", "description": "JSON Schema"},
                "data": {"type": "object", "description": "Data to validate"},
            },
        },
    )
    async def validate_data(context: MCPContext, parameters: dict):
        """Validate data against schema."""
        import jsonschema

        schema = parameters.get("schema")
        data = parameters.get("data")

        try:
            jsonschema.validate(instance=data, schema=schema)
            return {"status": "success", "valid": True}
        except jsonschema.ValidationError as e:
            return {"status": "error", "valid": False, "error": str(e)}

    @mcp_tool(
        tool_id="transform_data",
        name="Transform Data",
        description="Transform data using a transformation spec",
        tool_type=MCPToolType.DATA_TRANSFORMATION,
        parameters={
            "required": ["data", "transformations"],
            "properties": {
                "data": {"type": "object", "description": "Input data"},
                "transformations": {"type": "array", "description": "Transformation operations"},
            },
        },
    )
    async def transform_data(context: MCPContext, parameters: dict):
        """Transform data."""
        data = parameters.get("data", {})
        transformations = parameters.get("transformations", [])

        result = data.copy()

        for transform in transformations:
            op = transform.get("operation")
            field = transform.get("field")
            value = transform.get("value")

            if op == "set":
                result[field] = value
            elif op == "delete":
                result.pop(field, None)
            elif op == "uppercase" and field in result:
                result[field] = str(result[field]).upper()
            elif op == "lowercase" and field in result:
                result[field] = str(result[field]).lower()

        return {"status": "success", "result": result}

    logger.info("Registered default MCP tools")


# Create the app instance
app = create_ai_app()


@app.get("/")
async def root():
    """AI app root endpoint."""
    return {
        "service": "Latzu AI Core",
        "version": "1.0.0",
        "features": [
            "MCP Architecture - Modular tool execution",
            "Interactive Chat - Conversational AI with flow management",
            "Auto-Optimization - Pattern analysis and suggestions",
            "Interaction Tracking - Complete logging and analytics",
            "Text-to-Cypher - Natural language to database queries (NEW!)",
            "Vector Search - Semantic similarity search (COMING SOON)",
        ],
        "endpoints": {
            "chat": "/ai/chat",
            "mcp": "/ai/mcp",
            "optimization": "/ai/optimization",
            "cypher_qa": "/ai/cypher-qa",
        },
    }


@app.get("/health")
async def health():
    """Health check."""
    registry = get_mcp_registry()
    tools = registry.list_tools(enabled_only=False)

    return {
        "status": "healthy",
        "mcp_tools": len(tools),
        "mcp_enabled": len([t for t in tools if t.enabled]),
    }

