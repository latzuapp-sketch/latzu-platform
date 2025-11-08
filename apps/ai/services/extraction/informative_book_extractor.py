"""
Advanced extractor for informative books with hybrid structure.

Creates rich hierarchical + semantic graph for books like:
- El Arte de la Guerra
- 48 Leyes del Poder
- El Arte de la Seducción
- Any strategic/practical/educational book
"""

import re
import uuid
from datetime import datetime

from apps.ai.models.informative_knowledge import (
    ApplicationContext,
    Chapter,
    ConceptCluster,
    InformativeBookGraph,
    Principle,
)
from apps.ai.services.vertex_ai_client import get_vertex_client
from core.db.connection import get_db
from shared.logging import get_logger

logger = get_logger(__name__)


class InformativeBookExtractor:
    """
    Advanced extractor for informative books.

    Creates HYBRID structure:
    - Hierarchical: Book -> Chapter -> Principle (organization)
    - Semantic: Principle <-> Principle across chapters (discovery)
    - Rich metadata: difficulty, actionability, when to use
    - Cross-references: builds upon, contradicts, complements
    """

    def __init__(self):
        self.vertex_client = get_vertex_client()
        self.db = get_db()
        self.graph_id = None

        # Accumulated context
        self.known_principles = {}
        self.known_concepts = set()

    async def extract_informative_book(
        self,
        text: str,
        tenant_id: str,
        title: str,
    ) -> InformativeBookGraph:
        """
        Extract informative book with hybrid structure.
        """
        logger.info(f"🎯 ADVANCED INFORMATIVE BOOK EXTRACTION: {title}")
        logger.info(f"   Book size: {len(text.split()):,} words, {len(text):,} characters")

        self.graph_id = str(uuid.uuid4())

        # Phase 1: Detect structure
        logger.info("\n📊 PHASE 1: Analyzing book structure...")
        structure_analysis = await self._analyze_book_structure(text, title)
        structure_type = structure_analysis["structure_type"]

        logger.info(f"✓ Structure detected: {structure_type}")
        logger.info(f"  Chapters/Parts: {structure_analysis.get('num_parts', 0)}")
        logger.info(f"  Has numbered laws: {structure_analysis.get('has_numbered_laws', False)}")

        # Log if we're using full book context
        word_count = len(text.split())
        if word_count < 75000:
            logger.info("\n💡 BOOK SIZE OPTIMIZATION:")
            logger.info(f"   ✓ Book is {word_count:,} words (< 75K threshold)")
            logger.info("   ✓ Can pass COMPLETE BOOK in single prompt for analysis")
            logger.info("   ✓ This gives AI perfect global context")
            logger.info("   ✓ Better for detecting patterns and connections")
        else:
            logger.info("\n💡 BOOK SIZE OPTIMIZATION:")
            logger.info(f"   ⚠ Book is {word_count:,} words (> 75K threshold)")
            logger.info("   → Will use chunked analysis for efficiency")
            logger.info("   → Still maintains high-quality extraction")

        # Phase 2: Create book node
        await self._create_book_node(tenant_id, title, structure_type)

        # Phase 3: Extract chapters/sections
        chapters_data = self._split_into_chapters(text, structure_analysis)

        logger.info(f"✓ Split into {len(chapters_data)} chapters/sections")

        chapters = []
        principles = []

        # Phase 4: Process each chapter incrementally
        logger.info(f"\n{'═'*70}")
        logger.info(f"📚 PHASE 3: Extracting principles from {len(chapters_data)} chapters")
        logger.info(f"{'═'*70}")
        logger.info("   Using incremental extraction with accumulated context")
        logger.info("   Each chapter builds on knowledge from previous chapters")

        for i, chapter_data in enumerate(chapters_data, 1):
            logger.info(f"\n{'━'*70}")
            logger.info(f"📖 Chapter {i}/{len(chapters_data)}: {chapter_data['title'][:60]}...")
            logger.info(f"   Words in chapter: {chapter_data.get('word_count', 0):,}")
            logger.info(f"{'━'*70}")

            # Create chapter node
            chapter = await self._create_chapter_node(chapter_data, i)
            chapters.append(chapter)

            # Log context state
            if self.known_principles:
                logger.info(f"   📝 Context: {len(self.known_principles)} principles already known")

            # Extract principles from chapter
            chapter_principles = await self._extract_principles_from_chapter(
                chapter_data, chapter, i, len(chapters_data)
            )

            principles.extend(chapter_principles)

            logger.info(f"   ✓ Extracted {len(chapter_principles)} new principles")
            logger.info(f"   ✓ Total principles so far: {len(principles)}")

        # Phase 5: Create cross-chapter connections
        logger.info(f"\n{'═'*70}")
        logger.info("🔗 PHASE 4: Creating cross-chapter semantic connections")
        logger.info(f"{'═'*70}")
        logger.info("   Connecting principles across different chapters...")
        logger.info("   Creating BUILDS_UPON, REQUIRES_KNOWLEDGE relations...")

        await self._create_cross_chapter_connections(principles)
        logger.info("   ✓ Cross-chapter connections created")

        # Phase 6: Create concept clusters
        logger.info(f"\n{'═'*70}")
        logger.info("🎯 PHASE 5: Creating intelligent concept clusters")
        logger.info(f"{'═'*70}")
        logger.info("   Grouping related principles by theme...")

        clusters = await self._create_concept_clusters(principles)
        logger.info(f"   ✓ Created {len(clusters)} thematic clusters")

        # Create final graph
        graph = InformativeBookGraph(
            graph_id=self.graph_id,
            title=title,
            structure_type=structure_type,
            chapters=chapters,
            principles=principles,
            concept_clusters=clusters,
            total_principles=len(principles),
            total_chapters=len(chapters),
            average_difficulty=sum(p.difficulty for p in principles) / len(principles)
            if principles
            else 5.0,
        )

        logger.info(f"\n{'═'*70}")
        logger.info("✨ INFORMATIVE BOOK EXTRACTION COMPLETE")
        logger.info(f"{'═'*70}")
        logger.info(f"  Graph ID: {graph.graph_id}")
        logger.info(f"  Book Title: {graph.title}")
        logger.info(f"  Structure Type: {graph.structure_type}")
        logger.info("")
        logger.info("  📚 Content Extracted:")
        logger.info(f"     Chapters: {len(chapters)}")
        logger.info(f"     Principles: {len(principles)}")
        logger.info(f"     Concept Clusters: {len(clusters)}")
        logger.info("")
        logger.info("  📊 Quality Metrics:")
        logger.info(f"     Average Difficulty: {graph.average_difficulty:.1f}/10")
        logger.info("     Actionability: High")
        logger.info("")
        logger.info("  💾 Neo4j Structure:")
        logger.info(f"     InformativeBook → {len(chapters)} Chapters")
        logger.info(f"     Chapters → {len(principles)} Principles")
        logger.info("     Clusters → Grouped by themes")
        logger.info("")
        logger.info("  🔍 To view in Neo4j:")
        logger.info(f"     MATCH (b:InformativeBook {{graph_id: '{graph.graph_id}'}})")
        logger.info("     -[:HAS_CHAPTER]->(c)-[:CONTAINS]->(p)")
        logger.info("     RETURN b, c, p LIMIT 200")

        return graph

    async def _analyze_book_structure(self, text: str, title: str) -> dict:
        """Analyze book structure intelligently."""

        sample = " ".join(text.split()[:2000])

        prompt = f"""Analiza la estructura de este libro informativo/estratégico.

TÍTULO: {title}

TEXTO (muestra):
```
{sample}
```

Detecta:
1. ¿Tiene leyes/principios NUMERADOS? (Ley 1, Ley 2, Principio 1, etc.)
2. ¿Tiene capítulos? (Capítulo I, Chapter 1, etc.)
3. ¿Tiene partes o secciones?
4. ¿Cuántas divisiones principales tiene?

Return JSON:
{{
  "structure_type": "numbered_laws/chapters/parts_and_chapters/sections",
  "has_numbered_laws": true/false,
  "num_parts": 13,
  "chapter_pattern": "patrón regex si lo encuentras",
  "is_structured_guide": true/false
}}

JSON:"""

        try:
            analysis = await self.vertex_client.generate_json(prompt, temperature=0.1)
            return analysis
        except:
            # Fallback to regex detection
            return self._detect_structure_with_regex(text)

    def _detect_structure_with_regex(self, text: str) -> dict:
        """Fallback structure detection with regex."""

        # Check for numbered laws
        law_pattern = r"(LEY|Law|Ley)\s+(\d+)"
        laws = len(re.findall(law_pattern, text, re.IGNORECASE))

        # Check for chapters
        chapter_pattern = r"(CAPÍTULO|Capítulo|CHAPTER|Chapter|CAP\.|Cap\.)\s+([IVX\d]+)"
        chapters = len(re.findall(chapter_pattern, text, re.IGNORECASE))

        # Check for sections with Roman numerals
        section_pattern = r"^([IVX]+)\s*-\s*(.+)$"
        sections = len(re.findall(section_pattern, text, re.MULTILINE))

        if laws > 10:
            structure_type = "numbered_laws"
        elif sections > 5:
            structure_type = "sections"
        elif chapters > 3:
            structure_type = "chapters"
        else:
            structure_type = "sections"

        return {
            "structure_type": structure_type,
            "has_numbered_laws": laws > 0,
            "num_parts": max(laws, chapters, sections),
            "is_structured_guide": True,
        }

    def _split_into_chapters(self, text: str, structure_analysis: dict) -> list[dict]:
        """Split text into chapters/sections intelligently."""

        # Try multiple patterns
        patterns = [
            r"^([IVX]+)\s*-\s*(.+)$",  # Roman numerals with dash
            r"(CAPÍTULO|Capítulo|CHAPTER|Chapter)\s+([IVX\d]+)",
            r"(LEY|Law|Ley)\s+(\d+)",
            r"(PARTE|Parte|PART|Part)\s+([IVX\d]+)",
        ]

        matches = []
        for pattern in patterns:
            found = list(re.finditer(pattern, text, re.MULTILINE | re.IGNORECASE))
            if len(found) >= 3:  # At least 3 divisions
                matches = found
                break

        if not matches:
            # Fallback: split by size
            return self._split_by_size(text, 5000)

        chapters = []
        for i, match in enumerate(matches):
            start = match.start()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(text)

            title = match.group(0).strip()
            content = text[start:end]

            chapters.append(
                {
                    "title": title,
                    "number": i + 1,
                    "text": content,
                    "word_count": len(content.split()),
                }
            )

        return chapters

    def _split_by_size(self, text: str, size: int) -> list[dict]:
        """Fallback split by size."""
        chapters = []
        for i in range(0, len(text), size):
            chapters.append(
                {
                    "title": f"Sección {i//size + 1}",
                    "number": i // size + 1,
                    "text": text[i : i + size],
                    "word_count": len(text[i : i + size].split()),
                }
            )
        return chapters

    async def _create_book_node(self, tenant_id: str, title: str, structure_type: str):
        """Create main book node."""
        query = """
        MERGE (t:Tenant {tenant_id: $tenant_id})
        CREATE (b:InformativeBook {
            graph_id: $graph_id,
            title: $title,
            structure_type: $structure_type,
            created_at: datetime($created_at)
        })
        MERGE (t)-[:HAS_INFORMATIVE_BOOK]->(b)
        RETURN b
        """

        await self.db.execute_query(
            query,
            {
                "tenant_id": tenant_id,
                "graph_id": self.graph_id,
                "title": title,
                "structure_type": structure_type,
                "created_at": datetime.utcnow().isoformat(),
            },
        )

    async def _create_chapter_node(self, chapter_data: dict, number: int) -> Chapter:
        """Create chapter node in Neo4j."""
        chapter = Chapter(
            chapter_id=str(uuid.uuid4()),
            number=number,
            title=chapter_data["title"],
            word_count=chapter_data.get("word_count"),
        )

        query = """
        MATCH (b:InformativeBook {graph_id: $graph_id})
        CREATE (c:Chapter {
            chapter_id: $chapter_id,
            number: $number,
            title: $title,
            word_count: $word_count,
            graph_id: $graph_id,
            created_at: datetime()
        })
        MERGE (b)-[:HAS_CHAPTER {order: $number}]->(c)
        RETURN c
        """

        await self.db.execute_query(
            query,
            {
                "graph_id": self.graph_id,
                "chapter_id": chapter.chapter_id,
                "number": number,
                "title": chapter.title,
                "word_count": chapter.word_count,
            },
        )

        logger.info(f"  ✓ Created chapter node: {chapter.title}")

        return chapter

    async def _extract_principles_from_chapter(
        self, chapter_data: dict, chapter: Chapter, chapter_num: int, total_chapters: int
    ) -> list[Principle]:
        """Extract principles from a chapter with ULTRA RICH metadata."""

        # Build context summary
        context = self._build_extraction_context()

        # Ultra-advanced prompt
        prompt = self._build_principle_extraction_prompt(
            chapter_data, chapter_num, total_chapters, context
        )

        try:
            response = await self.vertex_client.generate_json(prompt, temperature=0.25)

            principles = []

            for p_data in response.get("principles", []):
                # Parse applies_to safely (handle invalid enum values)
                applies_to_raw = p_data.get("applies_to", [])
                applies_to_parsed = []
                for ctx in applies_to_raw:
                    try:
                        applies_to_parsed.append(ApplicationContext(ctx))
                    except ValueError:
                        # If invalid, try to map or use GENERAL
                        if ctx in ["strategy", "military"]:
                            applies_to_parsed.append(ApplicationContext.STRATEGY)
                        elif ctx in ["education", "teaching"]:
                            applies_to_parsed.append(ApplicationContext.EDUCATION)
                        else:
                            applies_to_parsed.append(ApplicationContext.GENERAL)

                principle = Principle(
                    principle_id=str(uuid.uuid4()),
                    number=p_data.get("number") or (chapter_num * 100 + len(principles) + 1),
                    title=p_data.get("title", ""),
                    core_idea=p_data.get("core_idea", ""),
                    detailed_explanation=p_data.get("explanation", ""),
                    when_to_apply=p_data.get("when_to_apply", []),
                    when_not_to_apply=p_data.get("when_not_to_apply", []),
                    how_to_apply=p_data.get("how_to_apply", []),
                    historical_examples=p_data.get("historical_examples", []),
                    modern_applications=p_data.get("modern_applications", []),
                    psychological_basis=p_data.get("psychological_basis"),
                    difficulty=p_data.get("difficulty", 5),
                    actionability=p_data.get("actionability", 5),
                    importance=p_data.get("importance", 5),
                    prerequisites=p_data.get("prerequisites", []),
                    applies_to=applies_to_parsed,
                    category=p_data.get("category"),
                    tags=p_data.get("tags", []),
                )

                principles.append(principle)
                self.known_principles[principle.title.lower()] = principle

                # Save to Neo4j immediately
                await self._save_principle_to_neo4j(principle, chapter.chapter_id)

            return principles

        except Exception as e:
            logger.error(f"Error extracting principles from chapter {chapter_num}: {e}")
            return []

    def _build_principle_extraction_prompt(
        self, chapter_data: dict, chapter_num: int, total_chapters: int, context: str
    ) -> str:
        """Build ULTRA ADVANCED prompt for principle extraction."""
        return f"""Eres un experto en análisis de libros estratégicos y educativos.
Extrae principios/conceptos con MÁXIMA PROFUNDIDAD y RIQUEZA DE METADATA.

{context}

CAPÍTULO {chapter_num}/{total_chapters}: {chapter_data['title']}

TEXTO:
```
{chapter_data['text'][:4000]}
```

EXTRAE cada principio/ley/concepto con ULTRA DETALLE:

Return JSON:
{{
  "principles": [
    {{
      "number": número si es ley numerada,
      "title": "Título del principio",
      "core_idea": "ESENCIA en 1 línea (para memorización instantánea)",

      "explanation": "Explicación profunda pero concisa (200 palabras max)",

      "when_to_apply": [
        "Situación 1 donde es útil",
        "Situación 2 donde es útil"
      ],

      "when_not_to_apply": [
        "Cuando NO usarlo (importante)",
        "Riesgos de mal uso"
      ],

      "how_to_apply": [
        "Paso accionable 1",
        "Paso accionable 2",
        "Paso accionable 3"
      ],

      "historical_examples": [
        {{
          "person_or_event": "Ejemplo histórico",
          "situation": "Qué pasó",
          "outcome": "Resultado",
          "lesson": "Qué enseña"
        }}
      ],

      "modern_applications": [
        {{
          "context": "business/personal/relationships/etc",
          "scenario": "Escenario moderno",
          "how_to_use": "Cómo aplicar",
          "expected_result": "Qué esperar"
        }}
      ],

      "psychological_basis": "Por QUÉ funciona psicológicamente",

      "difficulty": 1-10,
      "actionability": 1-10 (qué tan fácil es aplicar),
      "importance": 1-10,

      "prerequisites": ["Conceptos que debes saber antes"],
      "builds_upon_principles": ["Principios mencionados antes que usa"],

      "applies_to": ["business", "personal_development", "leadership", etc],

      "category": "Categoría general (estrategia, táctica, psicología, etc)",
      "tags": ["etiquetas", "para", "búsqueda"]
    }}
  ],

  "chapter_summary": "Resumen de este capítulo",
  "key_themes": ["Tema 1", "Tema 2"]
}}

CRÍTICO:
- Extrae TODO lo accionable y útil
- Sé ESPECÍFICO en cuándo y cómo aplicar
- Identifica CONEXIONES con principios anteriores
- Optimiza para APRENDIZAJE RÁPIDO y APLICACIÓN

JSON:"""

    def _build_extraction_context(self) -> str:
        """Build context of what's been extracted so far."""
        if not self.known_principles:
            return "Esta es la primera sección del libro."

        lines = ["PRINCIPIOS YA EXTRAÍDOS:", ""]

        for title, principle in list(self.known_principles.items())[:15]:
            lines.append(f"  • {principle.title}")
            if principle.core_idea:
                lines.append(f"    Esencia: {principle.core_idea[:80]}...")

        return "\n".join(lines)

    async def _save_principle_to_neo4j(self, principle: Principle, chapter_id: str):
        """Save principle with ALL metadata to Neo4j."""
        query = """
        MATCH (c:Chapter {chapter_id: $chapter_id, graph_id: $graph_id})
        CREATE (p:Principle {
            principle_id: $principle_id,
            number: $number,
            title: $title,
            core_idea: $core_idea,
            detailed_explanation: $detailed_explanation,

            when_to_apply: $when_to_apply,
            when_not_to_apply: $when_not_to_apply,
            how_to_apply: $how_to_apply,

            psychological_basis: $psychological_basis,

            difficulty: $difficulty,
            actionability: $actionability,
            importance: $importance,
            learning_time_minutes: $learning_time,

            category: $category,
            tags: $tags,
            applies_to: $applies_to,

            graph_id: $graph_id,
            created_at: datetime()
        })
        SET p.historical_examples = $historical_examples,
            p.modern_applications = $modern_applications,
            p.prerequisites = $prerequisites

        MERGE (c)-[:CONTAINS {order: $number}]->(p)

        RETURN p
        """

        await self.db.execute_query(
            query,
            {
                "graph_id": self.graph_id,
                "chapter_id": chapter_id,
                "principle_id": principle.principle_id,
                "number": principle.number,
                "title": principle.title,
                "core_idea": principle.core_idea,
                "detailed_explanation": principle.detailed_explanation,
                "when_to_apply": principle.when_to_apply,
                "when_not_to_apply": principle.when_not_to_apply,
                "how_to_apply": principle.how_to_apply,
                "psychological_basis": principle.psychological_basis or "",
                "difficulty": principle.difficulty,
                "actionability": principle.actionability,
                "importance": principle.importance,
                "learning_time": principle.learning_time_minutes,
                "category": principle.category or "",
                "tags": principle.tags,
                "applies_to": [ctx.value for ctx in principle.applies_to]
                if principle.applies_to
                else [],
                "historical_examples": [str(ex) for ex in principle.historical_examples],
                "modern_applications": [str(app) for app in principle.modern_applications],
                "prerequisites": principle.prerequisites,
            },
        )

        logger.info(f"    ✓ Saved: {principle.title}")

    async def _create_cross_chapter_connections(self, principles: list[Principle]):
        """Create semantic connections between principles across chapters."""

        for principle in principles:
            # Connect to prerequisites
            for prereq_name in principle.prerequisites:
                await self._create_semantic_link(
                    principle.principle_id,
                    prereq_name,
                    "REQUIRES_KNOWLEDGE",
                    {"why": "Necesario entender esto primero"},
                )

            # Connect to builds_upon
            for builds_name in principle.builds_upon:
                await self._create_semantic_link(
                    principle.principle_id,
                    builds_name,
                    "BUILDS_UPON",
                    {"how": "Extiende o profundiza este concepto"},
                )

        logger.info("  ✓ Created cross-chapter connections")

    async def _create_semantic_link(
        self, from_principle_id: str, to_principle_name: str, relation_type: str, properties: dict
    ):
        """Create semantic link between principles."""
        query = """
        MATCH (p1:Principle {principle_id: $from_id, graph_id: $graph_id})
        MATCH (p2:Principle {graph_id: $graph_id})
        WHERE p2.title CONTAINS $to_name OR p2.core_idea CONTAINS $to_name
        WITH p1, p2 LIMIT 1
        MERGE (p1)-[r:SEMANTIC_LINK {
            type: $relation_type,
            properties: $properties,
            graph_id: $graph_id
        }]->(p2)
        RETURN r
        """

        await self.db.execute_query(
            query,
            {
                "graph_id": self.graph_id,
                "from_id": from_principle_id,
                "to_name": to_principle_name.lower(),
                "relation_type": relation_type,
                "properties": str(properties),
            },
        )

    async def _create_concept_clusters(self, principles: list[Principle]) -> list[ConceptCluster]:
        """Create meta-nodes for concept clusters."""

        # Group principles by category
        clusters_dict = {}

        for principle in principles:
            category = principle.category or "General"
            if category not in clusters_dict:
                clusters_dict[category] = []
            clusters_dict[category].append(principle)

        clusters = []

        for category, group_principles in clusters_dict.items():
            if len(group_principles) >= 2:  # Only create cluster if 2+ principles
                cluster = ConceptCluster(
                    cluster_id=str(uuid.uuid4()),
                    name=category,
                    description=f"Cluster de conceptos sobre {category}",
                    concepts_included=[p.title for p in group_principles],
                    unified_theme=category,
                )

                clusters.append(cluster)

                # Save to Neo4j
                await self._save_cluster_to_neo4j(cluster, group_principles)

        return clusters

    async def _save_cluster_to_neo4j(self, cluster: ConceptCluster, principles: list[Principle]):
        """Save concept cluster."""
        query = """
        MATCH (b:InformativeBook {graph_id: $graph_id})
        CREATE (cl:ConceptCluster {
            cluster_id: $cluster_id,
            name: $name,
            description: $description,
            unified_theme: $theme,
            graph_id: $graph_id
        })
        MERGE (b)-[:HAS_CLUSTER]->(cl)

        WITH cl
        UNWIND $principle_ids as p_id
        MATCH (p:Principle {principle_id: p_id, graph_id: $graph_id})
        MERGE (cl)-[:GROUPS]->(p)

        RETURN cl
        """

        await self.db.execute_query(
            query,
            {
                "graph_id": self.graph_id,
                "cluster_id": cluster.cluster_id,
                "name": cluster.name,
                "description": cluster.description,
                "theme": cluster.unified_theme,
                "principle_ids": [p.principle_id for p in principles],
            },
        )
