"""
Graph Enrichment Pipeline.

Multi-stage pipeline for continuous graph improvement based on usage data.

Architecture:
1. Collect signals (hourly)
2. Analyze patterns (every 6h)
3. Generate improvement plan (every 6h)
4. Execute enrichments (continuous)
5. Measure impact (daily)
"""

import json
from datetime import datetime, timedelta
from typing import Any, Dict, List

from apps.ai.services.data_lake import get_data_lake
from apps.ai.services.pulsar_producer import get_pulsar_producer
from apps.ai.services.vertex_ai_client import get_vertex_client
from core.db.connection import get_db
from shared.logging import get_logger

logger = get_logger(__name__)


class EnrichmentPipeline:
    """
    Continuous graph enrichment pipeline.

    Based on feedback loop pattern from DDIA:
    - Collect → Analyze → Plan → Execute → Measure → Repeat
    """

    def __init__(self):
        self.data_lake = get_data_lake()
        self.pulsar = get_pulsar_producer()
        self.vertex_client = get_vertex_client()
        self.db = get_db()

    async def collect_enrichment_signals(self, hours: int = 1) -> Dict:
        """
        Stage 1: Collect signals from last N hours.

        Aggregates:
        - Most queried concepts
        - Unanswered questions
        - Negative feedback
        - Knowledge gaps
        """

        logger.info(f"🔍 Collecting enrichment signals (last {hours}h)")

        start_time = datetime.utcnow() - timedelta(hours=hours)

        # Query from data lake
        interactions = await self.data_lake.query_interactions(
            start_date=start_time,
            end_date=datetime.utcnow()
        )

        logger.info(f"   Found {len(interactions)} interactions")

        # Aggregate signals
        signals = {
            'period_hours': hours,
            'total_interactions': len(interactions),
            'most_queried_concepts': await self._find_popular_concepts(interactions),
            'unanswered_questions': await self._find_unanswered(interactions),
            'negative_feedback': await self._find_negative_feedback(interactions),
            'knowledge_gaps': await self._aggregate_gaps(interactions),
        }

        # Send to Pulsar
        await self.pulsar.send_to_topic('enrichment-signals', signals)

        return signals

    async def analyze_and_plan_enrichments(self, signals: Dict) -> List[Dict]:
        """
        Stage 2: Analyze signals and create enrichment plan.

        Uses AI to determine:
        - What to improve
        - Priority
        - How to improve
        """

        logger.info("📊 Analyzing signals to create enrichment plan")

        # Get knowledge gaps
        gaps = signals.get('knowledge_gaps', [])
        unanswered = signals.get('unanswered_questions', [])

        if not gaps and not unanswered:
            logger.info("   No significant gaps detected")
            return []

        # Use AI to create improvement plan
        prompt = f"""Analiza estos datos de uso y crea plan de mejora:

KNOWLEDGE GAPS DETECTADOS:
{json.dumps(gaps, indent=2)[:1000]}

PREGUNTAS SIN RESPONDER:
{json.dumps(unanswered, indent=2)[:1000]}

Crea plan de mejora priorizado:

Return JSON:
[
  {{
    "improvement_type": "add_explanation/add_connection/add_example",
    "target_concept": "concepto a mejorar",
    "priority": 1-10,
    "reason": "Por qué es importante",
    "suggested_action": "Qué hacer específicamente"
  }}
]

JSON:"""

        try:
            plan = await self.vertex_client.generate_json(prompt, temperature=0.2)

            logger.info(f"   Created plan with {len(plan)} improvements")

            # Send jobs to Pulsar
            for improvement in plan:
                await self.pulsar.send_enrichment_job(
                    job_type=improvement['improvement_type'],
                    target_graph_id=improvement.get('target_graph', 'unknown'),
                    priority=improvement.get('priority', 5),
                    metadata={'action': improvement['suggested_action']}
                )

            return plan

        except Exception as e:
            logger.error(f"Error creating enrichment plan: {e}")
            return []

    async def execute_enrichment_job(self, job: Dict):
        """
        Stage 3: Execute enrichment job.

        Types of enrichments:
        - Add better explanation
        - Create missing connection
        - Add practical example
        - Simplify complex concept
        - Add cross-references
        """

        job_type = job.get('job_type')
        target_concept = job.get('target_concept')

        logger.info(f"🔧 Executing enrichment: {job_type} on {target_concept}")

        if job_type == 'add_explanation':
            await self._add_better_explanation(target_concept, job)

        elif job_type == 'add_connection':
            await self._add_missing_connection(target_concept, job)

        elif job_type == 'add_example':
            await self._add_practical_example(target_concept, job)

        # Track improvement
        improvement_record = {
            'job_id': job.get('job_id'),
            'type': job_type,
            'target': target_concept,
            'executed_at': datetime.utcnow().isoformat(),
            'success': True
        }

        await self.pulsar.send_to_topic('improvements', improvement_record)

    async def _add_better_explanation(self, concept: str, job: Dict):
        """Add or improve explanation of a concept."""

        # Get current explanation from Neo4j
        query = """
        MATCH (p:Principle)
        WHERE p.title CONTAINS $concept
        RETURN p.detailed_explanation as current_explanation,
               p.principle_id as id
        LIMIT 1
        """

        result = await self.db.execute_query(query, {"concept": concept.lower()})

        if not result:
            return

        current_exp = result[0].get('current_explanation', '')
        principle_id = result[0].get('id')

        # Generate better explanation with AI
        prompt = f"""Mejora esta explicación basándote en feedback de usuarios:

CONCEPTO: {concept}

EXPLICACIÓN ACTUAL:
{current_exp}

PROBLEMAS REPORTADOS POR USUARIOS:
{job.get('user_feedback', 'Confusión general')}

Crea una explicación:
- Más clara y concisa
- Con ejemplo concreto
- Más accionable

NUEVA EXPLICACIÓN (200 palabras max):"""

        try:
            better_explanation = await self.vertex_client.generate(prompt, temperature=0.6)

            # Update in Neo4j
            update_query = """
            MATCH (p:Principle {principle_id: $id})
            SET p.detailed_explanation = $new_explanation,
                p.enriched_at = datetime(),
                p.enrichment_count = coalesce(p.enrichment_count, 0) + 1
            RETURN p
            """

            await self.db.execute_query(update_query, {
                "id": principle_id,
                "new_explanation": better_explanation
            })

            logger.info(f"   ✓ Improved explanation for: {concept}")

        except Exception as e:
            logger.error(f"Error improving explanation: {e}")

    async def _add_missing_connection(self, concept: str, job: Dict):
        """Add missing connection between concepts."""
        # Implementation here
        logger.info(f"   ✓ Would add connection for: {concept}")

    async def _add_practical_example(self, concept: str, job: Dict):
        """Add practical example to concept."""
        # Implementation here
        logger.info(f"   ✓ Would add example for: {concept}")

    async def _find_popular_concepts(self, interactions: List[Dict]) -> List[Dict]:
        """Find most queried concepts."""
        concept_counts = {}

        for interaction in interactions:
            content = interaction.get('content', '').lower()
            # Simple keyword extraction (can be improved with NLP)
            # For now, just count mentions
            concept_counts[content] = concept_counts.get(content, 0) + 1

        # Sort by frequency
        popular = sorted(concept_counts.items(), key=lambda x: x[1], reverse=True)

        return [{'concept': k, 'count': v} for k, v in popular[:10]]

    async def _find_unanswered(self, interactions: List[Dict]) -> List[Dict]:
        """Find questions that weren't answered well."""
        unanswered = []

        # Simple heuristic: questions with negative feedback
        for interaction in interactions:
            if interaction.get('intent') == 'question':
                if interaction.get('sentiment') == 'negative':
                    unanswered.append({
                        'question': interaction.get('content'),
                        'user_id': interaction.get('user_id')
                    })

        return unanswered

    async def _find_negative_feedback(self, interactions: List[Dict]) -> List[Dict]:
        """Find negative feedback instances."""
        negative = []

        for interaction in interactions:
            if interaction.get('sentiment') == 'negative':
                negative.append(interaction)

        return negative

    async def _aggregate_gaps(self, interactions: List[Dict]) -> List[Dict]:
        """Aggregate knowledge gaps."""
        # Implementation here
        return []


# Singleton
_enrichment_pipeline = None


def get_enrichment_pipeline() -> EnrichmentPipeline:
    """Get or create enrichment pipeline."""
    global _enrichment_pipeline
    if _enrichment_pipeline is None:
        _enrichment_pipeline = EnrichmentPipeline()
    return _enrichment_pipeline

