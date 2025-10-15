"""
FastAPI application entry point.

Sistema dinámico basado en meta-modelo en Neo4j.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Import routers
from apps.api.routers import auth, dynamic, relationships, schema
from shared.config import get_settings
from shared.logging import setup_logging

# Initialize logging
setup_logging()

# Get settings
settings = get_settings()

# Create FastAPI app
app = FastAPI(
    title="Latzu Platform API",
    description="Meta-modelo dinámico con Neo4j - Sistema RAG Multi-Tenant",
    version="0.1.0",
    docs_url="/docs" if settings.is_development else None,
    redoc_url="/redoc" if settings.is_development else None,
)

# CORS middleware (configurar apropiadamente en producción)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.is_development else [],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, tags=["Authentication"])
app.include_router(dynamic.router, tags=["Dynamic CRUD"])
app.include_router(schema.router, tags=["Schema"])
app.include_router(relationships.router, tags=["Relationships"])


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "environment": settings.environment,
        "version": "0.1.0",
    }


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Latzu Platform API - 100% Data-Driven System",
        "version": "0.2.0",
        "docs": "/docs" if settings.is_development else "disabled",
        "features": [
            "Dynamic CRUD for any entity",
            "Dynamic relationships between entities",
            "Schema-driven validation",
            "Policy-based permissions",
            "Multi-tenant by design",
            "AI-friendly architecture",
        ],
    }


# TODO para E2+:
# - GraphQL endpoint (Apollo Federation)
# - JWT Authentication
# - Rate limiting
# - WebSocket support for real-time
