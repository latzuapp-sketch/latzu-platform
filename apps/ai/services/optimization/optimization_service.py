"""Auto-optimization service based on interaction patterns."""

from datetime import datetime, timedelta
from typing import Any, Optional

from apps.ai.models.interaction import InteractionCategory, InteractionMetrics
from apps.ai.services.interaction_service import InteractionService
from core.db.connection import get_db
from shared.logging import get_logger

logger = get_logger(__name__)


class OptimizationSuggestion:
    """Represents an optimization suggestion."""

    def __init__(
        self,
        suggestion_id: str,
        category: str,
        title: str,
        description: str,
        priority: int,
        potential_impact: str,
        implementation_steps: list[str],
    ):
        self.suggestion_id = suggestion_id
        self.category = category
        self.title = title
        self.description = description
        self.priority = priority
        self.potential_impact = potential_impact
        self.implementation_steps = implementation_steps


class OptimizationService:
    """Service for analyzing patterns and suggesting optimizations."""

    def __init__(self):
        self.db = get_db()
        self.interaction_service = InteractionService()

    async def analyze_and_optimize(self, tenant_id: str) -> list[OptimizationSuggestion]:
        """
        Analyze interaction patterns and generate optimization suggestions.
        """
        suggestions = []

        # Get metrics for different categories
        categories = [
            InteractionCategory.INFORMATION_RETRIEVAL,
            InteractionCategory.DATA_CREATION,
            InteractionCategory.DATA_MODIFICATION,
            InteractionCategory.WORKFLOW_EXECUTION,
            InteractionCategory.ERROR_HANDLING,
        ]

        for category in categories:
            metrics = await self.interaction_service.get_metrics(
                tenant_id=tenant_id, category=category, days=7
            )

            # Analyze metrics and generate suggestions
            category_suggestions = await self._analyze_category_metrics(
                tenant_id, category, metrics
            )
            suggestions.extend(category_suggestions)

        # Analyze patterns
        patterns = await self.interaction_service.get_interaction_patterns(tenant_id)
        pattern_suggestions = await self._analyze_patterns(tenant_id, patterns)
        suggestions.extend(pattern_suggestions)

        # Sort by priority
        suggestions.sort(key=lambda x: x.priority, reverse=True)

        # Store suggestions
        await self._store_suggestions(tenant_id, suggestions)

        return suggestions

    async def _analyze_category_metrics(
        self, tenant_id: str, category: InteractionCategory, metrics: InteractionMetrics
    ) -> list[OptimizationSuggestion]:
        """Analyze metrics for a specific category."""
        suggestions = []

        # High error rate
        if metrics.total_count > 0:
            error_rate = metrics.error_count / metrics.total_count
            if error_rate > 0.2:  # More than 20% errors
                suggestions.append(
                    OptimizationSuggestion(
                        suggestion_id=f"high_error_{category.value}",
                        category="error_handling",
                        title=f"High Error Rate in {category.value}",
                        description=f"Error rate is {error_rate*100:.1f}% for {category.value} "
                        f"operations. This indicates potential issues.",
                        priority=9,
                        potential_impact="Improved reliability and user experience",
                        implementation_steps=[
                            "Review recent error logs",
                            "Identify common error patterns",
                            "Add better validation and error handling",
                            "Implement retry logic where appropriate",
                        ],
                    )
                )

        # Slow operations
        if metrics.avg_duration_ms > 2000:  # Slower than 2 seconds
            suggestions.append(
                OptimizationSuggestion(
                    suggestion_id=f"slow_operations_{category.value}",
                    category="performance",
                    title=f"Slow {category.value} Operations",
                    description=f"Average duration is {metrics.avg_duration_ms:.0f}ms. "
                    "Consider optimization.",
                    priority=7,
                    potential_impact="Faster response times and better UX",
                    implementation_steps=[
                        "Add database indexes",
                        "Implement caching layer",
                        "Optimize database queries",
                        "Consider async processing for heavy operations",
                    ],
                )
            )

        # High usage patterns
        if metrics.total_count > 1000:  # Very frequently used
            suggestions.append(
                OptimizationSuggestion(
                    suggestion_id=f"cache_{category.value}",
                    category="caching",
                    title=f"High Volume {category.value} - Consider Caching",
                    description=f"This operation is called {metrics.total_count} times. "
                    "Caching could improve performance.",
                    priority=6,
                    potential_impact="Reduced database load and faster responses",
                    implementation_steps=[
                        "Implement Redis or in-memory cache",
                        "Define cache invalidation strategy",
                        "Add cache warming for common queries",
                        "Monitor cache hit rates",
                    ],
                )
            )

        return suggestions

    async def _analyze_patterns(
        self, tenant_id: str, patterns: list[dict[str, Any]]
    ) -> list[OptimizationSuggestion]:
        """Analyze interaction patterns."""
        suggestions = []

        # Look for repetitive patterns that could be automated
        for pattern in patterns:
            if pattern["frequency"] > 50:  # Very frequent
                suggestions.append(
                    OptimizationSuggestion(
                        suggestion_id=f"automate_{pattern['type']}_{pattern['category']}",
                        category="automation",
                        title=f"Automate Frequent {pattern['type']} Pattern",
                        description=f"This pattern occurs {pattern['frequency']} times. "
                        "Consider creating a workflow or automation.",
                        priority=5,
                        potential_impact="Time savings through automation",
                        implementation_steps=[
                            "Create a reusable workflow",
                            "Add API endpoint for this pattern",
                            "Document the automation",
                            "Add to user dashboard for quick access",
                        ],
                    )
                )

        return suggestions

    async def _store_suggestions(
        self, tenant_id: str, suggestions: list[OptimizationSuggestion]
    ):
        """Store optimization suggestions in Neo4j."""
        query = """
        MATCH (t:Tenant {tenant_id: $tenant_id})
        MERGE (o:OptimizationReport {
            tenant_id: $tenant_id,
            generated_at: datetime($timestamp)
        })
        MERGE (t)-[:HAS_OPTIMIZATION_REPORT]->(o)
        WITH o
        UNWIND $suggestions as suggestion
        CREATE (s:OptimizationSuggestion {
            suggestion_id: suggestion.suggestion_id,
            category: suggestion.category,
            title: suggestion.title,
            description: suggestion.description,
            priority: suggestion.priority,
            potential_impact: suggestion.potential_impact,
            implementation_steps: suggestion.implementation_steps,
            created_at: datetime($timestamp)
        })
        MERGE (o)-[:HAS_SUGGESTION]->(s)
        """

        suggestions_data = [
            {
                "suggestion_id": s.suggestion_id,
                "category": s.category,
                "title": s.title,
                "description": s.description,
                "priority": s.priority,
                "potential_impact": s.potential_impact,
                "implementation_steps": s.implementation_steps,
            }
            for s in suggestions
        ]

        await self.db.execute_query(
            query,
            {
                "tenant_id": tenant_id,
                "timestamp": datetime.utcnow().isoformat(),
                "suggestions": suggestions_data,
            },
        )

        logger.info(f"Stored {len(suggestions)} optimization suggestions for {tenant_id}")

    async def get_suggestions(
        self, tenant_id: str, category: Optional[str] = None, min_priority: int = 0
    ) -> list[OptimizationSuggestion]:
        """Get optimization suggestions."""
        query = """
        MATCH (t:Tenant {tenant_id: $tenant_id})-[:HAS_OPTIMIZATION_REPORT]->(o:OptimizationReport)
        MATCH (o)-[:HAS_SUGGESTION]->(s:OptimizationSuggestion)
        WHERE s.priority >= $min_priority
        """

        if category:
            query += " AND s.category = $category"

        query += """
        RETURN s
        ORDER BY s.priority DESC, s.created_at DESC
        """

        params = {"tenant_id": tenant_id, "min_priority": min_priority}
        if category:
            params["category"] = category

        result = await self.db.execute_query(query, params)

        suggestions = []
        for record in result:
            s = record["s"]
            suggestions.append(
                OptimizationSuggestion(
                    suggestion_id=s["suggestion_id"],
                    category=s["category"],
                    title=s["title"],
                    description=s["description"],
                    priority=s["priority"],
                    potential_impact=s["potential_impact"],
                    implementation_steps=s["implementation_steps"],
                )
            )

        return suggestions

    async def auto_apply_optimizations(self, tenant_id: str) -> dict[str, Any]:
        """
        Automatically apply safe optimizations.

        This is a future feature - for now it just logs what would be done.
        """
        suggestions = await self.get_suggestions(tenant_id, min_priority=7)

        applied = []
        skipped = []

        for suggestion in suggestions:
            # Only auto-apply very safe optimizations
            if suggestion.category in ["caching", "indexing"]:
                logger.info(f"Would auto-apply: {suggestion.title}")
                applied.append(suggestion.suggestion_id)
            else:
                skipped.append(
                    {"id": suggestion.suggestion_id, "reason": "requires_manual_review"}
                )

        return {
            "tenant_id": tenant_id,
            "applied_count": len(applied),
            "skipped_count": len(skipped),
            "applied": applied,
            "skipped": skipped,
            "timestamp": datetime.utcnow().isoformat(),
        }

