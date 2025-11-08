"""
Extractor narrativo INCREMENTAL e INTELIGENTE.

Procesa paso a paso, guardando en Neo4j conforme avanza,
usando contexto previo para evitar redundancia.
"""

import uuid
from datetime import datetime

from apps.ai.models.document_types import Character, NarrativeGraph, TimelineEvent
from apps.ai.services.vertex_ai_client import get_vertex_client
from core.db.connection import get_db
from shared.logging import get_logger

logger = get_logger(__name__)


class IncrementalNarrativeExtractor:
    """
    Extractor narrativo incremental que:
    1. Procesa sección por sección
    2. Guarda en Neo4j inmediatamente
    3. Usa contexto acumulado para evitar duplicados
    4. Crea relaciones NEXT entre eventos
    """

    def __init__(self):
        self.vertex_client = get_vertex_client()
        self.db = get_db()

        # Contexto acumulado
        self.known_characters = {}  # name -> Character
        self.known_locations = set()
        self.known_themes = set()
        self.previous_events = []
        self.last_event_id = None
        self.graph_id = None

    async def extract_narrative_incremental(
        self,
        text: str,
        tenant_id: str,
        title: str,
    ) -> NarrativeGraph:
        """
        Extraer narrativa de forma incremental.

        Procesa sección por sección, guardando en Neo4j conforme avanza.
        """
        logger.info(f"🚀 Starting INCREMENTAL narrative extraction: {title}")

        # Crear nodo principal del grafo
        self.graph_id = str(uuid.uuid4())
        await self._create_narrative_graph_node(tenant_id, title)

        # Dividir en secciones
        sections = self._split_into_sections(text)
        logger.info(f"📚 Split into {len(sections)} sections")

        # Procesar cada sección incrementalmente
        for i, section in enumerate(sections, 1):
            logger.info(f"\n{'='*60}")
            logger.info(f"📖 Processing Section {i}/{len(sections)}: {section['title']}")
            logger.info(f"{'='*60}")

            await self._process_section_incremental(section, i, len(sections))

        # Crear resumen final
        logger.info("\n✅ Extraction complete!")
        logger.info(f"   Characters: {len(self.known_characters)}")
        logger.info(f"   Events: {len(self.previous_events)}")
        logger.info(f"   Locations: {len(self.known_locations)}")
        logger.info(f"   Themes: {len(self.known_themes)}")

        # Construir NarrativeGraph final
        graph = NarrativeGraph(
            graph_id=self.graph_id,
            title=title,
            characters=list(self.known_characters.values()),
            timeline=self.previous_events,
            locations=list(self.known_locations),
            themes=list(self.known_themes),
            entities=[],
            relationships=[],
        )

        return graph

    async def _create_narrative_graph_node(self, tenant_id: str, title: str):
        """Crear nodo principal del grafo en Neo4j."""
        query = """
        MERGE (t:Tenant {tenant_id: $tenant_id})
        CREATE (n:NarrativeGraph {
            graph_id: $graph_id,
            title: $title,
            document_type: 'narrative',
            created_at: datetime($created_at)
        })
        MERGE (t)-[:HAS_NARRATIVE_GRAPH]->(n)
        RETURN n
        """

        await self.db.execute_query(
            query,
            {
                "tenant_id": tenant_id,
                "graph_id": self.graph_id,
                "title": title,
                "created_at": datetime.utcnow().isoformat(),
            },
        )

        logger.info(f"✅ Created NarrativeGraph node: {self.graph_id}")

    async def _process_section_incremental(
        self, section: dict, section_num: int, total_sections: int
    ):
        """Procesar una sección de forma incremental con contexto previo."""

        # Construir contexto acumulado para el LLM
        context_summary = self._build_context_summary()

        # Prompt mejorado con contexto
        prompt = self._build_section_analysis_prompt(section, context_summary)

        try:
            # Llamar a LLM con contexto completo
            response = await self.vertex_client.generate_json(
                prompt=prompt,
                temperature=0.3,
            )

            # Procesar respuesta
            await self._process_section_response(response, section)

        except Exception as e:
            logger.error(f"Error processing section {section_num}: {e}")

    def _build_context_summary(self) -> str:
        """Construir resumen del contexto acumulado hasta ahora."""
        parts = []

        if self.known_characters:
            parts.append("PERSONAJES YA IDENTIFICADOS:")
            for name, char in list(self.known_characters.items())[:10]:
                aliases_str = f" (alias: {', '.join(char.aliases)})" if char.aliases else ""
                parts.append(f"  - {name}{aliases_str}: {char.role or 'unknown'}")

        if self.previous_events:
            parts.append("\nÚLTIMOS 3 EVENTOS:")
            for event in self.previous_events[-3:]:
                parts.append(f"  - {event.title}")

        if self.known_locations:
            parts.append(f"\nLUGARES MENCIONADOS: {', '.join(list(self.known_locations)[:10])}")

        if self.known_themes:
            parts.append(f"\nTEMAS IDENTIFICADOS: {', '.join(list(self.known_themes)[:5])}")

        return "\n".join(parts) if parts else "Esta es la primera sección."

    def _build_section_analysis_prompt(self, section: dict, context_summary: str) -> str:
        """Build prompt for analyzing a section with previous context."""
        return f"""Eres un experto literario analizando una narrativa con profunda comprensión contextual.

═══════════════════════════════════════════════════════════════════
CONTEXTO ACUMULADO (lo que ya sabemos de la historia):
═══════════════════════════════════════════════════════════════════
{context_summary}

═══════════════════════════════════════════════════════════════════
SECCIÓN ACTUAL A ANALIZAR: {section['title']}
═══════════════════════════════════════════════════════════════════

TEXTO:
```
{section['text'][:3000]}
```

═══════════════════════════════════════════════════════════════════
INSTRUCCIONES CRÍTICAS PARA EVITAR REDUNDANCIA:
═══════════════════════════════════════════════════════════════════

1. PERSONAJES:
   - USA SIEMPRE los nombres del CONTEXTO PREVIO
   - Si aparece "Rodion" y ya conoces "Raskolnikov" → es el MISMO
   - Añade como alias, NO crees nuevo personaje
   - Solo marca "is_new": true si es un personaje NUNCA mencionado

2. EVENTOS:
   - Extrae SOLO eventos NUEVOS de esta sección
   - NO repitas eventos ya en el contexto
   - Sé muy específico en el título (quién hace qué)

3. RELACIONES ENTRE EVENTOS:
   - Indica cómo este evento se relaciona con el anterior
   - USA relaciones SEMÁNTICAS específicas:
     * "CAUSES" si lo causa directamente
     * "TRIGGERS" si lo desencadena
     * "LEADS_TO" si conduce naturalmente a
     * "MOTIVATES" si motiva psicológicamente
     * "ESCALATES" si intensifica la situación
     * "RESOLVES" si resuelve un conflicto
     * "FORESHADOWS" si presagia algo futuro

4. RELACIONES ENTRE PERSONAJES:
   - Sé MUY específico: no uses "conoce" o "interactúa"
   - USA: LOVES, HATES, HELPS, PURSUES, SUSPECTS, TRUSTS, BETRAYS, etc.
   - Indica la relación emocional/social real

EXTRAE EN FORMATO JSON:
{{
  "new_characters": [
    {{
      "name": "nombre canónico (USA el del CONTEXTO si existe)",
      "aliases": ["variantes del nombre en este texto"],
      "role": "protagonist/antagonist/supporting/minor",
      "description": "descripción psicológica profunda",
      "is_new": true/false,
      "relationships_with_known": [
        {{
          "target": "nombre del otro personaje",
          "relation": "LOVES/HATES/HELPS/SUSPECTS/etc",
          "description": "cómo se relacionan"
        }}
      ]
    }}
  ],
  "events": [
    {{
      "title": "Título específico (quién hace exactamente qué)",
      "description": "Qué pasa, por qué importa (2-3 líneas)",
      "characters": ["lista de nombres YA CONOCIDOS"],
      "location": "lugar (USA nombre ya mencionado)",
      "importance": 1-10,
      "sequence_in_section": 1,
      "relation_to_previous": "CAUSES/LEADS_TO/MOTIVATES/etc (cómo se relaciona con evento anterior)",
      "psychological_impact": "Impacto en los personajes",
      "plot_function": "exposition/rising_action/climax/falling_action/resolution"
    }}
  ],
  "character_interactions": [
    {{
      "character1": "nombre 1",
      "character2": "nombre 2",
      "interaction_type": "CONFRONTS/CONFIDES_IN/ACCUSES/COMFORTS/etc",
      "context": "En qué contexto interactúan"
    }}
  ],
  "new_locations": ["SOLO lugares NO en CONTEXTO"],
  "new_themes": ["SOLO temas NO en CONTEXTO"]
}}

RECUERDA: El objetivo es crear un grafo SEMÁNTICAMENTE RICO donde cada relación
tenga significado específico, no genérico.

JSON:"""

    async def _process_section_response(self, response: dict, section: dict):
        """Procesar respuesta y guardar incrementalmente en Neo4j."""

        # 1. Procesar personajes nuevos o actualizar existentes
        new_chars = response.get("new_characters", [])
        for char_data in new_chars:
            await self._process_character(char_data)

        # 2. Procesar interacciones entre personajes
        interactions = response.get("character_interactions", [])
        for interaction in interactions:
            await self._create_character_relationship(
                char1=interaction.get("character1", "").lower(),
                char2=interaction.get("character2", "").lower(),
                relation_type=interaction.get("interaction_type", "INTERACTS_WITH"),
                context=interaction.get("context", ""),
            )

        # 3. Procesar eventos con relaciones semánticas
        events = response.get("events", [])
        prev_event_in_section = None

        for event_data in events:
            event = await self._process_event(event_data, section)

            if event:
                # Crear relación SEMÁNTICA con evento anterior
                if self.last_event_id:
                    relation_type = event_data.get("relation_to_previous", "HAPPENS_AFTER")
                    await self._create_semantic_event_relationship(
                        self.last_event_id,
                        event.event_id,
                        relation_type,
                        event_data.get("psychological_impact", ""),
                    )

                self.last_event_id = event.event_id
                prev_event_in_section = event

        # 4. Añadir lugares nuevos
        new_locations = response.get("new_locations", [])
        for loc in new_locations:
            if loc and loc.lower() not in self.known_locations:
                self.known_locations.add(loc.lower())
                await self._save_location(loc.lower())

        # 5. Añadir temas nuevos
        new_themes = response.get("new_themes", [])
        for theme in new_themes:
            if theme and theme.lower() not in self.known_themes:
                self.known_themes.add(theme.lower())
                await self._save_theme(theme.lower())

    async def _process_character(self, char_data: dict):
        """Procesar personaje - crear o actualizar."""
        name = char_data.get("name", "").lower().strip()
        if not name:
            return

        # Check if character already exists (por nombre o alias)
        existing_char = self.known_characters.get(name)

        # Check aliases
        if not existing_char:
            for known_name, known_char in self.known_characters.items():
                if name in known_char.aliases or any(
                    alias in char_data.get("aliases", []) for alias in known_char.aliases
                ):
                    existing_char = known_char
                    break

        if existing_char:
            # Actualizar personaje existente
            logger.info(f"  ↻ Updating character: {name}")

            # Merge aliases
            new_aliases = set(existing_char.aliases + char_data.get("aliases", []))
            existing_char.aliases = list(new_aliases)

            # Update description if better
            if char_data.get("description") and len(char_data["description"]) > len(
                existing_char.description or ""
            ):
                existing_char.description = char_data["description"]

            # Update role if specified
            if char_data.get("role"):
                existing_char.role = char_data["role"]

            # Update in Neo4j
            await self._update_character_in_neo4j(existing_char)
        else:
            # Nuevo personaje
            logger.info(f"  ✨ New character: {name}")

            character = Character(
                name=name,
                aliases=char_data.get("aliases", []),
                role=char_data.get("role", "minor"),
                description=char_data.get("description", ""),
                traits=char_data.get("traits", []),
            )

            self.known_characters[name] = character

            # Guardar en Neo4j inmediatamente
            await self._save_character_to_neo4j(character)

    async def _save_character_to_neo4j(self, character: Character):
        """Guardar personaje en Neo4j."""
        query = """
        MATCH (n:NarrativeGraph {graph_id: $graph_id})
        MERGE (c:Character {name: $name, graph_id: $graph_id})
        ON CREATE SET
            c.role = $role,
            c.description = $description,
            c.traits = $traits,
            c.aliases = $aliases,
            c.created_at = datetime()
        MERGE (n)-[:HAS_CHARACTER]->(c)
        RETURN c
        """

        await self.db.execute_query(
            query,
            {
                "graph_id": self.graph_id,
                "name": character.name,
                "role": character.role or "unknown",
                "description": character.description or "",
                "traits": character.traits,
                "aliases": character.aliases,
            },
        )

    async def _update_character_in_neo4j(self, character: Character):
        """Actualizar personaje existente en Neo4j."""
        query = """
        MATCH (c:Character {name: $name, graph_id: $graph_id})
        SET c.aliases = $aliases,
            c.description = $description,
            c.role = $role,
            c.traits = $traits,
            c.updated_at = datetime()
        RETURN c
        """

        await self.db.execute_query(
            query,
            {
                "graph_id": self.graph_id,
                "name": character.name,
                "aliases": character.aliases,
                "description": character.description or "",
                "role": character.role or "unknown",
                "traits": character.traits,
            },
        )

    async def _process_event(self, event_data: dict, section: dict) -> TimelineEvent | None:
        """Procesar evento y guardarlo inmediatamente."""
        event_id = str(uuid.uuid4())

        event = TimelineEvent(
            event_id=event_id,
            title=event_data.get("title", ""),
            description=event_data.get("description", ""),
            timestamp=section["title"],
            entities_involved=event_data.get("characters", []),
            location=event_data.get("location"),
            importance=event_data.get("importance", 5),
            sequence_number=section["number"] * 100 + event_data.get("sequence_in_section", 0),
        )

        if not event.title:
            return None

        self.previous_events.append(event)
        logger.info(f"  📌 Event: {event.title}")

        # Guardar en Neo4j INMEDIATAMENTE
        await self._save_event_to_neo4j(event)

        # Conectar con personajes
        for char_name in event.entities_involved:
            await self._link_character_to_event(char_name.lower(), event_id)

        return event

    async def _save_event_to_neo4j(self, event: TimelineEvent):
        """Guardar evento en Neo4j inmediatamente con relaciones semánticas."""
        # Guardar el evento
        query = """
        MATCH (n:NarrativeGraph {graph_id: $graph_id})
        CREATE (e:TimelineEvent {
            event_id: $event_id,
            title: $title,
            description: $description,
            timestamp: $timestamp,
            importance: $importance,
            sequence_number: $sequence_number,
            graph_id: $graph_id,
            location: $location,
            entities_involved: $entities_involved,
            created_at: datetime()
        })
        MERGE (n)-[:HAS_EVENT]->(e)
        RETURN e
        """

        await self.db.execute_query(
            query,
            {
                "graph_id": self.graph_id,
                "event_id": event.event_id,
                "title": event.title,
                "description": event.description,
                "timestamp": event.timestamp or "",
                "importance": event.importance,
                "sequence_number": event.sequence_number or 0,
                "location": event.location or "",
                "entities_involved": event.entities_involved,
            },
        )

        # Conectar evento con lugar si existe
        if event.location:
            await self._link_event_to_location(event.event_id, event.location)

    async def _create_semantic_event_relationship(
        self, prev_event_id: str, next_event_id: str, relation_type: str, impact: str = ""
    ):
        """
        Crear relación SEMÁNTICA entre eventos consecutivos.

        No usa genérico "NEXT", usa relaciones específicas como:
        CAUSES, TRIGGERS, LEADS_TO, MOTIVATES, FORESHADOWS, etc.
        """
        query = """
        MATCH (e1:TimelineEvent {event_id: $prev_id, graph_id: $graph_id})
        MATCH (e2:TimelineEvent {event_id: $next_id, graph_id: $graph_id})
        CREATE (e1)-[r:EVENT_RELATION {
            type: $relation_type,
            impact: $impact,
            created_at: datetime()
        }]->(e2)
        RETURN e1, r, e2
        """

        await self.db.execute_query(
            query,
            {
                "graph_id": self.graph_id,
                "prev_id": prev_event_id,
                "next_id": next_event_id,
                "relation_type": relation_type,
                "impact": impact,
            },
        )

        logger.info(f"  🔗 {relation_type}: Event {prev_event_id[:8]}... → {next_event_id[:8]}...")

    async def _create_character_relationship(
        self, char1: str, char2: str, relation_type: str, context: str = ""
    ):
        """
        Crear relación ESPECÍFICA entre personajes.

        Usa relaciones semánticas como:
        LOVES, HATES, HELPS, SUSPECTS, TRUSTS, PURSUES, etc.
        """
        if not char1 or not char2 or char1 == char2:
            return

        query = """
        MATCH (c1:Character {name: $char1, graph_id: $graph_id})
        MATCH (c2:Character {name: $char2, graph_id: $graph_id})
        MERGE (c1)-[r:CHARACTER_RELATION {
            type: $relation_type,
            context: $context,
            graph_id: $graph_id
        }]->(c2)
        RETURN c1, r, c2
        """

        await self.db.execute_query(
            query,
            {
                "graph_id": self.graph_id,
                "char1": char1,
                "char2": char2,
                "relation_type": relation_type,
                "context": context,
            },
        )

        logger.info(f"  👥 {char1} -[{relation_type}]→ {char2}")

    async def _link_character_to_event(self, char_name: str, event_id: str):
        """
        Conectar personaje con evento.

        Usa relaciones semánticas cuando sea posible.
        """
        query = """
        MATCH (c:Character {name: $char_name, graph_id: $graph_id})
        MATCH (e:TimelineEvent {event_id: $event_id, graph_id: $graph_id})
        MERGE (c)-[:INVOLVED_IN {
            role_in_event: 'participant'
        }]->(e)
        RETURN c, e
        """

        await self.db.execute_query(
            query,
            {
                "graph_id": self.graph_id,
                "char_name": char_name,
                "event_id": event_id,
            },
        )

    async def _link_event_to_location(self, event_id: str, location: str):
        """Conectar evento con lugar donde ocurre."""
        # Primero asegurar que el lugar existe
        await self._save_location(location.lower())

        query = """
        MATCH (e:TimelineEvent {event_id: $event_id, graph_id: $graph_id})
        MATCH (l:Location {name: $location, graph_id: $graph_id})
        MERGE (e)-[:OCCURS_AT]->(l)
        RETURN e, l
        """

        await self.db.execute_query(
            query,
            {
                "graph_id": self.graph_id,
                "event_id": event_id,
                "location": location.lower(),
            },
        )

    async def _save_location(self, location: str):
        """Guardar lugar en Neo4j."""
        query = """
        MATCH (n:NarrativeGraph {graph_id: $graph_id})
        MERGE (l:Location {name: $name, graph_id: $graph_id})
        MERGE (n)-[:HAS_LOCATION]->(l)
        RETURN l
        """

        await self.db.execute_query(
            query,
            {
                "graph_id": self.graph_id,
                "name": location,
            },
        )

    async def _save_theme(self, theme: str):
        """Guardar tema en Neo4j."""
        query = """
        MATCH (n:NarrativeGraph {graph_id: $graph_id})
        MERGE (t:Theme {name: $name, graph_id: $graph_id})
        MERGE (n)-[:HAS_THEME]->(t)
        RETURN t
        """

        await self.db.execute_query(
            query,
            {
                "graph_id": self.graph_id,
                "name": theme,
            },
        )

    def _split_into_sections(self, text: str) -> list[dict]:
        """Split text into sections."""
        import re

        # Detectar capítulos
        chapter_pattern = r"(CAPÍTULO|Capítulo|CHAPTER|Chapter|PARTE|Parte|BOOK|Libro)\s+([IVX\d]+)"
        chapters = list(re.finditer(chapter_pattern, text))

        sections = []

        if chapters:
            for i, match in enumerate(chapters):
                start = match.start()
                end = chapters[i + 1].start() if i + 1 < len(chapters) else len(text)

                sections.append(
                    {
                        "title": match.group(0),
                        "number": i + 1,
                        "text": text[start:end],
                    }
                )
        else:
            # Dividir por tamaño
            chunk_size = 4000  # caracteres
            for i in range(0, len(text), chunk_size):
                sections.append(
                    {
                        "title": f"Sección {i // chunk_size + 1}",
                        "number": i // chunk_size + 1,
                        "text": text[i : i + chunk_size],
                    }
                )

        return sections
