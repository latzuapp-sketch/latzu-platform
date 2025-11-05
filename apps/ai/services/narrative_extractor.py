"""Specialized extractor for narrative/story documents."""

import json
import uuid
from datetime import datetime
from typing import Any, Optional

from apps.ai.models.document_types import Character, NarrativeGraph, TimelineEvent
from apps.ai.services.vertex_ai_client import get_vertex_client
from core.db.connection import get_db
from shared.logging import get_logger

logger = get_logger(__name__)


class NarrativeExtractorService:
    """
    Servicio especializado para extraer estructura narrativa de historias.

    Para novelas como Crimen y Castigo, extrae:
    - Timeline de eventos
    - Personajes y relaciones
    - Lugares
    - Temas
    - Arco narrativo
    """

    def __init__(self):
        self.vertex_client = get_vertex_client()
        self.db = get_db()

    async def extract_narrative(
        self,
        text: str,
        tenant_id: str,
        title: str,
    ) -> NarrativeGraph:
        """Extract narrative structure from story text."""

        logger.info(f"Extracting narrative structure from: {title}")

        # Split into chapters or sections
        sections = self._split_into_sections(text)
        logger.info(f"Split into {len(sections)} sections")

        # Extract components in parallel
        characters = await self._extract_characters(text, sections)
        timeline = await self._extract_timeline(text, sections, characters)
        locations = await self._extract_locations(text)
        themes = await self._extract_themes(text)
        plot_structure = await self._extract_plot_structure(text, timeline)
        relationships = await self._extract_relationships(characters, timeline)

        # Create narrative graph
        graph = NarrativeGraph(
            graph_id=str(uuid.uuid4()),
            title=title,
            timeline=timeline,
            characters=characters,
            locations=locations,
            themes=themes,
            **plot_structure,
        )

        # Convert to standard format for storage
        graph.entities = self._convert_to_entities(characters, locations, themes)
        graph.relationships = self._convert_to_relationships(
            characters, timeline, relationships
        )

        # Save to Neo4j
        await self._save_to_neo4j(graph, tenant_id)

        logger.info(f"✅ Narrative graph created: {graph.graph_id}")
        return graph

    def _split_into_sections(self, text: str) -> list[dict]:
        """Split text into sections (chapters, parts, etc.)."""
        sections = []

        # Try to detect chapter markers
        import re
        chapter_pattern = r'(CAPÍTULO|Capítulo|CHAPTER|Chapter|PARTE|Parte)\s+([IVX\d]+)'

        chapters = list(re.finditer(chapter_pattern, text))

        if chapters:
            for i, match in enumerate(chapters):
                start = match.start()
                end = chapters[i + 1].start() if i + 1 < len(chapters) else len(text)

                sections.append({
                    "title": match.group(0),
                    "number": i + 1,
                    "text": text[start:end],
                    "start_pos": start,
                    "end_pos": end,
                })
        else:
            # No chapters detected, split by paragraphs or size
            chunk_size = 5000  # characters
            for i in range(0, len(text), chunk_size):
                sections.append({
                    "title": f"Sección {i // chunk_size + 1}",
                    "number": i // chunk_size + 1,
                    "text": text[i:i + chunk_size],
                    "start_pos": i,
                    "end_pos": min(i + chunk_size, len(text)),
                })

        return sections

    async def _extract_characters(self, full_text: str, sections: list[dict]) -> list[Character]:
        """Extract all characters from the narrative."""

        # Take samples from different parts
        sample_text = self._get_representative_sample(sections, max_words=3000)

        prompt = f"""Analiza esta narrativa y extrae TODOS los personajes.

TEXTO (muestra representativa):
```
{sample_text}
```

Para CADA personaje, extrae:
- Nombre completo
- Alias o formas alternativas del nombre
- Rol (protagonist/antagonist/supporting/minor)
- Descripción breve
- Rasgos de personalidad

Return JSON:
[
  {{
    "name": "nombre principal",
    "aliases": ["alias1", "apodo"],
    "role": "protagonist",
    "description": "descripción del personaje",
    "traits": ["rasgo1", "rasgo2"]
  }}
]

JSON:"""

        try:
            if not self.vertex_client.is_available():
                # Fallback básico
                return self._extract_characters_basic(full_text)

            characters_data = await self.vertex_client.generate_json(prompt, temperature=0.2)

            characters = []
            if isinstance(characters_data, list):
                for char_data in characters_data:
                    character = Character(
                        name=char_data.get("name", "").lower(),
                        aliases=[a.lower() for a in char_data.get("aliases", [])],
                        role=char_data.get("role"),
                        description=char_data.get("description"),
                        traits=char_data.get("traits", []),
                    )
                    characters.append(character)

            logger.info(f"✓ Extracted {len(characters)} characters")
            return characters

        except Exception as e:
            logger.error(f"Error extracting characters: {e}")
            return self._extract_characters_basic(full_text)

    def _extract_characters_basic(self, text: str) -> list[Character]:
        """Basic character extraction using name patterns."""
        import re

        # Find capitalized names (simple heuristic)
        names = set()
        pattern = r'\b([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+(?:\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)?)\b'

        for match in re.finditer(pattern, text[:10000]):
            name = match.group(1)
            if len(name) > 3 and name not in ['Capítulo', 'Parte']:
                names.add(name)

        characters = []
        for name in list(names)[:20]:  # Limit to 20
            characters.append(Character(
                name=name.lower(),
                role="unknown"
            ))

        return characters

    async def _extract_timeline(
        self, full_text: str, sections: list[dict], characters: list[Character]
    ) -> list[TimelineEvent]:
        """Extract timeline of events."""

        timeline = []
        character_names = [c.name for c in characters]

        for section in sections[:10]:  # Process first 10 sections
            prompt = f"""Extrae los eventos principales de esta sección de la narrativa.

SECCIÓN: {section['title']}

TEXTO:
```
{section['text'][:2000]}
```

PERSONAJES CONOCIDOS: {', '.join(character_names[:10])}

Extrae eventos clave:
- Qué sucede
- Quiénes están involucrados
- Dónde ocurre (si se menciona)
- Importancia (1-10)

Return JSON:
[
  {{
    "title": "título breve del evento",
    "description": "descripción",
    "chapter": "{section['title']}",
    "entities": ["personaje1", "personaje2"],
    "location": "lugar",
    "importance": 7
  }}
]

JSON:"""

            try:
                if not self.vertex_client.is_available():
                    continue

                events_data = await self.vertex_client.generate_json(prompt, temperature=0.3)

                if isinstance(events_data, list):
                    for i, event_data in enumerate(events_data):
                        event = TimelineEvent(
                            event_id=str(uuid.uuid4()),
                            title=event_data.get("title", ""),
                            description=event_data.get("description", ""),
                            timestamp=event_data.get("chapter", section['title']),
                            entities_involved=event_data.get("entities", []),
                            location=event_data.get("location"),
                            importance=event_data.get("importance", 5),
                            sequence_number=section['number'] * 100 + i,
                        )
                        timeline.append(event)

            except Exception as e:
                logger.warning(f"Error extracting timeline from section {section['title']}: {e}")
                continue

        # Sort by sequence
        timeline.sort(key=lambda e: e.sequence_number or 0)

        logger.info(f"✓ Extracted {len(timeline)} timeline events")
        return timeline

    async def _extract_locations(self, text: str) -> list[str]:
        """Extract locations mentioned in the narrative."""
        sample = ' '.join(text.split()[:2000])

        prompt = f"""Extrae TODOS los lugares mencionados en este texto.

TEXTO:
```
{sample}
```

Return solo una lista JSON de nombres de lugares:
["lugar1", "lugar2", "lugar3"]

JSON:"""

        try:
            if not self.vertex_client.is_available():
                return ["lugar desconocido"]

            locations = await self.vertex_client.generate_json(prompt, temperature=0.1)
            if isinstance(locations, list):
                return [loc.lower() for loc in locations]
            return []
        except Exception as e:
            logger.error(f"Error extracting locations: {e}")
            return []

    async def _extract_themes(self, text: str) -> list[str]:
        """Extract main themes."""
        sample = ' '.join(text.split()[:3000])

        prompt = f"""Identifica los temas principales de esta narrativa.

TEXTO (muestra):
```
{sample}
```

Return lista JSON de 5-10 temas principales:
["tema1", "tema2", "tema3"]

JSON:"""

        try:
            if not self.vertex_client.is_available():
                return ["tema desconocido"]

            themes = await self.vertex_client.generate_json(prompt, temperature=0.2)
            if isinstance(themes, list):
                return themes
            return []
        except Exception as e:
            logger.error(f"Error extracting themes: {e}")
            return []

    async def _extract_plot_structure(
        self, text: str, timeline: list[TimelineEvent]
    ) -> dict[str, Any]:
        """Extract plot structure (exposition, rising action, climax, etc.)."""

        # Divide timeline into plot phases
        if len(timeline) < 3:
            return {}

        exposition_events = timeline[:len(timeline)//5]
        climax_idx = len(timeline) * 3 // 4

        return {
            "exposition": f"Eventos iniciales: {len(exposition_events)} eventos",
            "rising_action": [e.title for e in timeline[len(timeline)//5:climax_idx]],
            "climax": timeline[climax_idx].title if climax_idx < len(timeline) else None,
            "falling_action": [e.title for e in timeline[climax_idx+1:]],
        }

    async def _extract_relationships(
        self, characters: list[Character], timeline: list[TimelineEvent]
    ) -> list[dict]:
        """Extract character relationships."""
        relationships = []

        # From timeline events
        for event in timeline:
            entities = event.entities_involved
            if len(entities) >= 2:
                for i, entity1 in enumerate(entities):
                    for entity2 in entities[i+1:]:
                        relationships.append({
                            "character1": entity1,
                            "relation": "interacts with",
                            "character2": entity2,
                            "context": event.title,
                        })

        return relationships

    def _get_representative_sample(self, sections: list[dict], max_words: int) -> str:
        """Get representative sample from different parts of text."""
        if not sections:
            return ""

        # Take from beginning, middle, and end
        samples = []

        if len(sections) > 0:
            samples.append(sections[0]['text'][:1000])
        if len(sections) > 2:
            samples.append(sections[len(sections)//2]['text'][:1000])
        if len(sections) > 1:
            samples.append(sections[-1]['text'][:1000])

        full_sample = '\n\n...\n\n'.join(samples)
        return ' '.join(full_sample.split()[:max_words])

    def _convert_to_entities(self, characters, locations, themes) -> list[dict]:
        """Convert to standard entity format."""
        entities = []

        for char in characters:
            entities.append({
                "name": char.name,
                "type": "character",
                "role": char.role,
                "description": char.description,
            })

        for loc in locations:
            entities.append({
                "name": loc,
                "type": "location",
            })

        for theme in themes:
            entities.append({
                "name": theme,
                "type": "theme",
            })

        return entities

    def _convert_to_relationships(self, characters, timeline, relationships) -> list[dict]:
        """Convert to standard relationship format."""
        rels = []

        # Character relationships
        for rel in relationships:
            rels.append({
                "subject": rel["character1"],
                "predicate": rel["relation"],
                "object": rel["character2"],
                "context": rel.get("context"),
            })

        # Timeline relationships
        for i, event in enumerate(timeline):
            if i > 0:
                rels.append({
                    "subject": timeline[i-1].title,
                    "predicate": "followed by",
                    "object": event.title,
                    "temporal": True,
                })

        return rels

    async def _save_to_neo4j(self, graph: NarrativeGraph, tenant_id: str):
        """Save narrative graph to Neo4j with special structure."""

        try:
            # Create narrative graph node
            query = """
            MERGE (t:Tenant {tenant_id: $tenant_id})
            CREATE (n:NarrativeGraph {
                graph_id: $graph_id,
                title: $title,
                document_type: $document_type,
                num_characters: $num_characters,
                num_events: $num_events,
                num_locations: $num_locations,
                created_at: datetime($created_at)
            })
            MERGE (t)-[:HAS_NARRATIVE_GRAPH]->(n)
            RETURN n
            """

            await self.db.execute_query(query, {
                "tenant_id": tenant_id,
                "graph_id": graph.graph_id,
                "title": graph.title,
                "document_type": graph.document_type.value,
                "num_characters": len(graph.characters),
                "num_events": len(graph.timeline),
                "num_locations": len(graph.locations),
                "created_at": datetime.utcnow().isoformat(),
            })

            # Create characters
            for character in graph.characters:
                char_query = """
                MATCH (n:NarrativeGraph {graph_id: $graph_id})
                CREATE (c:Character {
                    name: $name,
                    role: $role,
                    description: $description,
                    graph_id: $graph_id
                })
                SET c.traits = $traits,
                    c.aliases = $aliases
                MERGE (n)-[:HAS_CHARACTER]->(c)
                """

                await self.db.execute_query(char_query, {
                    "graph_id": graph.graph_id,
                    "name": character.name,
                    "role": character.role or "unknown",
                    "description": character.description or "",
                    "traits": character.traits,
                    "aliases": character.aliases,
                })

            # Create timeline events
            for event in graph.timeline:
                event_query = """
                MATCH (n:NarrativeGraph {graph_id: $graph_id})
                CREATE (e:TimelineEvent {
                    event_id: $event_id,
                    title: $title,
                    description: $description,
                    timestamp: $timestamp,
                    importance: $importance,
                    sequence_number: $sequence_number,
                    graph_id: $graph_id
                })
                SET e.entities_involved = $entities_involved,
                    e.location = $location
                MERGE (n)-[:HAS_EVENT]->(e)

                // Link to characters
                WITH e
                UNWIND $entities_involved as char_name
                MATCH (c:Character {name: char_name, graph_id: $graph_id})
                MERGE (c)-[:INVOLVED_IN]->(e)
                """

                await self.db.execute_query(event_query, {
                    "graph_id": graph.graph_id,
                    "event_id": event.event_id,
                    "title": event.title,
                    "description": event.description,
                    "timestamp": event.timestamp or "",
                    "importance": event.importance,
                    "sequence_number": event.sequence_number or 0,
                    "entities_involved": event.entities_involved,
                    "location": event.location or "",
                })

            # Create character relationships
            for char in graph.characters:
                for rel in char.relationships:
                    rel_query = """
                    MATCH (c1:Character {name: $char1, graph_id: $graph_id})
                    MATCH (c2:Character {name: $char2, graph_id: $graph_id})
                    MERGE (c1)-[r:RELATES_TO {
                        relation: $relation,
                        graph_id: $graph_id
                    }]->(c2)
                    """

                    await self.db.execute_query(rel_query, {
                        "graph_id": graph.graph_id,
                        "char1": char.name,
                        "char2": rel.get("target"),
                        "relation": rel.get("type", "knows"),
                    })

            logger.info(f"✅ Narrative graph saved to Neo4j")

        except Exception as e:
            logger.error(f"Error saving narrative graph: {e}")

