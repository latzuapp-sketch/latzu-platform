"""
Continuous Improvement Feedback Loop.

Self-optimizing system based on "Designing Data-Intensive Applications":
- Capture all interactions
- Detect patterns and gaps
- Generate improvements
- Apply to graph
- Measure impact
- Repeat continuously
"""

import asyncio
from datetime import datetime, timedelta
from typing import Dict, List

from apps.ai.services.data_lake import get_data_lake
from apps.ai.tasks.enrichment_pipeline import get_enrichment_pipeline
from shared.logging import get_logger

logger = get_logger(__name__)


class ContinuousImprovementLoop:
    """
    Self-optimizing feedback loop.

    Runs continuously to improve knowledge graphs based on usage.

    Cycle:
    1. Every hour: Collect signals
    2. Every 6 hours: Analyze & plan improvements
    3. Continuous: Execute improvement jobs
    4. Every 24 hours: Measure impact
    """

    def __init__(self):
        self.data_lake = get_data_lake()
        self.enrichment_pipeline = get_enrichment_pipeline()
        self.running = False

    async def start_continuous_loop(self):
        """Start the continuous improvement loop."""

        logger.info("🔄 Starting Continuous Improvement Loop")
        logger.info("   Collecting signals every hour")
        logger.info("   Planning improvements every 6 hours")
        logger.info("   Measuring impact daily")

        self.running = True

        # Run tasks concurrently
        await asyncio.gather(
            self._hourly_signal_collection(),
            self._six_hour_planning(),
            self._daily_impact_measurement(),
        )

    async def _hourly_signal_collection(self):
        """Collect signals every hour."""

        while self.running:
            try:
                logger.info("\n⏰ Hourly signal collection")

                signals = await self.enrichment_pipeline.collect_enrichment_signals(hours=1)

                logger.info(f"   Signals collected: {signals.get('total_interactions', 0)} interactions")

                # Wait 1 hour
                await asyncio.sleep(3600)

            except Exception as e:
                logger.error(f"Error in hourly collection: {e}")
                await asyncio.sleep(60)  # Wait 1 min on error

    async def _six_hour_planning(self):
        """Plan improvements every 6 hours."""

        while self.running:
            try:
                logger.info("\n📊 6-hour planning cycle")

                # Get signals from last 6 hours
                signals = await self.enrichment_pipeline.collect_enrichment_signals(hours=6)

                # Create improvement plan
                plan = await self.enrichment_pipeline.analyze_and_plan_enrichments(signals)

                logger.info(f"   Improvement plan: {len(plan)} jobs queued")

                # Wait 6 hours
                await asyncio.sleep(21600)

            except Exception as e:
                logger.error(f"Error in planning: {e}")
                await asyncio.sleep(300)  # Wait 5 min on error

    async def _daily_impact_measurement(self):
        """Measure impact of improvements daily."""

        while self.running:
            try:
                logger.info("\n📈 Daily impact measurement")

                # Get all graphs
                query = """
                MATCH (g)
                WHERE g:InformativeBook OR g:NarrativeGraph
                RETURN g.graph_id as graph_id, g.title as title
                """

                graphs = await self.db.execute_query(query, {})

                for graph in graphs:
                    graph_id = graph.get('graph_id')

                    # Get metrics
                    metrics = await self.data_lake.get_aggregated_metrics(graph_id, days=7)

                    # Calculate quality improvement
                    quality_change = await self._calculate_quality_change(graph_id)

                    logger.info(f"   {graph.get('title')}: quality Δ {quality_change:+.1%}")

                # Wait 24 hours
                await asyncio.sleep(86400)

            except Exception as e:
                logger.error(f"Error in impact measurement: {e}")
                await asyncio.sleep(3600)  # Wait 1h on error

    async def _calculate_quality_change(self, graph_id: str) -> float:
        """Calculate quality improvement over time."""

        # Get metrics from 7 days ago vs now
        week_ago = datetime.utcnow() - timedelta(days=7)

        old_metrics = await self.data_lake.get_aggregated_metrics(graph_id, days=7)
        current_metrics = await self.data_lake.get_aggregated_metrics(graph_id, days=1)

        # Simple quality score (can be improved)
        old_quality = old_metrics.get('avg_session_length', 0)
        current_quality = current_metrics.get('avg_session_length', 0)

        if old_quality == 0:
            return 0.0

        return (current_quality - old_quality) / old_quality

    def stop(self):
        """Stop the continuous loop."""
        self.running = False
        logger.info("🛑 Stopping Continuous Improvement Loop")


# Singleton
_feedback_loop = None


def get_feedback_loop() -> ContinuousImprovementLoop:
    """Get or create feedback loop."""
    global _feedback_loop
    if _feedback_loop is None:
        _feedback_loop = ContinuousImprovementLoop()
    return _feedback_loop


# Scheduled tasks (can be run with Celery Beat or cron)
async def run_hourly_collection():
    """Task to run every hour."""
    pipeline = get_enrichment_pipeline()
    await pipeline.collect_enrichment_signals(hours=1)


async def run_six_hour_planning():
    """Task to run every 6 hours."""
    pipeline = get_enrichment_pipeline()
    signals = await pipeline.collect_enrichment_signals(hours=6)
    await pipeline.analyze_and_plan_enrichments(signals)


async def run_daily_impact():
    """Task to run daily."""
    loop = get_feedback_loop()
    # Implementation here
    pass

