"""Optimization and analytics API endpoints."""

from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from apps.ai.models.interaction import InteractionCategory, InteractionMetrics
from apps.ai.services.interaction_service import InteractionService
from apps.ai.services.optimization_service import OptimizationService
from shared.logging import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/ai/optimization", tags=["AI Optimization"])

# Request/Response models


class AnalyzeRequest(BaseModel):
    """Request to analyze and optimize."""

    tenant_id: str


class OptimizationSuggestionResponse(BaseModel):
    """Optimization suggestion response."""

    suggestion_id: str
    category: str
    title: str
    description: str
    priority: int
    potential_impact: str
    implementation_steps: list[str]


# Initialize services
optimization_service = OptimizationService()
interaction_service = InteractionService()


@router.post("/analyze", response_model=list[OptimizationSuggestionResponse])
async def analyze_and_optimize(request: AnalyzeRequest):
    """Analyze interaction patterns and generate optimization suggestions."""
    try:
        suggestions = await optimization_service.analyze_and_optimize(request.tenant_id)

        return [
            OptimizationSuggestionResponse(
                suggestion_id=s.suggestion_id,
                category=s.category,
                title=s.title,
                description=s.description,
                priority=s.priority,
                potential_impact=s.potential_impact,
                implementation_steps=s.implementation_steps,
            )
            for s in suggestions
        ]
    except Exception as e:
        logger.error(f"Error analyzing optimizations: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/suggestions/{tenant_id}", response_model=list[OptimizationSuggestionResponse])
async def get_suggestions(
    tenant_id: str,
    category: Optional[str] = None,
    min_priority: int = 0,
):
    """Get optimization suggestions for a tenant."""
    try:
        suggestions = await optimization_service.get_suggestions(
            tenant_id=tenant_id,
            category=category,
            min_priority=min_priority,
        )

        return [
            OptimizationSuggestionResponse(
                suggestion_id=s.suggestion_id,
                category=s.category,
                title=s.title,
                description=s.description,
                priority=s.priority,
                potential_impact=s.potential_impact,
                implementation_steps=s.implementation_steps,
            )
            for s in suggestions
        ]
    except Exception as e:
        logger.error(f"Error getting suggestions: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/auto-apply/{tenant_id}")
async def auto_apply_optimizations(tenant_id: str):
    """Automatically apply safe optimizations."""
    try:
        result = await optimization_service.auto_apply_optimizations(tenant_id)
        return result
    except Exception as e:
        logger.error(f"Error auto-applying optimizations: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/metrics/{tenant_id}", response_model=InteractionMetrics)
async def get_metrics(
    tenant_id: str,
    category: Optional[InteractionCategory] = None,
    days: int = 7,
):
    """Get interaction metrics for a tenant."""
    try:
        metrics = await interaction_service.get_metrics(
            tenant_id=tenant_id,
            category=category,
            days=days,
        )

        return metrics
    except Exception as e:
        logger.error(f"Error getting metrics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/patterns/{tenant_id}")
async def get_patterns(tenant_id: str, limit: int = 10):
    """Get common interaction patterns."""
    try:
        patterns = await interaction_service.get_interaction_patterns(
            tenant_id=tenant_id,
            limit=limit,
        )

        return {"tenant_id": tenant_id, "patterns": patterns}
    except Exception as e:
        logger.error(f"Error getting patterns: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check():
    """Health check for optimization service."""
    return {
        "status": "healthy",
        "service": "ai_optimization",
    }

