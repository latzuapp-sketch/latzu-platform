"""Metrics and monitoring API endpoints."""

from ast import Dict
from datetime import datetime, timedelta

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from apps.ai.services.data_lake import get_data_lake
from apps.ai.services.pulsar_producer import get_pulsar_producer
from shared.logging import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/metrics", tags=["Metrics & Monitoring"])

data_lake = get_data_lake()


class InteractionsSummary(BaseModel):
    """Summary of interactions."""
    total: int
    by_type: dict
    unique_users: int
    period_days: int


@router.get("/interactions/summary")
async def get_interactions_summary(days: int = 7):
    """
    Get summary of all interactions.

    Returns aggregated metrics from data lake.
    """
    try:
        start_date = datetime.utcnow() - timedelta(days=days)

        interactions = await data_lake.query_interactions(
            start_date=start_date,
            end_date=datetime.utcnow()
        )

        # Aggregate
        by_type = {}
        users = set()

        for interaction in interactions:
            int_type = interaction.get('interaction_type', 'unknown')
            by_type[int_type] = by_type.get(int_type, 0) + 1

            user_id = interaction.get('user_id')
            if user_id:
                users.add(user_id)

        return {
            "total": len(interactions),
            "by_type": by_type,
            "unique_users": len(users),
            "period_days": days
        }

    except Exception as e:
        logger.error(f"Error getting interaction summary: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/graph-quality/{graph_id}")
async def get_graph_quality(graph_id: str, days: int = 7):
    """
    Get quality metrics for a specific graph over time.

    Tracks:
    - User satisfaction
    - Query success rate
    - Enrichments applied
    - Quality trend
    """
    try:
        metrics = await data_lake.get_aggregated_metrics(graph_id, days=days)

        return {
            "graph_id": graph_id,
            "period_days": days,
            "metrics": metrics,
            "quality_score": _calculate_quality_score(metrics),
        }

    except Exception as e:
        logger.error(f"Error getting graph quality: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/improvements")
async def get_improvements(hours: int = 24):
    """Get improvements made in last N hours."""
    try:
        # Query from data lake
        # For now return placeholder
        return {
            "period_hours": hours,
            "improvements": [],
            "total_improvements": 0
        }
    except Exception as e:
        logger.error(f"Error getting improvements: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/pulsar/health")
async def pulsar_health():
    """Check Pulsar system health."""
    try:
        producer = get_pulsar_producer()

        is_healthy = producer.client is not None

        return {
            "status": "healthy" if is_healthy else "degraded",
            "pulsar_connected": is_healthy,
            "topics": len(producer.producers) if is_healthy else 0
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e)
        }


def _calculate_quality_score(metrics: dict) -> float:
    """Calculate overall quality score."""
    if not metrics:
        return 0.0

    # Simple scoring (can be improved)
    score = 0.0

    # More interactions = more engagement
    if metrics.get('total_interactions', 0) > 10:
        score += 0.3

    # Longer sessions = better content
    if metrics.get('avg_session_length', 0) > 5:
        score += 0.4

    # More unique users = broader appeal
    if metrics.get('unique_users', 0) > 3:
        score += 0.3

    return min(score, 1.0)

