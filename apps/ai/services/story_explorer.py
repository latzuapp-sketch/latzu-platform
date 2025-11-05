"""
Interactive Story Explorer - Tutor literario interactivo.

Usa el knowledge graph para crear experiencias interactivas de lectura.
"""

from typing import Any, Dict, List, Optional

from apps.ai.services.vertex_ai_client import get_vertex_client
from core.db.connection import get_db
from shared.logging import get_logger

logger = get_logger(__name__)


class StoryExplorerService:
    """
    Servicio para explorar historias de forma interactiva.

    Características:
    - Resúmenes adaptativos según interés
    - Exploración por personaje/tema/cronología
    - Preguntas interactivas para entender mejor
    - Comparaciones y análisis
    - Opciones de profundización
    """

    def __init__(self):
        self.vertex_client = get_vertex_client()
        self.db = get_db()

    async def get_story_overview(self, graph_id: str) -> Dict:
        """Obtener overview de la historia."""
        query = """
        MATCH (n:NarrativeGraph {graph_id: $graph_id})
        OPTIONAL MATCH (n)-[:HAS_CHARACTER]->(c:Character)
        OPTIONAL MATCH (n)-[:HAS_EVENT]->(e:TimelineEvent)
        OPTIONAL MATCH (n)-[:HAS_THEME]->(t:Theme)

        RETURN n.title as titulo,
               count(DISTINCT c) as num_personajes,
               count(DISTINCT e) as num_eventos,
               collect(DISTINCT c.name)[0..5] as personajes_principales,
               collect(DISTINCT t.name) as temas,
               collect(DISTINCT c {.name, .role})[0..3] as protagonistas
        """

        result = await self.db.execute_query(query, {"graph_id": graph_id})

        if result:
            return dict(result[0])
        return {}

    async def get_interactive_summary(
        self,
        graph_id: str,
        style: str = "concise",
        focus: Optional[str] = None
    ) -> str:
        """
        Generar resumen interactivo adaptado al usuario.

        Args:
            style: "concise", "detailed", "academic", "casual"
            focus: "characters", "themes", "plot", None (all)
        """
        # Obtener datos del grafo
        story_data = await self._get_complete_story_data(graph_id)

        # Construir prompt para resumen personalizado
        prompt = f"""Eres un tutor literario experto. Crea un resumen de esta historia.

ESTILO: {style}
ENFOQUE: {focus or 'general - todos los aspectos'}

DATOS DE LA HISTORIA:
- Título: {story_data.get('title')}
- Personajes: {', '.join([c['name'] for c in story_data.get('characters', [])[:5]])}
- Temas: {', '.join(story_data.get('themes', []))}
- Eventos clave: {len(story_data.get('events', []))} eventos

TIMELINE CAUSAL (primeros 10 eventos):
{self._format_timeline_for_prompt(story_data.get('events', [])[:10])}

RED DE PERSONAJES:
{self._format_characters_for_prompt(story_data.get('characters', [])[:8])}

TEMAS Y SU EXPLORACIÓN:
{self._format_themes_for_prompt(story_data.get('theme_analysis', []))}

Crea un resumen {style} enfocado en {focus or 'toda la historia'}.

Si style="casual": Usa lenguaje accesible, como explicando a un amigo
Si style="academic": Usa análisis crítico literario profesional
Si style="concise": Máximo 300 palabras, lo esencial
Si style="detailed": Profundo, 500-800 palabras

Si focus="characters": Enfócate en desarrollo de personajes y relaciones
Si focus="themes": Enfócate en temas y su exploración
Si focus="plot": Enfócate en eventos y causalidad

RESUMEN:"""

        try:
            summary = await self.vertex_client.generate(
                prompt=prompt,
                temperature=0.6
            )
            return summary
        except Exception as e:
            logger.error(f"Error generating summary: {e}")
            return "Error generando resumen."

    async def explore_character(self, graph_id: str, character_name: str) -> Dict:
        """Exploración profunda de un personaje."""
        query = """
        MATCH (c:Character)
        WHERE c.graph_id = $graph_id
          AND c.name CONTAINS $char_name

        // Sus acciones
        OPTIONAL MATCH (c)-[action:COMMITS|SUFFERS_FROM|WITNESSES]->(e:TimelineEvent)

        // Sus relaciones
        OPTIONAL MATCH (c)-[r:CHARACTER_RELATION]->(other:Character)

        // Temas que encarna
        OPTIONAL MATCH (c)-[emb:EMBODIES]->(theme:Theme)

        // Estado psicológico
        OPTIONAL MATCH (c)-[ps:HAS_PSYCHOLOGICAL_STATE]->(state)

        // Eventos donde aparece
        OPTIONAL MATCH (c)-[:INVOLVED_IN]->(event:TimelineEvent)

        RETURN c,
               collect(DISTINCT {
                 accion: type(action),
                 evento: e.title,
                 secuencia: e.sequence_number
               }) as acciones,

               collect(DISTINCT {
                 con: other.name,
                 tipo: r.type,
                 contexto: r.emotional_context
               }) as relaciones,

               collect(DISTINCT {
                 tema: theme.name,
                 como: emb.internal_journey
               }) as temas_encarnados,

               collect(DISTINCT event.title)[0..20] as apariciones
        """

        result = await self.db.execute_query(query, {
            "graph_id": graph_id,
            "char_name": character_name.lower()
        })

        if result and result[0]:
            return dict(result[0])
        return {}

    async def get_section_context(self, graph_id: str, section_number: int) -> Dict:
        """Obtener contexto completo de una sección específica."""
        query = """
        MATCH (e:TimelineEvent)
        WHERE e.graph_id = $graph_id
          AND (e.timestamp CONTAINS $section_str
               OR e.sequence_number >= $seq_start
               AND e.sequence_number < $seq_end)

        // Personajes involucrados
        OPTIONAL MATCH (c:Character)-[:INVOLVED_IN]->(e)

        // Relaciones causales
        OPTIONAL MATCH (e)-[er:EVENT_RELATION]->(next_e:TimelineEvent)
        OPTIONAL MATCH (prev_e:TimelineEvent)-[per:EVENT_RELATION]->(e)

        // Temas explorados
        OPTIONAL MATCH (e)-[te:SEMANTIC_RELATION]->(theme:Theme)
        WHERE te.type = "EXPLORES"

        // Lugares
        OPTIONAL MATCH (e)-[:OCCURS_AT]->(loc:Location)

        RETURN collect(DISTINCT {
          evento: e.title,
          descripcion: e.description,
          importancia: e.importance,
          secuencia: e.sequence_number,

          personajes: collect(DISTINCT c.name),
          lugar: loc.name,

          causado_por: {
            evento: prev_e.title,
            como: per.type,
            por_que: per.explanation
          },

          causa: {
            evento: next_e.title,
            como: er.type,
            link_psicologico: er.psychological_link
          },

          temas: collect(DISTINCT {
            tema: theme.name,
            manifestacion: te.specific_manifestation
          })
        }) as eventos_seccion
        """

        section_str = str(section_number)
        seq_start = section_number * 100
        seq_end = (section_number + 1) * 100

        result = await self.db.execute_query(query, {
            "graph_id": graph_id,
            "section_str": section_str,
            "seq_start": seq_start,
            "seq_end": seq_end
        })

        return {"section": section_number, "events": result[0] if result else []}

    async def answer_question_with_context(
        self,
        graph_id: str,
        question: str
    ) -> str:
        """
        Responder pregunta sobre la historia usando TODO el grafo.
        """
        # Obtener contexto relevante del grafo
        context = await self._get_relevant_context_for_question(graph_id, question)

        # Prompt para respuesta con contexto ultra rico
        prompt = f"""Eres un tutor literario experto explicando esta historia a un estudiante.

PREGUNTA DEL ESTUDIANTE:
"{question}"

CONTEXTO RELEVANTE DEL GRAFO DE CONOCIMIENTO:

PERSONAJES RELEVANTES:
{self._format_characters_context(context.get('characters', []))}

EVENTOS RELEVANTES:
{self._format_events_context(context.get('events', []))}

TEMAS RELACIONADOS:
{self._format_themes_context(context.get('themes', []))}

RELACIONES CAUSALES:
{self._format_causal_chain(context.get('causal_chain', []))}

Responde de forma:
- Clara y accesible
- Con ejemplos específicos del texto
- Mencionando conexiones causales cuando sea relevante
- Profundizando en simbolismo si aplica
- Sugiriendo qué más explorar si es útil

RESPUESTA:"""

        try:
            answer = await self.vertex_client.generate(
                prompt=prompt,
                temperature=0.7,
                max_tokens=1000
            )
            return answer
        except Exception as e:
            logger.error(f"Error answering question: {e}")
            return "Lo siento, hubo un error procesando tu pregunta."

    async def get_exploration_options(self, graph_id: str) -> Dict:
        """Obtener opciones de exploración disponibles."""
        overview = await self.get_story_overview(graph_id)

        return {
            "story_title": overview.get("titulo"),
            "options": [
                {
                    "id": "timeline",
                    "name": "📖 Explorar Cronológicamente",
                    "description": "Sigue la historia evento por evento en orden"
                },
                {
                    "id": "character",
                    "name": "👤 Explorar por Personaje",
                    "description": f"Sigue a {overview.get('personajes_principales', [])[0] if overview.get('personajes_principales') else 'un personaje'}",
                    "characters_available": overview.get("personajes_principales", [])
                },
                {
                    "id": "theme",
                    "name": "🎭 Explorar por Tema",
                    "description": "Analiza cómo se desarrolla un tema",
                    "themes_available": overview.get("temas", [])
                },
                {
                    "id": "key_moments",
                    "name": "⭐ Solo Momentos Clave",
                    "description": "Los eventos más importantes"
                },
                {
                    "id": "ask_anything",
                    "name": "💬 Preguntar lo que quieras",
                    "description": "Haz cualquier pregunta sobre la historia"
                },
                {
                    "id": "compare",
                    "name": "🔍 Comparar Personajes",
                    "description": "Compara dos personajes y sus arcos"
                }
            ]
        }

    async def _get_relevant_context_for_question(self, graph_id: str, question: str) -> Dict:
        """Obtener contexto relevante del grafo para una pregunta."""
        # Detectar qué busca el usuario
        question_lower = question.lower()

        context = {
            "characters": [],
            "events": [],
            "themes": [],
            "causal_chain": []
        }

        # Si pregunta sobre personaje
        if "raskolnikov" in question_lower or "protagonista" in question_lower:
            char_data = await self.explore_character(graph_id, "raskolnikov")
            context["characters"].append(char_data)

        # Si pregunta "por qué"
        if "por qué" in question_lower or "por que" in question_lower:
            # Obtener cadena causal
            causal = await self._get_causal_chain(graph_id)
            context["causal_chain"] = causal

        # Obtener eventos relevantes
        context["events"] = await self._get_key_events(graph_id, limit=10)

        return context

    async def _get_complete_story_data(self, graph_id: str) -> Dict:
        """Obtener datos completos de la historia."""
        query = """
        MATCH (n:NarrativeGraph {graph_id: $graph_id})
        OPTIONAL MATCH (n)-[:HAS_CHARACTER]->(c:Character)
        OPTIONAL MATCH (n)-[:HAS_EVENT]->(e:TimelineEvent)
        OPTIONAL MATCH (n)-[:HAS_THEME]->(t:Theme)

        RETURN n.title as title,
               collect(DISTINCT c {.name, .role, .description}) as characters,
               collect(DISTINCT e {.title, .description, .sequence_number, .importance}) as events,
               collect(DISTINCT t.name) as themes
        """

        result = await self.db.execute_query(query, {"graph_id": graph_id})
        return dict(result[0]) if result else {}

    async def _get_key_events(self, graph_id: str, limit: int = 10) -> List[Dict]:
        """Obtener eventos clave."""
        query = """
        MATCH (e:TimelineEvent)
        WHERE e.graph_id = $graph_id
          AND e.importance >= 7
        RETURN e {.title, .description, .importance, .sequence_number}
        ORDER BY e.sequence_number
        LIMIT $limit
        """

        result = await self.db.execute_query(query, {
            "graph_id": graph_id,
            "limit": limit
        })

        return [dict(r) for r in result] if result else []

    async def _get_causal_chain(self, graph_id: str) -> List[Dict]:
        """Obtener cadena causal de eventos."""
        query = """
        MATCH (e1:TimelineEvent)-[r:EVENT_RELATION]->(e2:TimelineEvent)
        WHERE e1.graph_id = $graph_id
          AND r.type IN ["CAUSES", "MOTIVATES", "TRIGGERS", "LEADS_TO"]
        RETURN e1.title as evento,
               r.type as tipo_relacion,
               r.explanation as por_que,
               e2.title as siguiente
        ORDER BY e1.sequence_number
        LIMIT 20
        """

        result = await self.db.execute_query(query, {"graph_id": graph_id})
        return [dict(r) for r in result] if result else []

    def _format_timeline_for_prompt(self, events: List[Dict]) -> str:
        """Formatear timeline para prompt."""
        lines = []
        for event in events:
            lines.append(f"  {event.get('sequence_number', '?')}. {event.get('title', 'Unknown')}")
            if event.get('description'):
                lines.append(f"     {event['description'][:100]}...")
        return '\n'.join(lines) if lines else "No events"

    def _format_characters_for_prompt(self, characters: List[Dict]) -> str:
        """Formatear personajes para prompt."""
        lines = []
        for char in characters:
            lines.append(f"  • {char.get('name', '?').upper()} ({char.get('role', 'unknown')})")
            if char.get('description'):
                lines.append(f"    {char['description'][:120]}...")
        return '\n'.join(lines) if lines else "No characters"

    def _format_themes_for_prompt(self, themes: List[Dict]) -> str:
        """Formatear temas para prompt."""
        lines = []
        for theme in themes:
            if isinstance(theme, str):
                lines.append(f"  • {theme.upper()}")
            elif isinstance(theme, dict):
                lines.append(f"  • {theme.get('name', '?').upper()}")
                if theme.get('description'):
                    lines.append(f"    {theme['description'][:100]}...")
        return '\n'.join(lines) if lines else "No themes"

    def _format_events_context(self, events: List[Dict]) -> str:
        """Formatear eventos con contexto."""
        lines = []
        for event in events[:10]:
            title = event.get('e', {}).get('title') if isinstance(event.get('e'), dict) else event.get('title', 'Unknown')
            lines.append(f"  • {title}")
        return '\n'.join(lines) if lines else "None"

    def _format_characters_context(self, characters: List[Dict]) -> str:
        """Formatear personajes con contexto."""
        lines = []
        for char in characters[:8]:
            char_data = char.get('c', {}) if isinstance(char.get('c'), dict) else char
            name = char_data.get('name', 'Unknown')
            role = char_data.get('role', '')
            lines.append(f"  • {name} ({role})")
        return '\n'.join(lines) if lines else "None"

    def _format_themes_context(self, themes: List) -> str:
        """Formatear temas con contexto."""
        if not themes:
            return "None"
        return '  • ' + '\n  • '.join([str(t) for t in themes[:5]])

    def _format_causal_chain(self, chain: List[Dict]) -> str:
        """Formatear cadena causal."""
        lines = []
        for link in chain[:10]:
            lines.append(f"  {link.get('evento', '?')} -[{link.get('tipo_relacion', '?')}]→ {link.get('siguiente', '?')}")
            if link.get('por_que'):
                lines.append(f"    Por qué: {link['por_que'][:80]}...")
        return '\n'.join(lines) if lines else "No causal chain available"


