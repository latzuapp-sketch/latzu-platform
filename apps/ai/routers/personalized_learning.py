"""API endpoints for personalized learning content."""

from typing import List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from apps.ai.models.informative_knowledge import ApplicationContext
from apps.ai.services.personalization_engine import PersonalizationEngine
from shared.logging import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/ai/personalized-learning", tags=["Personalized Learning"])

# Initialize engine
personalization_engine = PersonalizationEngine()


class PersonalizedSummaryRequest(BaseModel):
    """Request for personalized summary."""

    graph_id: str
    user_id: Optional[str] = None
    level: str = "intermediate"
    focus_contexts: Optional[List[ApplicationContext]] = None
    goals: Optional[List[str]] = None


class LearningPathRequest(BaseModel):
    """Request for learning path."""

    graph_id: str
    user_id: Optional[str] = None
    goals: Optional[List[str]] = None


@router.post("/personalized-summary")
async def get_personalized_summary(request: PersonalizedSummaryRequest):
    """
    Get personalized summary of a book.

    Adapts content based on:
    - User's knowledge level
    - Learning goals
    - Application contexts (business, personal, etc.)
    """
    try:
        summary = await personalization_engine.generate_personalized_summary(
            graph_id=request.graph_id,
            user_id=request.user_id,
            level=request.level,
            focus_contexts=request.focus_contexts,
            goals=request.goals,
        )

        return {
            "summary": summary.executive_summary,
            "key_takeaways": summary.key_takeaways,
            "learning_path": summary.recommended_learning_path,
            "estimated_time_minutes": summary.estimated_total_time,
            "adapted_for": {
                "level": summary.adapted_for_level,
                "goals": summary.adapted_for_goals,
                "contexts": summary.filtered_by_context,
            }
        }
    except Exception as e:
        logger.error(f"Error generating personalized summary: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/recommend/{user_id}/{graph_id}")
async def get_recommendations(user_id: str, graph_id: str):
    """Get recommended concepts for user based on their progress."""
    try:
        recommendations = await personalization_engine.recommend_next_concepts(
            user_id, graph_id
        )

        return {
            "user_id": user_id,
            "graph_id": graph_id,
            "recommendations": recommendations
        }
    except Exception as e:
        logger.error(f"Error getting recommendations: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check():
    """Health check."""
    return {"status": "healthy", "service": "personalized_learning"}

