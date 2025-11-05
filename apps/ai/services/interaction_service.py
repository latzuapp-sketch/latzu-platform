"""Service for managing interaction logs and analytics."""

from datetime import datetime, timedelta
from typing import Optional

from apps.ai.models.interaction import (
    InteractionCategory,
    InteractionLog,
    InteractionMetrics,
    InteractionType,
)
from core.db.connection import get_db
from shared.logging import get_logger

logger = get_logger(__name__)


class InteractionService:
    """Service for logging and analyzing interactions."""

    def __init__(self):
        self.db = get_db()

    async def log_interaction(self, interaction: InteractionLog) -> str:
        """
        Log an interaction to Neo4j.

        Creates nodes and relationships to track all system interactions.
        """
        query = """
        CREATE (i:Interaction {
            interaction_id: $interaction_id,
            tenant_id: $tenant_id,
            session_id: $session_id,
            user_id: $user_id,
            timestamp: datetime($timestamp),
            interaction_type: $interaction_type,
            source: $source,
            category: $category,
            input_data: $input_data,
            output_data: $output_data,
            context: $context,
            duration_ms: $duration_ms,
            success: $success,
            error_message: $error_message,
            metadata: $metadata,
            tags: $tags,
            auto_categorized: $auto_categorized,
            confidence_score: $confidence_score
        })
        WITH i
        MATCH (t:Tenant {tenant_id: $tenant_id})
        MERGE (t)-[:HAS_INTERACTION]->(i)
        RETURN i.interaction_id as interaction_id
        """

        params = {
            "interaction_id": interaction.interaction_id,
            "tenant_id": interaction.tenant_id,
            "session_id": interaction.session_id,
            "user_id": interaction.user_id,
            "timestamp": interaction.timestamp.isoformat(),
            "interaction_type": interaction.interaction_type.value,
            "source": interaction.source.value,
            "category": interaction.category.value if interaction.category else None,
            "input_data": interaction.input_data,
            "output_data": interaction.output_data,
            "context": interaction.context,
            "duration_ms": interaction.duration_ms,
            "success": interaction.success,
            "error_message": interaction.error_message,
            "metadata": interaction.metadata,
            "tags": interaction.tags,
            "auto_categorized": interaction.auto_categorized,
            "confidence_score": interaction.confidence_score,
        }

        try:
            result = await self.db.execute_query(query, params)
            logger.info(f"Logged interaction: {interaction.interaction_id}")
            return interaction.interaction_id
        except Exception as e:
            logger.error(f"Failed to log interaction: {e}")
            raise

    async def categorize_interaction(self, interaction_id: str) -> Optional[InteractionCategory]:
        """
        Auto-categorize an interaction using AI/ML heuristics.

        This is a simplified version - in production, you'd use ML models.
        """
        # Get interaction
        query = """
        MATCH (i:Interaction {interaction_id: $interaction_id})
        RETURN i
        """

        result = await self.db.execute_query(query, {"interaction_id": interaction_id})

        if not result:
            return None

        interaction_data = result[0]["i"]

        # Simple rule-based categorization (extend with ML)
        category = self._categorize_by_rules(interaction_data)

        # Update interaction with category
        update_query = """
        MATCH (i:Interaction {interaction_id: $interaction_id})
        SET i.category = $category,
            i.auto_categorized = true,
            i.confidence_score = $confidence
        RETURN i.category as category
        """

        await self.db.execute_query(
            update_query,
            {
                "interaction_id": interaction_id,
                "category": category.value,
                "confidence": 0.8,  # Placeholder
            },
        )

        logger.info(f"Categorized interaction {interaction_id} as {category.value}")
        return category

    def _categorize_by_rules(self, interaction_data: dict) -> InteractionCategory:
        """Simple rule-based categorization."""
        interaction_type = interaction_data.get("interaction_type")
        input_data = interaction_data.get("input_data", {})
        output_data = interaction_data.get("output_data", {})

        # Check for CRUD operations
        if "create" in str(input_data).lower() or "insert" in str(input_data).lower():
            return InteractionCategory.DATA_CREATION

        if "update" in str(input_data).lower() or "modify" in str(input_data).lower():
            return InteractionCategory.DATA_MODIFICATION

        if "delete" in str(input_data).lower() or "remove" in str(input_data).lower():
            return InteractionCategory.DATA_DELETION

        if "query" in str(input_data).lower() or "search" in str(input_data).lower():
            return InteractionCategory.INFORMATION_RETRIEVAL

        if interaction_type == "flow_completion":
            return InteractionCategory.WORKFLOW_EXECUTION

        if not interaction_data.get("success", True):
            return InteractionCategory.ERROR_HANDLING

        return InteractionCategory.OTHER

    async def get_metrics(
        self, tenant_id: str, category: Optional[InteractionCategory] = None, days: int = 7
    ) -> InteractionMetrics:
        """Get aggregated metrics for interactions."""
        since_date = datetime.utcnow() - timedelta(days=days)

        query = """
        MATCH (t:Tenant {tenant_id: $tenant_id})-[:HAS_INTERACTION]->(i:Interaction)
        WHERE i.timestamp >= datetime($since_date)
        """

        if category:
            query += " AND i.category = $category"

        query += """
        RETURN
            count(i) as total_count,
            sum(CASE WHEN i.success THEN 1 ELSE 0 END) as success_count,
            sum(CASE WHEN NOT i.success THEN 1 ELSE 0 END) as error_count,
            avg(i.duration_ms) as avg_duration_ms,
            sum(i.duration_ms) as total_duration_ms,
            max(i.timestamp) as last_interaction
        """

        params = {
            "tenant_id": tenant_id,
            "since_date": since_date.isoformat(),
        }

        if category:
            params["category"] = category.value

        result = await self.db.execute_query(query, params)

        if not result or not result[0]:
            return InteractionMetrics(
                tenant_id=tenant_id,
                category=category or InteractionCategory.OTHER,
            )

        data = result[0]

        return InteractionMetrics(
            tenant_id=tenant_id,
            category=category or InteractionCategory.OTHER,
            total_count=data["total_count"],
            success_count=data["success_count"],
            error_count=data["error_count"],
            avg_duration_ms=data["avg_duration_ms"] or 0.0,
            total_duration_ms=data["total_duration_ms"] or 0.0,
            last_interaction=data["last_interaction"],
        )

    async def get_interaction_patterns(
        self, tenant_id: str, limit: int = 10
    ) -> list[dict[str, any]]:
        """Identify common interaction patterns for optimization."""
        query = """
        MATCH (t:Tenant {tenant_id: $tenant_id})-[:HAS_INTERACTION]->(i:Interaction)
        WHERE i.timestamp >= datetime() - duration('P7D')
        WITH i.category as category, i.interaction_type as type,
             count(*) as frequency,
             avg(i.duration_ms) as avg_duration
        WHERE frequency > 5
        RETURN category, type, frequency, avg_duration
        ORDER BY frequency DESC
        LIMIT $limit
        """

        result = await self.db.execute_query(query, {"tenant_id": tenant_id, "limit": limit})

        return [dict(record) for record in result]

    async def get_recent_interactions(
        self,
        tenant_id: str,
        interaction_type: Optional[InteractionType] = None,
        limit: int = 50,
    ) -> list[InteractionLog]:
        """Get recent interactions."""
        query = """
        MATCH (t:Tenant {tenant_id: $tenant_id})-[:HAS_INTERACTION]->(i:Interaction)
        """

        if interaction_type:
            query += " WHERE i.interaction_type = $interaction_type"

        query += """
        RETURN i
        ORDER BY i.timestamp DESC
        LIMIT $limit
        """

        params = {"tenant_id": tenant_id, "limit": limit}
        if interaction_type:
            params["interaction_type"] = interaction_type.value

        result = await self.db.execute_query(query, params)

        interactions = []
        for record in result:
            data = record["i"]
            interactions.append(
                InteractionLog(
                    interaction_id=data["interaction_id"],
                    tenant_id=data["tenant_id"],
                    session_id=data.get("session_id"),
                    user_id=data.get("user_id"),
                    timestamp=data["timestamp"],
                    interaction_type=InteractionType(data["interaction_type"]),
                    source=data["source"],
                    category=(
                        InteractionCategory(data["category"]) if data.get("category") else None
                    ),
                    input_data=data.get("input_data", {}),
                    output_data=data.get("output_data", {}),
                    context=data.get("context", {}),
                    duration_ms=data.get("duration_ms"),
                    success=data.get("success", True),
                    error_message=data.get("error_message"),
                    metadata=data.get("metadata", {}),
                    tags=data.get("tags", []),
                    auto_categorized=data.get("auto_categorized", False),
                    confidence_score=data.get("confidence_score"),
                )
            )

        return interactions

