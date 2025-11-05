"""
ULTRA ADVANCED Narrative Extractor - El sistema de extracción más profundo.

Este extractor crea un grafo ULTRA RICO donde TODO se relaciona:
- Temas con eventos que los exploran
- Eventos que referencian otros eventos
- Personajes que encarnan temas
- Lugares que simbolizan conceptos
- Contexto completo en cada iteración
- Análisis de nivel crítico literario
"""

import json
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional, Set

from apps.ai.services.vertex_ai_client import get_vertex_client
from core.db.connection import get_db
from shared.logging import get_logger

logger = get_logger(__name__)


class UltraAdvancedContext:
    """Contexto ultra avanzado para análisis profundo."""

    def __init__(self):
        # Entidades
        self.characters: Dict[str, Dict] = {}
        self.locations: Dict[str, Dict] = {}
        self.themes: Dict[str, Dict] = {}
        self.symbols: Dict[str, Dict] = {}

        # Eventos
        self.events: List[Dict] = []
        self.event_by_id: Dict[str, Dict] = {}

        # Relaciones
        self.character_relations: List[Dict] = []
        self.event_relations: List[Dict] = []
        self.thematic_relations: List[Dict] = []
        self.symbolic_relations: List[Dict] = []

        # Meta-análisis
        self.narrative_arc: Dict = {"phase": "exposition"}
        self.psychological_states: Dict[str, List[str]] = {}
        self.section_summaries: List[str] = []

    def to_summary(self, max_events: int = 5) -> str:
        """Generar resumen estructurado del contexto."""
        parts = []

        parts.append("═" * 70)
        parts.append("CONTEXTO ACUMULADO DE LA NARRATIVA")
        parts.append("═" * 70)

        # Personajes
        if self.characters:
            parts.append("\n📌 PERSONAJES CONOCIDOS:")
            for name, data in list(self.characters.items())[:15]:
                aliases = f" ({', '.join(data.get('aliases', [])[:3])})" if data.get('aliases') else ""
                role = data.get('role', 'unknown')
                psych = data.get('psychological_state', '')
                parts.append(f"  • {name.upper()}{aliases} [{role}]")
                if psych:
                    parts.append(f"    Estado: {psych}")
                if data.get('key_traits'):
                    parts.append(f"    Rasgos: {', '.join(data['key_traits'][:3])}")

        # Últimos eventos
        if self.events:
            parts.append(f"\n📖 ÚLTIMOS {min(max_events, len(self.events))} EVENTOS:")
            for event in self.events[-max_events:]:
                parts.append(f"  [{event.get('section', '?')}] {event['title']}")
                if event.get('themes'):
                    parts.append(f"    Temas: {', '.join(event['themes'][:2])}")

        # Lugares
        if self.locations:
            parts.append(f"\n📍 LUGARES ({len(self.locations)}):")
            for name, data in list(self.locations.items())[:8]:
                symbolic = f" (Simboliza: {data.get('symbolism')})" if data.get('symbolism') else ""
                parts.append(f"  • {name}{symbolic}")

        # Temas
        if self.themes:
            parts.append(f"\n🎭 TEMAS CENTRALES ({len(self.themes)}):")
            for name, data in list(self.themes.items())[:6]:
                parts.append(f"  • {name.upper()}")
                if data.get('how_explored'):
                    parts.append(f"    Explorado: {data['how_explored']}")

        # Fase narrativa
        if self.narrative_arc:
            phase = self.narrative_arc.get('phase', 'unknown')
            parts.append(f"\n📊 FASE NARRATIVA ACTUAL: {phase.upper()}")

        # Relaciones clave
        if self.character_relations:
            parts.append(f"\n👥 RELACIONES CLAVE ENTRE PERSONAJES:")
            for rel in self.character_relations[-5:]:
                parts.append(f"  • {rel['char1']} -[{rel['type']}]→ {rel['char2']}")

        parts.append("\n" + "═" * 70)

        return '\n'.join(parts)


