"""
Personalization Engine for adaptive learning content.

Creates personalized summaries, learning paths, and recommendations
based on user profile, level, goals, and interests.
"""

from typing import Any, Dict, List, Optional

from apps.ai.models.informative_knowledge import (
    ApplicationContext,
    PersonalizedSummary,
    UserLearningProfile,
)
from apps.ai.services.vertex_ai_client import get_vertex_client
from core.db.connection import get_db
from shared.logging import get_logger

logger = get_logger(__name__)


class PersonalizationEngine:
    """
    Engine for creating personalized learning content.

    Adapts content based on:
    - User's knowledge level
    - Learning goals
    - Application context (business, personal, etc.)
    - Learning style and speed
    """

    def __init__(self):
        self.vertex_client = get_vertex_client()
        self.db = get_db()

    async def generate_personalized_summary(
        self,
        graph_id: str,
        user_id: Optional[str] = None,
        level: str = "intermediate",
        focus_contexts: Optional[List[ApplicationContext]] = None,
        goals: Optional[List[str]] = None,
    ) -> PersonalizedSummary:
        """
        Generate personalized summary adapted to user.

        Args:
            graph_id: Book graph ID
            user_id: User ID (gets profile from Neo4j)
            level: beginner/intermediate/advanced/expert
            focus_contexts: Filter by application context
            goals: User's learning goals
        """
        logger.info(f"🎯 Generating personalized summary for level: {level}")

        # Get user profile if provided
        user_profile = None
        if user_id:
            user_profile = await self._get_user_profile(user_id)
            if user_profile:
                level = user_profile.get("knowledge_level", level)
                focus_contexts = focus_contexts or user_profile.get("application_contexts", [])
                goals = goals or user_profile.get("learning_goals", [])

        # Get book data filtered by user preferences
        book_data = await self._get_book_data_filtered(
            graph_id, level, focus_contexts
        )

        # Generate personalized summary with AI
        summary_text = await self._generate_summary_with_ai(
            book_data, level, focus_contexts, goals
        )

        # Create learning path optimized for user
        learning_path = await self._create_personalized_learning_path(
            book_data, level, goals
        )

        # Extract key takeaways relevant to user
        key_takeaways = await self._extract_relevant_takeaways(
            book_data, focus_contexts, goals
        )

        # Estimate time based on user's speed
        total_time = self._estimate_learning_time(book_data, level)

        summary = PersonalizedSummary(
            book_id=graph_id,
            user_id=user_id or "anonymous",
            executive_summary=summary_text,
            key_takeaways=key_takeaways,
            relevant_principles=[],  # Filled from book_data
            recommended_learning_path=learning_path,
            estimated_total_time=total_time,
            adapted_for_level=level,
            adapted_for_goals=goals or [],
            filtered_by_context=focus_contexts or [],
        )

        # Save personalized summary
        await self._save_personalized_summary(summary)

        return summary

    async def _get_user_profile(self, user_id: str) -> Optional[Dict]:
        """Get user profile from Neo4j."""
        query = """
        MATCH (u:User {user_id: $user_id})
        RETURN u.name as name,
               u.knowledge_level as knowledge_level,
               u.learning_goals as learning_goals,
               u.interests as interests,
               u.occupation as occupation
        """

        result = await self.db.execute_query(query, {"user_id": user_id})

        if result and result[0]:
            return dict(result[0])
        return None

    async def _get_book_data_filtered(
        self,
        graph_id: str,
        level: str,
        contexts: Optional[List[ApplicationContext]]
    ) -> Dict:
        """Get book data filtered by user preferences."""

        # Difficulty filter based on level
        difficulty_filters = {
            "beginner": "p.difficulty <= 5",
            "intermediate": "p.difficulty <= 7",
            "advanced": "p.difficulty <= 9",
            "expert": "true"  # No filter
        }

        difficulty_filter = difficulty_filters.get(level, "true")

        # Context filter
        context_filter = ""
        if contexts:
            context_values = [ctx.value for ctx in contexts]
            context_filter = f"AND any(ctx IN p.applies_to WHERE ctx IN {context_values})"

        query = f"""
        MATCH (b:InformativeBook {{graph_id: $graph_id}})

        // Get chapters
        OPTIONAL MATCH (b)-[:HAS_CHAPTER]->(c:Chapter)

        // Get principles filtered by level and context
        OPTIONAL MATCH (c)-[:CONTAINS]->(p:Principle)
        WHERE {difficulty_filter} {context_filter}

        RETURN b.title as title,
               collect(DISTINCT c {{.number, .title}}) as chapters,
               collect(DISTINCT p {{
                 .principle_id, .title, .core_idea, .difficulty,
                 .actionability, .applies_to, .when_to_apply,
                 .how_to_apply, .category
               }}) as principles
        """

        result = await self.db.execute_query(query, {"graph_id": graph_id})

        if result and result[0]:
            return dict(result[0])
        return {}

    async def _generate_summary_with_ai(
        self,
        book_data: Dict,
        level: str,
        contexts: Optional[List],
        goals: Optional[List[str]]
    ) -> str:
        """Generate personalized summary using AI."""

        principles = book_data.get("principles", [])

        prompt = f"""Crea un resumen personalizado de este libro.

LIBRO: {book_data.get('title')}

PRINCIPIOS RELEVANTES ({len(principles)}):
{self._format_principles_for_prompt(principles[:20])}

PERFIL DEL USUARIO:
- Nivel: {level}
- Contextos de interés: {', '.join([str(c) for c in (contexts or [])])}
- Objetivos: {', '.join(goals or ['Aprender el contenido'])}

Crea un resumen que:
1. Se adapte al nivel {level}
2. Enfatice aplicaciones en {', '.join([str(c) for c in (contexts or ['general'])])}
3. Ayude a lograr: {', '.join(goals or ['comprensión general'])}

Si level="beginner": Explica conceptos básicos, evita jerga
Si level="advanced": Análisis profundo, conexiones complejas
Si level="expert": Insights avanzados, aplicaciones sofisticadas

Máximo 400 palabras.

RESUMEN PERSONALIZADO:"""

        try:
            summary = await self.vertex_client.generate(prompt, temperature=0.6)
            return summary
        except:
            return f"Resumen de {book_data.get('title')} con {len(principles)} principios."

    async def _create_personalized_learning_path(
        self,
        book_data: Dict,
        level: str,
        goals: Optional[List[str]]
    ) -> List[str]:
        """Create optimal learning path for user."""

        principles = book_data.get("principles", [])

        # Sort by difficulty and prerequisites
        sorted_principles = sorted(
            principles,
            key=lambda p: (
                len(p.get("prerequisites", [])),  # Prerequisites first
                p.get("difficulty", 5),  # Then by difficulty
                -p.get("importance", 5)  # Then by importance (descending)
            )
        )

        return [p.get("title", "Unknown") for p in sorted_principles]

    async def _extract_relevant_takeaways(
        self,
        book_data: Dict,
        contexts: Optional[List],
        goals: Optional[List[str]]
    ) -> List[str]:
        """Extract key takeaways relevant to user."""

        principles = book_data.get("principles", [])

        # Get core ideas of most important principles
        takeaways = []

        for p in sorted(principles, key=lambda x: x.get("importance", 0), reverse=True)[:10]:
            if p.get("core_idea"):
                takeaways.append(p["core_idea"])

        return takeaways

    def _estimate_learning_time(self, book_data: Dict, level: str) -> int:
        """Estimate total learning time based on level."""

        principles = book_data.get("principles", [])

        # Base time per principle
        base_time = {
            "beginner": 20,
            "intermediate": 15,
            "advanced": 10,
            "expert": 5
        }.get(level, 15)

        total = sum(p.get("difficulty", 5) * base_time / 5 for p in principles)

        return int(total)

    def _format_principles_for_prompt(self, principles: List[Dict]) -> str:
        """Format principles for AI prompt."""
        lines = []
        for p in principles:
            lines.append(f"  • {p.get('title', 'Unknown')}")
            if p.get('core_idea'):
                lines.append(f"    {p['core_idea'][:100]}...")
        return '\n'.join(lines) if lines else "No principles"

    async def _save_personalized_summary(self, summary: PersonalizedSummary):
        """Save personalized summary to Neo4j."""
        query = """
        MATCH (u:User {user_id: $user_id})
        MATCH (b:InformativeBook {graph_id: $book_id})

        CREATE (ps:PersonalizedSummary {
            user_id: $user_id,
            book_id: $book_id,
            summary: $summary,
            key_takeaways: $takeaways,
            learning_path: $learning_path,
            estimated_time: $estimated_time,
            level: $level,
            created_at: datetime()
        })

        MERGE (u)-[:HAS_PERSONALIZED_VIEW]->(ps)
        MERGE (ps)-[:FOR_BOOK]->(b)

        RETURN ps
        """

        await self.db.execute_query(query, {
            "user_id": summary.user_id,
            "book_id": summary.book_id,
            "summary": summary.executive_summary,
            "takeaways": summary.key_takeaways,
            "learning_path": summary.recommended_learning_path,
            "estimated_time": summary.estimated_total_time,
            "level": summary.adapted_for_level,
        })

    async def recommend_next_concepts(
        self,
        user_id: str,
        graph_id: str
    ) -> List[Dict]:
        """Recommend next concepts to learn based on what user already knows."""

        query = """
        MATCH (u:User {user_id: $user_id})
        MATCH (b:InformativeBook {graph_id: $graph_id})-[:HAS_CHAPTER]->(c:Chapter)-[:CONTAINS]->(p:Principle)

        // Get what user already learned
        OPTIONAL MATCH (u)-[:LEARNED]->(learned:Principle)

        // Find principles where prerequisites are met
        WHERE NOT (u)-[:LEARNED]->(p)
          AND (size(p.prerequisites) = 0
               OR all(prereq IN p.prerequisites
                      WHERE exists((u)-[:LEARNED]->(:Principle {title: prereq}))))

        WITH p, learned
        ORDER BY p.importance DESC, p.difficulty ASC

        RETURN collect(p {.title, .core_idea, .difficulty, .actionability})[0..5] as recommendations
        """

        result = await self.db.execute_query(query, {
            "user_id": user_id,
            "graph_id": graph_id
        })

        if result and result[0]:
            return result[0].get("recommendations", [])
        return []