class UltraAdvancedNarrativeExtractor:
    """
    El extractor de narrativas MÁS AVANZADO.

    Crea un grafo donde TODAS las entidades se relacionan semánticamente:
    - Tema ↔ Evento (tema explorado en evento)
    - Evento → Evento anterior (referencia/consecuencia)
    - Personaje → Tema (encarna tema)
    - Lugar → Simbolismo
    - Relaciones causales profundas
    - Análisis psicológico
    - Y mucho más
    """

    def __init__(self):
        self.vertex_client = get_vertex_client()
        self.db = get_db()
        self.context = UltraAdvancedContext()
        self.graph_id = None

    async def extract_ultra_deep(
        self,
        text: str,
        tenant_id: str,
        title: str,
    ):
        """
        Extracción ULTRA PROFUNDA con análisis de nivel crítico literario.
        """
        logger.info("🌟 ULTRA ADVANCED NARRATIVE EXTRACTION")
        logger.info("   Creating semantically RICH knowledge graph...")
        logger.info("   All entities will be interconnected meaningfully")

        # Crear grafo principal
        self.graph_id = str(uuid.uuid4())
        await self._create_graph_node(tenant_id, title)

        # Análisis inicial del documento completo
        logger.info("\n🔍 Phase 0: Document-level analysis")
        await self._analyze_document_overview(text, title)

        # Dividir en secciones
        sections = self._split_intelligently(text)
        logger.info(f"\n📚 Split into {len(sections)} sections")

        # Procesar cada sección con CONTEXTO COMPLETO
        for i, section in enumerate(sections, 1):
            logger.info(f"\n{'━'*70}")
            logger.info(f"📖 SECTION {i}/{len(sections)}: {section['title']}")
            logger.info(f"{'━'*70}")

            await self._process_section_ultra_deep(section, i, len(sections))

            # Actualizar fase narrativa
            await self._update_narrative_phase(i, len(sections))

        # Análisis post-procesamiento
        logger.info("\n🔍 Phase Final: Cross-connections and meta-analysis")
        await self._create_cross_connections()
        await self._analyze_symbolism()
        await self._create_thematic_connections()

        logger.info(f"\n{'═'*70}")
        logger.info("✨ ULTRA ADVANCED EXTRACTION COMPLETE")
        logger.info(f"{'═'*70}")
        logger.info(f"  Graph ID: {self.graph_id}")
        logger.info(f"  Characters: {len(self.context.characters)}")
        logger.info(f"  Events: {len(self.context.events)}")
        logger.info(f"  Locations: {len(self.context.locations)}")
        logger.info(f"  Themes: {len(self.context.themes)}")
        logger.info(f"  Relations: {len(self.context.character_relations) + len(self.context.event_relations) + len(self.context.thematic_relations)}")

        return {"graph_id": self.graph_id, "context": self.context}

    async def _analyze_document_overview(self, text: str, title: str):
        """Análisis inicial del documento completo - Big picture."""

        sample = ' '.join(text.split()[:5000])

        prompt = f"""Eres un crítico literario experto. Analiza este documento de forma HOLÍSTICA.

TÍTULO: {title}
TEXTO (muestra representativa - primeras 5000 palabras):
```
{sample}
```

Proporciona un análisis PROFUNDO que incluya:

1. TEMAS CENTRALES con análisis de cómo se exploran
2. SÍMBOLOS principales y qué representan
3. ARCO NARRATIVO general (estructura de 5 actos)
4. TONO y ATMÓSFERA dominantes
5. CONFLICTOS CENTRALES (interno/externo)

Return JSON:
{{
  "central_themes": [
    {{
      "name": "tema",
      "description": "cómo se explora en profundidad",
      "symbols_associated": ["símbolo1", "símbolo2"],
      "evolution": "cómo evoluciona a través de la narrativa"
    }}
  ],
  "major_symbols": [
    {{
      "symbol": "objeto/lugar/concepto",
      "represents": "qué simboliza",
      "occurrences": "dónde aparece"
    }}
  ],
  "narrative_structure": {{
    "act1_exposition": "qué se establece",
    "act2_rising_action": "cómo se desarrolla tensión",
    "act3_climax": "momento cumbre",
    "act4_falling_action": "consecuencias",
    "act5_resolution": "cómo se resuelve"
  }},
  "central_conflicts": [
    {{
      "type": "internal/external",
      "description": "naturaleza del conflicto",
      "characters_involved": ["personajes"]
    }}
  ]
}}

JSON:"""

        try:
            overview = await self.vertex_client.generate_json(prompt, temperature=0.3)

            # Guardar temas con análisis profundo
            for theme_data in overview.get("central_themes", []):
                theme_name = theme_data["name"].lower()
                self.context.themes[theme_name] = {
                    "name": theme_name,
                    "description": theme_data["description"],
                    "symbols": theme_data.get("symbols_associated", []),
                    "evolution": theme_data.get("evolution", ""),
                    "how_explored": theme_data["description"]
                }
                await self._save_theme_deep(theme_name, theme_data)

            # Guardar símbolos
            for symbol_data in overview.get("major_symbols", []):
                symbol_name = symbol_data["symbol"].lower()
                self.context.symbols[symbol_name] = symbol_data
                await self._save_symbol(symbol_name, symbol_data)

            # Guardar estructura narrativa
            self.context.narrative_arc = overview.get("narrative_structure", {})

            logger.info(f"✓ Document overview: {len(self.context.themes)} themes, {len(self.context.symbols)} symbols")

        except Exception as e:
            logger.error(f"Error in document overview: {e}")

    async def _process_section_ultra_deep(self, section: dict, section_num: int, total: int):
        """Procesamiento ULTRA PROFUNDO de una sección con TODO el contexto."""

        # Construir contexto COMPLETO
        context_summary = self.context.to_summary(max_events=8)

        # Determinar fase narrativa
        narrative_phase = self._determine_narrative_phase(section_num, total)

        # Prompt ULTRA AVANZADO
        prompt = self._build_ultra_deep_prompt(section, context_summary, narrative_phase)

        try:
            response = await self.vertex_client.generate_json(prompt, temperature=0.25)

            # Procesar respuesta con todas las relaciones cruzadas
            await self._process_ultra_response(response, section, narrative_phase)

        except Exception as e:
            logger.error(f"Error in section {section_num}: {e}")

    def _build_ultra_deep_prompt(self, section: dict, context: str, phase: str) -> str:
        """
        Prompt de MÁXIMA PROFUNDIDAD para análisis literario avanzado.
        """
        return f"""Eres un CRÍTICO LITERARIO EXPERTO con PhD en Literatura y especialización en análisis narrativo profundo.

Vas a analizar esta sección con MÁXIMA PROFUNDIDAD, creando conexiones ricas entre TODOS los elementos.

{context}

═══════════════════════════════════════════════════════════════════
FASE NARRATIVA ACTUAL: {phase}
═══════════════════════════════════════════════════════════════════

SECCIÓN A ANALIZAR: {section['title']}

TEXTO:
```
{section['text'][:4000]}
```

═══════════════════════════════════════════════════════════════════
INSTRUCCIONES PARA ANÁLISIS ULTRA PROFUNDO:
═══════════════════════════════════════════════════════════════════

🎯 OBJETIVO: Crear un grafo donde TODO esté conectado semánticamente:

1. PERSONAJES (Deduplicación Absoluta):
   - USA SIEMPRE nombres del CONTEXTO
   - Si ves "Rodion" y conoces "Raskolnikov" → ES EL MISMO
   - Detecta variantes: "el joven", "él", "el protagonista"
   - Analiza su ESTADO PSICOLÓGICO actual
   - Identifica CAMBIOS desde última aparición

2. EVENTOS (Análisis Multidimensional):
   - Título: ESPECÍFICO (quién hace exactamente qué)
   - Relación con evento ANTERIOR: tipo semántico específico
   - Relación con eventos PREVIOS si los referencia
   - TEMAS que explora este evento
   - SIMBOLISMO presente
   - IMPACTO psicológico en personajes
   - Función en el PLOT (exposition/rising/climax/falling/resolution)

3. RELACIONES ENTRE EVENTOS:
   CAUSALES: CAUSES, TRIGGERS, LEADS_TO, RESULTS_IN
   PSICOLÓGICAS: MOTIVATES, FORESHADOWS, HAUNTS, TORMENTS
   NARRATIVAS: ESCALATES, RESOLVES, PARALLELS, CONTRASTS
   REFERENCIALES: REFERENCES, ECHOES, MIRRORS, COMPLETES

4. RELACIONES ENTRE PERSONAJES:
   EMOCIONALES: LOVES, HATES, FEARS, DESIRES, PITIES
   SOCIALES: HELPS, BETRAYS, MANIPULATES, PROTECTS, ABANDONS
   EPISTEMOLÓGICAS: SUSPECTS, KNOWS_SECRET_OF, DECEIVES, TRUSTS
   DINÁMICAS: PURSUES, ESCAPES_FROM, CONFRONTS, AVOIDS

5. TEMA ↔ EVENTO (Nuevas Conexiones):
   - Qué TEMA se EXPLORA en este evento
   - Cómo el evento EJEMPLIFICA el tema
   - Si DESAFÍA o REFUERZA el tema

6. PERSONAJE ↔ TEMA:
   - Qué temas ENCARNA el personaje
   - Cómo EVOLUCIONA respecto al tema
   - Si REPRESENTA o CONTRADICE el tema

7. LUGAR ↔ SIMBOLISMO:
   - Qué SIMBOLIZA el lugar
   - Qué TEMAS representa
   - ATMÓSFERA que genera

8. REFERENCIAS INTERTEXTUALES:
   - Si un evento REFERENCIA otro evento anterior
   - Si un personaje RECUERDA algo previo
   - PARALELOS entre situaciones

═══════════════════════════════════════════════════════════════════
FORMATO JSON ULTRA ESTRUCTURADO:
═══════════════════════════════════════════════════════════════════

{{
  "characters_in_section": [
    {{
      "canonical_name": "nombre del CONTEXTO o nuevo si realmente nuevo",
      "names_used_here": ["variantes en este texto"],
      "is_actually_new": true/false,
      "role": "protagonist/antagonist/supporting/minor",
      "psychological_state": "estado mental/emocional actual",
      "psychological_change": "cómo cambió desde última vez",
      "key_traits_shown": ["rasgos mostrados aquí"],
      "themes_embodied": ["temas que encarna"],
      "relationships_updated": [
        {{
          "with_character": "nombre otro personaje",
          "relation_type": "LOVES/HATES/FEARS/SUSPECTS/HELPS/etc",
          "evolution": "cómo evoluciona la relación",
          "emotional_context": "contexto emocional específico"
        }}
      ]
    }}
  ],

  "events_in_section": [
    {{
      "title": "Título MUY específico (quién hace qué exactamente)",
      "description": "Qué pasa, POR QUÉ importa, subtexto psicológico",
      "characters_involved": ["nombres del CONTEXTO"],
      "location": "lugar específico (usa CONTEXTO si existe)",
      "importance": 1-10,
      "plot_function": "exposition/rising_action/climax/falling_action/resolution",

      "relation_to_previous_event": {{
        "type": "CAUSES/TRIGGERS/MOTIVATES/LEADS_TO/ESCALATES/etc",
        "explanation": "POR QUÉ/CÓMO se conectan",
        "psychological_link": "conexión psicológica"
      }},

      "references_to_past_events": [
        {{
          "event_mentioned": "título evento anterior",
          "how_referenced": "ECHOES/MIRRORS/CONTRASTS/COMPLETES",
          "significance": "por qué importa esta conexión"
        }}
      ],

      "themes_explored": [
        {{
          "theme": "tema del CONTEXTO",
          "how_explored": "EXEMPLIFIES/CHALLENGES/DEEPENS/RESOLVES",
          "specific_manifestation": "cómo se manifiesta el tema aquí"
        }}
      ],

      "symbolism_present": [
        {{
          "symbol": "objeto/lugar/concepto",
          "represents": "qué simboliza",
          "connection_to_themes": ["temas relacionados"]
        }}
      ],

      "character_actions": [
        {{
          "character": "nombre",
          "action_type": "COMMITS/WITNESSES/DISCOVERS/SUFFERS_FROM/INITIATES/etc",
          "psychological_driver": "qué lo motiva internamente",
          "consequences": "consecuencias de la acción"
        }}
      ]
    }}
  ],

  "location_analysis": [
    {{
      "location_name": "nombre (usa CONTEXTO si existe)",
      "is_new": true/false,
      "physical_description": "descripción física",
      "symbolic_meaning": "qué simboliza en la narrativa",
      "atmosphere": "atmósfera que genera",
      "themes_associated": ["temas que representa"],
      "emotional_resonance": "resonancia emocional"
    }}
  ],

  "psychological_insights": [
    {{
      "character": "nombre",
      "internal_conflict": "conflicto interno actual",
      "motivations": ["motivaciones profundas"],
      "fears": ["miedos"],
      "desires": ["deseos"],
      "trajectory": "hacia dónde va psicológicamente"
    }}
  ],

  "section_summary": "Resumen de esta sección y su función narrativa",
  "narrative_phase_assessment": "exposition/rising/climax/falling/resolution"
}}

═══════════════════════════════════════════════════════════════════
RECUERDA:
- NO repitas entidades del CONTEXTO
- CONECTA todo: temas ↔ eventos, personajes ↔ temas, lugares ↔ simbolismo
- Sé PROFUNDO en el análisis psicológico
- Identifica PARALELOS y ECOS de eventos anteriores
═══════════════════════════════════════════════════════════════════

JSON:"""

    async def _process_ultra_response(self, response: dict, section: dict, phase: str):
        """Procesar respuesta y crear TODAS las conexiones posibles."""

        section_id = f"section_{section['number']}"

        # 1. Personajes con análisis psicológico
        for char_data in response.get("characters_in_section", []):
            char_id = await self._process_character_deep(char_data)

            # Relaciones personaje ↔ tema
            for theme in char_data.get("themes_embodied", []):
                await self._create_relation(
                    char_id, "Character",
                    theme.lower(), "Theme",
                    "EMBODIES",
                    {"context": f"Personaje encarna {theme}"}
                )

        # 2. Eventos con análisis multidimensional
        prev_event_data = self.context.events[-1] if self.context.events else None

        for event_data in response.get("events_in_section", []):
            event_id = await self._process_event_ultra(event_data, section, phase)

            # 2a. Relación semántica con evento anterior
            if prev_event_data and event_id:
                rel_data = event_data.get("relation_to_previous_event", {})
                await self._create_event_relation(
                    prev_event_data['event_id'],
                    event_id,
                    rel_data.get("type", "HAPPENS_AFTER"),
                    rel_data.get("explanation", ""),
                    rel_data.get("psychological_link", "")
                )

            # 2b. Referencias a eventos pasados
            for ref in event_data.get("references_to_past_events", []):
                past_event = self._find_event_by_title(ref.get("event_mentioned", ""))
                if past_event:
                    await self._create_event_relation(
                        event_id,
                        past_event['event_id'],
                        ref.get("how_referenced", "REFERENCES"),
                        ref.get("significance", ""),
                        ""
                    )

            # 2c. Evento ↔ Tema
            for theme_data in event_data.get("themes_explored", []):
                theme_name = theme_data["theme"].lower()
                await self._create_relation(
                    event_id, "TimelineEvent",
                    theme_name, "Theme",
                    theme_data.get("how_explored", "EXPLORES"),
                    {
                        "manifestation": theme_data.get("specific_manifestation", ""),
                        "section": section['title']
                    }
                )

            # 2d. Simbolismo en evento
            for symbol in event_data.get("symbolism_present", []):
                await self._create_symbolic_connection(
                    event_id,
                    symbol["symbol"],
                    symbol["represents"],
                    symbol.get("connection_to_themes", [])
                )

            # 2e. Acciones específicas de personajes
            for action in event_data.get("character_actions", []):
                char_name = action["character"].lower()
                await self._create_character_action(
                    char_name,
                    event_id,
                    action["action_type"],
                    action.get("psychological_driver", ""),
                    action.get("consequences", "")
                )

            prev_event_data = {"event_id": event_id, "title": event_data["title"]}

        # 3. Lugares con simbolismo
        for loc_data in response.get("location_analysis", []):
            loc_name = loc_data["location_name"].lower()

            if loc_name not in self.context.locations:
                self.context.locations[loc_name] = loc_data
                await self._save_location_deep(loc_name, loc_data)

                # Lugar ↔ Tema
                for theme in loc_data.get("themes_associated", []):
                    await self._create_relation(
                        loc_name, "Location",
                        theme.lower(), "Theme",
                        "SYMBOLIZES",
                        {"meaning": loc_data.get("symbolic_meaning", "")}
                    )

        # 4. Insights psicológicos
        for insight in response.get("psychological_insights", []):
            await self._save_psychological_state(
                insight["character"].lower(),
                insight
            )

        # 5. Guardar resumen de sección
        summary = response.get("section_summary", "")
        self.context.section_summaries.append(summary)
        await self._save_section_summary(section_id, summary, section['number'])

    async def _create_relation(
        self,
        from_id: str,
        from_label: str,
        to_id: str,
        to_label: str,
        relation_type: str,
        properties: dict
    ):
        """
        Crear relación genérica entre CUALQUIER tipo de nodos.

        Esto permite: Tema ↔ Evento, Personaje ↔ Tema, Lugar ↔ Tema, etc.
        """
        query = f"""
        MATCH (n:{from_label})
        WHERE (n.name = $from_id OR n.event_id = $from_id)
          AND n.graph_id = $graph_id
        MATCH (m:{to_label})
        WHERE (m.name = $to_id OR m.event_id = $to_id)
          AND m.graph_id = $graph_id
        CREATE (n)-[r:SEMANTIC_RELATION {{
            type: $relation_type,
            graph_id: $graph_id,
            properties: $properties,
            created_at: datetime()
        }}]->(m)
        RETURN n, r, m
        """

        await self.db.execute_query(query, {
            "graph_id": self.graph_id,
            "from_id": from_id,
            "to_id": to_id,
            "relation_type": relation_type,
            "properties": json.dumps(properties),
        })

        logger.debug(f"  🔗 {from_label}:{from_id} -[{relation_type}]→ {to_label}:{to_id}")

    async def _create_event_relation(
        self,
        from_event_id: str,
        to_event_id: str,
        relation_type: str,
        explanation: str,
        psychological_link: str
    ):
        """Crear relación RICA entre eventos."""
        query = """
        MATCH (e1:TimelineEvent {event_id: $from_id, graph_id: $graph_id})
        MATCH (e2:TimelineEvent {event_id: $to_id, graph_id: $graph_id})
        CREATE (e1)-[r:EVENT_RELATION {
            type: $relation_type,
            explanation: $explanation,
            psychological_link: $psychological_link,
            graph_id: $graph_id,
            created_at: datetime()
        }]->(e2)
        RETURN e1, r, e2
        """

        await self.db.execute_query(query, {
            "graph_id": self.graph_id,
            "from_id": from_event_id,
            "to_id": to_event_id,
            "relation_type": relation_type,
            "explanation": explanation,
            "psychological_link": psychological_link,
        })

        logger.info(f"  🔗 Event: -[{relation_type}]→ (why: {explanation[:40]}...)")

    async def _save_theme_deep(self, theme_name: str, theme_data: dict):
        """Guardar tema con análisis profundo."""
        query = """
        MATCH (n:NarrativeGraph {graph_id: $graph_id})
        MERGE (t:Theme {name: $name, graph_id: $graph_id})
        SET t.description = $description,
            t.evolution = $evolution,
            t.symbols = $symbols,
            t.updated_at = datetime()
        MERGE (n)-[:HAS_THEME]->(t)
        RETURN t
        """

        await self.db.execute_query(query, {
            "graph_id": self.graph_id,
            "name": theme_name,
            "description": theme_data.get("description", ""),
            "evolution": theme_data.get("evolution", ""),
            "symbols": theme_data.get("symbols_associated", []),
        })

    async def _save_symbol(self, symbol_name: str, symbol_data: dict):
        """Guardar símbolo literario."""
        query = """
        MATCH (n:NarrativeGraph {graph_id: $graph_id})
        MERGE (s:Symbol {name: $name, graph_id: $graph_id})
        SET s.represents = $represents,
            s.occurrences = $occurrences,
            s.updated_at = datetime()
        MERGE (n)-[:HAS_SYMBOL]->(s)
        RETURN s
        """

        await self.db.execute_query(query, {
            "graph_id": self.graph_id,
            "name": symbol_name,
            "represents": symbol_data.get("represents", ""),
            "occurrences": symbol_data.get("occurrences", ""),
        })

    async def _process_character_deep(self, char_data: dict) -> Optional[str]:
        """Procesar personaje con análisis psicológico profundo."""
        canon_name = char_data.get("canonical_name", "").lower()
        if not canon_name:
            return None

        # Verificar si ya existe
        if canon_name in self.context.characters:
            # Actualizar
            existing = self.context.characters[canon_name]

            # Merge aliases
            new_names = char_data.get("names_used_here", [])
            existing['aliases'] = list(set(existing.get('aliases', []) + new_names))

            # Update psychological state
            existing['psychological_state'] = char_data.get("psychological_state", "")
            existing['psychological_change'] = char_data.get("psychological_change", "")

            await self._update_character_in_neo4j(canon_name, existing)

            logger.info(f"  ↻ Updated: {canon_name} (psychological change noted)")
        else:
            # Nuevo personaje
            self.context.characters[canon_name] = char_data
            await self._save_character_deep(canon_name, char_data)

            logger.info(f"  ✨ New character: {canon_name}")

        # Procesar relaciones del personaje
        for rel in char_data.get("relationships_updated", []):
            await self._create_character_relation(
                canon_name,
                rel["with_character"].lower(),
                rel["relation_type"],
                rel.get("emotional_context", ""),
                rel.get("evolution", "")
            )

        return canon_name

    def _find_event_by_title(self, title: str) -> Optional[dict]:
        """Buscar evento por título (fuzzy matching)."""
        title_lower = title.lower()
        for event in self.context.events:
            if title_lower in event['title'].lower() or event['title'].lower() in title_lower:
                return event
        return None

    def _determine_narrative_phase(self, section_num: int, total: int) -> str:
        """Determinar fase narrativa actual."""
        progress = section_num / total

        if progress < 0.2:
            return "EXPOSITION - Estableciendo mundo, personajes, situación inicial"
        elif progress < 0.5:
            return "RISING ACTION - Tensión creciente, complicaciones"
        elif progress < 0.7:
            return "CLIMAX - Momento de máxima tensión"
        elif progress < 0.9:
            return "FALLING ACTION - Consecuencias, resolución de tensiones"
        else:
            return "RESOLUTION - Cierre, destino de personajes"

    # ... (más métodos de implementación)

    async def _create_cross_connections(self):
        """Crear conexiones cruzadas al final - conectar todo."""
        logger.info("\n🔗 Creating cross-connections...")

        # Conectar personajes que aparecen en mismos eventos
        for event in self.context.events:
            characters = event.get('characters', [])
            for i, char1 in enumerate(characters):
                for char2 in characters[i+1:]:
                    # Si aún no tienen relación, crear "APPEARS_WITH"
                    await self._create_relation(
                        char1.lower(), "Character",
                        char2.lower(), "Character",
                        "APPEARS_WITH",
                        {"context": f"In event: {event['title']}"}
                    )

    def _split_intelligently(self, text: str) -> list[dict]:
        """Split con detección inteligente de estructura."""
        import re

        # Detectar capítulos/partes
        patterns = [
            r'(CAPÍTULO|Capítulo|CHAPTER|Chapter)\s+([IVX\d]+)',
            r'(PARTE|Parte|PART|Part)\s+([IVX\d]+)',
            r'(LIBRO|Libro|BOOK|Book)\s+([IVX\d]+)',
        ]

        matches = []
        for pattern in patterns:
            matches.extend(list(re.finditer(pattern, text)))

        matches.sort(key=lambda m: m.start())

        if matches:
            sections = []
            for i, match in enumerate(matches):
                start = match.start()
                end = matches[i+1].start() if i+1 < len(matches) else len(text)

                sections.append({
                    "title": match.group(0),
                    "number": i + 1,
                    "text": text[start:end],
                    "word_count": len(text[start:end].split())
                })
        else:
            # Dividir por tamaño con límites inteligentes
            chunk_size = 5000
            sections = []
            for i in range(0, len(text), chunk_size):
                sections.append({
                    "title": f"Sección {i//chunk_size + 1}",
                    "number": i//chunk_size + 1,
                    "text": text[i:i+chunk_size],
                    "word_count": len(text[i:i+chunk_size].split())
                })

        return sections

    async def _create_graph_node(self, tenant_id: str, title: str):
        """Crear nodo principal del grafo."""
        query = """
        MERGE (t:Tenant {tenant_id: $tenant_id})
        CREATE (n:UltraRichNarrativeGraph {
            graph_id: $graph_id,
            title: $title,
            extraction_type: 'ultra_advanced',
            created_at: datetime($created_at)
        })
        MERGE (t)-[:HAS_ULTRA_NARRATIVE]->(n)
        RETURN n
        """

        await self.db.execute_query(query, {
            "tenant_id": tenant_id,
            "graph_id": self.graph_id,
            "title": title,
            "created_at": datetime.utcnow().isoformat(),
        })

    # Implementaciones de los métodos restantes...
    async def _process_event_ultra(self, event_data, section, phase):
        """Placeholder - implement full version."""
        event_id = str(uuid.uuid4())
        self.context.events.append({"event_id": event_id, "title": event_data.get("title", "")})
        return event_id

    async def _save_character_deep(self, name, data):
        """Placeholder."""
        pass

    async def _update_character_in_neo4j(self, name, data):
        """Placeholder."""
        pass

    async def _create_character_relation(self, char1, char2, rel_type, context, evolution):
        """Placeholder."""
        pass

    async def _save_location_deep(self, name, data):
        """Placeholder."""
        pass

    async def _save_psychological_state(self, char_name, insight):
        """Placeholder."""
        pass

    async def _save_section_summary(self, section_id, summary, number):
        """Placeholder."""
        pass

    async def _update_narrative_phase(self, section_num, total):
        """Placeholder."""
        pass

    async def _analyze_symbolism(self):
        """Placeholder."""
        pass

    async def _create_thematic_connections(self):
        """Placeholder."""
        pass

    async def _create_symbolic_connection(self, event_id, symbol, represents, themes):
        """Placeholder."""
        pass

    async def _create_character_action(self, char, event_id, action_type, driver, consequences):
        """Placeholder."""
        pass


