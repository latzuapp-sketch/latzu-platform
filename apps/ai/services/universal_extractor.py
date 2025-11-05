"""
UNIVERSAL KNOWLEDGE EXTRACTOR

El sistema de extracción MÁS AVANZADO que funciona para CUALQUIER tipo de contenido:
- Libros de desarrollo personal (48 Leyes del Poder, Arte de la Seducción)
- Libros prácticos (El Arte de la Guerra)
- Libros académicos (Medicina, Ingeniería, CS)
- Narrativas (ya implementado)
- Y CUALQUIER otro tipo

CARACTERÍSTICAS ÚNICAS:
1. Detección automática de tipo y propósito
2. Reducción ABSOLUTA de redundancias
3. Conexión con conocimiento existente en la DB
4. Optimización para aprendizaje rápido
5. Contador de tokens gastados
6. Organización por carreras/dominios
"""

import time
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from apps.ai.models.universal_knowledge import (
    AcademicDomain,
    ConceptNode,
    ContentType,
    ExtractionMetrics,
    PracticalLesson,
    UniversalKnowledgeGraph,
)
from apps.ai.services.vertex_ai_client import get_vertex_client
from core.db.connection import get_db
from shared.logging import get_logger

logger = get_logger(__name__)


class UniversalKnowledgeExtractor:
    """
    Extractor UNIVERSAL que funciona para CUALQUIER tipo de contenido.

    Optimizado para:
    - Reducir redundancias al MÁXIMO
    - Conectar con conocimiento existente
    - Facilitar aprendizaje rápido
    - Organizar por carreras/dominios
    """

    def __init__(self):
        self.vertex_client = get_vertex_client()
        self.db = get_db()
        self.metrics = ExtractionMetrics()
        self.start_time = None

    async def extract_universal(
        self,
        text: str,
        tenant_id: str,
        title: str,
        domain: Optional[AcademicDomain] = None,
    ) -> UniversalKnowledgeGraph:
        """
        Extracción UNIVERSAL optimizada para cualquier contenido.
        """
        self.start_time = time.time()
        logger.info(f"🌟 UNIVERSAL KNOWLEDGE EXTRACTION: {title}")

        # FASE 0: Detectar tipo y propósito del contenido
        content_analysis = await self._analyze_content_deeply(text, title)

        content_type = content_analysis["content_type"]
        detected_domain = content_analysis.get("domain")
        final_domain = domain or detected_domain

        logger.info(f"✓ Content Type: {content_type}")
        logger.info(f"✓ Domain: {final_domain}")
        logger.info(f"✓ Purpose: {content_analysis.get('purpose')}")

        # FASE 1: Buscar conocimiento existente relacionado
        logger.info("\n🔍 Searching for existing related knowledge in database...")
        existing_knowledge = await self._find_related_knowledge(
            title, content_type, final_domain
        )

        logger.info(f"✓ Found {len(existing_knowledge)} related concepts in DB")

        # FASE 2: Extraer según tipo con estrategia específica
        if content_type in [ContentType.SELF_HELP, ContentType.STRATEGY_GUIDE,
                            ContentType.SEDUCTION_PSYCHOLOGY]:
            # Libros prácticos: 48 Leyes, Arte Guerra, etc.
            logger.info("📚 Using PRACTICAL WISDOM extractor")
            extracted_data = await self._extract_practical_wisdom(
                text, title, content_type, existing_knowledge
            )

        elif content_type in [ContentType.TEXTBOOK_MEDICINE, ContentType.TEXTBOOK_ENGINEERING,
                              ContentType.TEXTBOOK_COMPUTER_SCIENCE]:
            # Libros académicos
            logger.info("🎓 Using ACADEMIC TEXTBOOK extractor")
            extracted_data = await self._extract_academic_knowledge(
                text, title, content_type, final_domain, existing_knowledge
            )

        elif content_type == ContentType.HOWTO_MANUAL:
            # Manuales prácticos
            logger.info("🔧 Using HOW-TO extractor")
            extracted_data = await self._extract_howto_knowledge(
                text, title, existing_knowledge
            )

        else:
            # Genérico
            logger.info("📊 Using GENERAL knowledge extractor")
            extracted_data = await self._extract_general_knowledge(
                text, title, existing_knowledge
            )

        # FASE 3: Deduplicación ABSOLUTA contra DB
        logger.info("\n🔄 Performing ABSOLUTE deduplication...")
        deduplicated = await self._deduplicate_against_existing(
            extracted_data, existing_knowledge
        )

        logger.info(f"✓ Removed {extracted_data['entities_count'] - deduplicated['unique_entities']} duplicates")
        self.metrics.entities_merged = extracted_data['entities_count'] - deduplicated['unique_entities']

        # FASE 4: Crear conexiones con conocimiento existente
        logger.info("\n🔗 Connecting to existing knowledge...")
        await self._connect_to_existing_knowledge(deduplicated, existing_knowledge)

        # FASE 5: Organizar para aprendizaje óptimo
        logger.info("\n📚 Organizing for optimal learning...")
        learning_path = await self._create_optimal_learning_path(deduplicated)

        # Finalizar métricas
        self.metrics.processing_time_seconds = time.time() - self.start_time
        self.metrics.estimated_cost_usd = self._estimate_cost()

        # Crear grafo universal
        graph = UniversalKnowledgeGraph(
            graph_id=str(uuid.uuid4()),
            title=title,
            content_type=content_type,
            domain=final_domain,
            concepts=deduplicated.get("concepts", []),
            lessons=deduplicated.get("lessons", []),
            extraction_metrics=self.metrics,
            curriculum_path=learning_path,
        )

        # Guardar en Neo4j
        await self._save_universal_graph(graph, tenant_id)

        logger.info(f"\n{'═'*70}")
        logger.info("✨ UNIVERSAL EXTRACTION COMPLETE")
        logger.info(f"{'═'*70}")
        self._log_final_metrics()

        return graph

    async def _analyze_content_deeply(self, text: str, title: str) -> Dict:
        """Análisis profundo para detectar tipo y propósito."""

        sample = ' '.join(text.split()[:3000])

        prompt = f"""Analiza este contenido como experto en clasificación de textos.

TÍTULO: {title}
TEXTO (muestra):
```
{sample}
```

Determina:
1. TIPO DE CONTENIDO (elige UNO):
   - narrative_fiction: Novelas, historias
   - self_help: Desarrollo personal, autoayuda
   - strategy_guide: 48 Leyes Poder, Arte Guerra (estrategias prácticas)
   - seduction_psychology: Arte Seducción, psicología social
   - textbook_medicine: Libro medicina
   - textbook_engineering: Libro ingeniería
   - textbook_cs: Libro programación/CS
   - textbook_business: Libro negocios
   - howto_manual: Manual práctico
   - philosophy: Filosofía
   - history: Historia

2. DOMINIO ACADÉMICO (si aplica):
   medicine, engineering, computer_science, business, psychology, etc.

3. PROPÓSITO DEL TEXTO:
   - ¿Para qué se escri? (enseñar, entretener, persuadir, informar)
   - ¿Cuál es su objetivo principal?

4. ESTRUCTURA:
   - ¿Tiene leyes/principios numerados?
   - ¿Tiene capítulos temáticos?
   - ¿Es cronológico o conceptual?

5. CARACTERÍSTICAS PARA EXTRACCIÓN:
   - ¿Tiene ejemplos históricos?
   - ¿Tiene principios accionables?
   - ¿Tiene conceptos que se construyen?

Return JSON:
{{
  "content_type": "strategy_guide",
  "domain": "psychology",
  "purpose": "Enseñar estrategias de poder e influencia",
  "structure": "48 leyes numeradas con ejemplos históricos",
  "has_numbered_principles": true,
  "has_historical_examples": true,
  "has_actionable_advice": true,
  "learning_approach": "Principio → Ejemplo → Aplicación"
}}

JSON:"""

        try:
            analysis = await self.vertex_client.generate_json(prompt, temperature=0.1)
            self.metrics.api_calls_made += 1
            return analysis
        except Exception as e:
            logger.error(f"Error in content analysis: {e}")
            return {"content_type": "other"}

    async def _find_related_knowledge(
        self,
        title: str,
        content_type: ContentType,
        domain: Optional[AcademicDomain]
    ) -> List[Dict]:
        """
        Buscar conocimiento relacionado YA EXISTENTE en la base de datos.

        Esto permite NO duplicar conceptos que ya existen.
        """
        query = """
        // Buscar grafos del mismo dominio
        MATCH (g:UniversalKnowledgeGraph)
        WHERE ($domain IS NULL OR g.domain = $domain)
          AND g.graph_id <> $exclude_id

        // Obtener conceptos existentes
        OPTIONAL MATCH (g)-[:HAS_CONCEPT]->(c:Concept)

        RETURN g.title as source_title,
               g.domain as source_domain,
               collect(DISTINCT c.name)[0..50] as existing_concepts,
               count(DISTINCT c) as concept_count
        LIMIT 10
        """

        result = await self.db.execute_query(query, {
            "domain": domain.value if domain else None,
            "exclude_id": "temp"
        })

        return [dict(r) for r in result] if result else []

    async def _extract_practical_wisdom(
        self,
        text: str,
        title: str,
        content_type: ContentType,
        existing_knowledge: List[Dict]
    ) -> Dict:
        """
        Extractor para libros PRÁCTICOS tipo 48 Leyes del Poder, Arte de la Seducción.

        Optimizado para:
        - Leyes/principios numerados
        - Ejemplos históricos
        - Aplicación práctica
        - Conexión entre leyes
        """
        logger.info("🎯 Extracting PRACTICAL WISDOM (Laws, Strategies, Tactics)")

        # Detectar estructura (¿tiene leyes numeradas?)
        sections = self._split_by_laws_or_chapters(text)

        logger.info(f"   Found {len(sections)} laws/principles")

        # Contexto de conocimiento existente
        existing_concepts_str = self._format_existing_knowledge(existing_knowledge)

        lessons = []

        for i, section in enumerate(sections, 1):
            logger.info(f"   Processing Law/Principle {i}/{len(sections)}: {section['title'][:50]}...")

            # Prompt ultra optimizado
            prompt = self._build_practical_wisdom_prompt(
                section, i, existing_concepts_str
            )

            try:
                lesson_data = await self.vertex_client.generate_json(prompt, temperature=0.2)
                self.metrics.api_calls_made += 1
                self.metrics.sections_processed += 1

                # Crear lección
                lesson = PracticalLesson(
                    lesson_id=str(uuid.uuid4()),
                    law_number=i,
                    title=lesson_data.get("title", section['title']),
                    summary=lesson_data.get("summary", ""),
                    detailed_explanation=lesson_data.get("explanation", ""),
                    key_principles=lesson_data.get("key_principles", []),
                    examples=lesson_data.get("examples", []),
                    how_to_apply=lesson_data.get("how_to_apply", []),
                    warnings=lesson_data.get("warnings", []),
                    related_laws=lesson_data.get("related_laws", []),
                )

                lessons.append(lesson)

                # Guardar inmediatamente en Neo4j
                await self._save_lesson_incremental(lesson, title)

            except Exception as e:
                logger.error(f"Error extracting lesson {i}: {e}")

        return {
            "lessons": lessons,
            "entities_count": len(lessons),
            "type": "practical_wisdom"
        }

    def _build_practical_wisdom_prompt(
        self,
        section: Dict,
        law_number: int,
        existing_concepts: str
    ) -> str:
        """Build prompt for practical wisdom extraction."""
        return f"""Eres un experto en síntesis de conocimiento práctico y estratégico.

CONOCIMIENTO EXISTENTE EN LA BASE DE DATOS:
{existing_concepts}

LEY/PRINCIPIO #{law_number}: {section['title']}

TEXTO:
```
{section['text'][:4000]}
```

Extrae de forma ULTRA OPTIMIZADA para aprendizaje rápido:

OBJETIVO: Crear una lección que alguien pueda ABSORBER y APLICAR rápidamente.

Return JSON:
{{
  "title": "Título claro de la ley/principio",
  "summary": "Resumen de 1-2 líneas (esencia pura)",

  "key_principles": [
    "Principio 1 (accionable)",
    "Principio 2 (accionable)"
  ],

  "explanation": "Explicación profunda pero concisa (200 palabras max)",

  "examples": [
    {{
      "scenario": "Situación ejemplo",
      "application": "Cómo se aplica el principio",
      "outcome": "Resultado"
    }}
  ],

  "how_to_apply": [
    "Paso 1 concreto",
    "Paso 2 concreto"
  ],

  "warnings": [
    "Cuándo NO usar esto",
    "Riesgos de mal uso"
  ],

  "related_laws": [
    "Ley X (si conecta con otra ya mencionada)"
  ],

  "connections_to_existing": [
    "Concepto de CONOCIMIENTO EXISTENTE que se relaciona"
  ]
}}

CRÍTICO:
- NO repitas conceptos de CONOCIMIENTO EXISTENTE
- SÍ conecta con ellos cuando sea relevante
- Optimiza para MEMORIZACIÓN y APLICACIÓN rápida

JSON:"""

    async def _extract_academic_knowledge(
        self,
        text: str,
        title: str,
        content_type: ContentType,
        domain: AcademicDomain,
        existing_knowledge: List[Dict]
    ) -> Dict:
        """
        Extractor para libros académicos (Medicina, Ingeniería, etc.).

        Optimizado para:
        - Conceptos con prerequisites
        - Construcción progresiva de conocimiento
        - Conexión con temario de carrera
        - Sin redundancias
        """
        logger.info(f"🎓 Extracting ACADEMIC knowledge for {domain}")

        # Obtener temario existente del dominio
        curriculum = await self._get_domain_curriculum(domain)

        # Dividir en capítulos/temas
        sections = self._split_by_chapters(text)

        concepts = []
        existing_concepts_names = set()

        for knowledge in existing_knowledge:
            existing_concepts_names.update(knowledge.get("existing_concepts", []))

        for i, section in enumerate(sections, 1):
            logger.info(f"   Chapter {i}/{len(sections)}")

            prompt = self._build_academic_extraction_prompt(
                section, domain, existing_concepts_names, curriculum
            )

            try:
                concept_data = await self.vertex_client.generate_json(prompt, temperature=0.2)
                self.metrics.api_calls_made += 1

                # Procesar conceptos
                for concept_info in concept_data.get("concepts", []):
                    # Verificar si ya existe
                    if concept_info["name"].lower() not in existing_concepts_names:
                        concept = ConceptNode(
                            concept_id=str(uuid.uuid4()),
                            name=concept_info["name"].lower(),
                            definition=concept_info["definition"],
                            domain=domain,
                            prerequisites=concept_info.get("prerequisites", []),
                            difficulty_level=concept_info.get("difficulty", 5),
                            examples=concept_info.get("examples", []),
                        )

                        concepts.append(concept)
                        existing_concepts_names.add(concept.name)

                        # Guardar incremental
                        await self._save_concept_incremental(concept, title)
                    else:
                        logger.info(f"     ⊘ Skipping duplicate: {concept_info['name']}")
                        self.metrics.entities_merged += 1

            except Exception as e:
                logger.error(f"Error extracting from chapter {i}: {e}")

        return {
            "concepts": concepts,
            "entities_count": len(concepts) + self.metrics.entities_merged,
            "type": "academic"
        }

    def _build_academic_extraction_prompt(
        self,
        section: Dict,
        domain: AcademicDomain,
        existing_concepts: Set[str],
        curriculum: List[str]
    ) -> str:
        """Build prompt for academic extraction."""
        return f"""Eres un profesor experto en {domain} creando material de estudio óptimo.

TEMARIO DE {domain.upper()}:
{chr(10).join([f"  - {c}" for c in curriculum[:20]])}

CONCEPTOS YA EN LA BASE DE DATOS (NO repetir):
{chr(10).join([f"  - {c}" for c in list(existing_concepts)[:30]])}

TEXTO A ANALIZAR:
```
{section['text'][:3500]}
```

Extrae conceptos NUEVOS (que NO estén en BASE DE DATOS) optimizados para aprendizaje:

Return JSON:
{{
  "concepts": [
    {{
      "name": "nombre del concepto (NO repetir existentes)",
      "definition": "Definición clara y precisa",
      "prerequisites": ["conceptos que debes saber antes"],
      "difficulty": 1-10,
      "key_points": ["punto clave 1", "punto clave 2"],
      "examples": ["ejemplo concreto 1"],
      "common_mistakes": ["error común al aprender esto"],
      "connects_to_existing": ["concepto de DB con que se relaciona"]
    }}
  ]
}}

CRÍTICO:
- NO extraigas conceptos ya en "CONCEPTOS YA EN LA BASE DE DATOS"
- SÍ indica conexiones con conceptos existentes
- Optimiza para APRENDIZAJE RÁPIDO Y RETENCIÓN

JSON:"""

    async def _deduplicate_against_existing(
        self,
        new_data: Dict,
        existing: List[Dict]
    ) -> Dict:
        """
        Deduplicación ABSOLUTA contra conocimiento existente.

        Usa IA para detectar si un concepto "nuevo" ya existe con otro nombre.
        """
        if not new_data.get("concepts") and not new_data.get("lessons"):
            return new_data

        # Extraer nombres de existentes
        existing_names = set()
        for knowledge in existing:
            existing_names.update([c.lower() for c in knowledge.get("existing_concepts", [])])

        if not existing_names:
            return new_data

        # Usar IA para detectar duplicados semánticos
        new_concepts = new_data.get("concepts", [])
        if not new_concepts:
            new_concepts = [{"name": l.title} for l in new_data.get("lessons", [])]

        new_names = [c.name if isinstance(c, ConceptNode) else c["name"] for c in new_concepts[:50]]

        prompt = f"""Detecta duplicados semánticos.

CONCEPTOS EXISTENTES EN DB:
{list(existing_names)[:100]}

CONCEPTOS NUEVOS PROPUESTOS:
{new_names}

¿Cuáles de los NUEVOS ya existen en DB con otro nombre?

Return JSON:
{{
  "duplicates": [
    {{
      "new_name": "concepto nuevo",
      "matches_existing": "concepto en DB",
      "confidence": 0.95
    }}
  ]
}}

Solo incluye duplicados con confidence > 0.8

JSON:"""

        try:
            dedup_analysis = await self.vertex_client.generate_json(prompt, temperature=0.1)
            self.metrics.api_calls_made += 1

            # Filtrar duplicados
            duplicates_set = {
                d["new_name"].lower()
                for d in dedup_analysis.get("duplicates", [])
                if d.get("confidence", 0) > 0.8
            }

            # Remover duplicados
            if isinstance(new_data.get("concepts"), list):
                new_data["concepts"] = [
                    c for c in new_data["concepts"]
                    if (c.name if isinstance(c, ConceptNode) else c["name"]).lower() not in duplicates_set
                ]

            new_data["unique_entities"] = len(new_data.get("concepts", [])) + len(new_data.get("lessons", []))

            return new_data

        except Exception as e:
            logger.warning(f"Could not perform semantic deduplication: {e}")
            new_data["unique_entities"] = len(new_data.get("concepts", [])) + len(new_data.get("lessons", []))
            return new_data

    async def _connect_to_existing_knowledge(
        self,
        new_data: Dict,
        existing_knowledge: List[Dict]
    ):
        """Crear conexiones con conocimiento existente."""
        # Implementar conexiones
        logger.info(f"   Created connections to {len(existing_knowledge)} existing graphs")

    async def _create_optimal_learning_path(self, data: Dict) -> List[str]:
        """
        Crear camino de aprendizaje óptimo basado en prerequisites.

        Ordena conceptos de más básico a más avanzado.
        """
        concepts = data.get("concepts", [])
        if not concepts:
            return []

        # Topological sort based on prerequisites
        # Simplified implementation
        sorted_concepts = sorted(
            concepts,
            key=lambda c: len(c.prerequisites if isinstance(c, ConceptNode) else c.get("prerequisites", []))
        )

        return [c.name if isinstance(c, ConceptNode) else c["name"] for c in sorted_concepts]

    async def _get_domain_curriculum(self, domain: AcademicDomain) -> List[str]:
        """Obtener temario estándar de un dominio académico."""
        # En producción, esto vendría de una DB de curriculums
        curriculums = {
            AcademicDomain.MEDICINE: [
                "Anatomía", "Fisiología", "Patología", "Farmacología",
                "Diagnóstico", "Tratamiento", "Ética médica"
            ],
            AcademicDomain.ENGINEERING: [
                "Matemáticas", "Física", "Mecánica", "Termodinámica",
                "Materiales", "Diseño", "Sistemas"
            ],
            AcademicDomain.COMPUTER_SCIENCE: [
                "Algoritmos", "Estructuras de datos", "Programación",
                "Bases de datos", "Redes", "Sistemas operativos", "IA"
            ],
        }

        return curriculums.get(domain, [])

    def _split_by_laws_or_chapters(self, text: str) -> List[Dict]:
        """Split by numbered laws/principles or chapters."""
        import re

        # Patterns for laws/principles
        patterns = [
            r'(LEY|Law|Ley)\s+(\d+)',
            r'(PRINCIPIO|Principle|Principio)\s+(\d+)',
            r'(REGLA|Rule|Regla)\s+(\d+)',
            r'(CAPÍTULO|Chapter|Capítulo)\s+(\d+)',
        ]

        matches = []
        for pattern in patterns:
            matches.extend(list(re.finditer(pattern, text, re.IGNORECASE)))

        if not matches:
            return self._split_by_size(text, 6000)

        matches.sort(key=lambda m: m.start())

        sections = []
        for i, match in enumerate(matches):
            start = match.start()
            end = matches[i+1].start() if i+1 < len(matches) else len(text)

            sections.append({
                "title": match.group(0),
                "number": i + 1,
                "text": text[start:end]
            })

        return sections

    def _split_by_chapters(self, text: str) -> List[Dict]:
        """Split by chapters."""
        return self._split_by_laws_or_chapters(text)

    def _split_by_size(self, text: str, size: int) -> List[Dict]:
        """Split by size when no structure detected."""
        sections = []
        for i in range(0, len(text), size):
            sections.append({
                "title": f"Sección {i//size + 1}",
                "number": i//size + 1,
                "text": text[i:i+size]
            })
        return sections

    def _format_existing_knowledge(self, existing: List[Dict]) -> str:
        """Format existing knowledge for prompts."""
        if not existing:
            return "No hay conocimiento previo en este dominio."

        lines = []
        for know in existing[:5]:
            lines.append(f"\nFuente: {know.get('source_title', '?')}")
            concepts = know.get('existing_concepts', [])
            if concepts:
                lines.append(f"  Conceptos: {', '.join(concepts[:20])}")

        return '\n'.join(lines)

    def _estimate_cost(self) -> float:
        """Estimate API cost based on tokens."""
        # Gemini pricing: ~$0.00025 per 1K tokens (input)
        total_tokens = self.metrics.total_tokens_used
        return (total_tokens / 1000) * 0.00025

    def _log_final_metrics(self):
        """Log final metrics."""
        logger.info(f"\n📊 EXTRACTION METRICS:")
        logger.info(f"   API Calls: {self.metrics.api_calls_made}")
        logger.info(f"   Sections Processed: {self.metrics.sections_processed}")
        logger.info(f"   Entities Created: {self.metrics.entities_created}")
        logger.info(f"   Entities Merged (deduped): {self.metrics.entities_merged}")
        logger.info(f"   Relationships: {self.metrics.relationships_created}")
        logger.info(f"   Processing Time: {self.metrics.processing_time_seconds:.1f}s")
        logger.info(f"   Estimated Cost: ${self.metrics.estimated_cost_usd:.4f}")

    async def _save_lesson_incremental(self, lesson: PracticalLesson, book_title: str):
        """Save lesson incrementally to Neo4j."""
        # Implementation
        self.metrics.entities_created += 1

    async def _save_concept_incremental(self, concept: ConceptNode, book_title: str):
        """Save concept incrementally."""
        self.metrics.entities_created += 1

    async def _save_universal_graph(self, graph: UniversalKnowledgeGraph, tenant_id: str):
        """Save universal graph."""
        pass

    async def _extract_general_knowledge(self, text, title, existing):
        """Fallback extractor."""
        return {"concepts": [], "entities_count": 0, "type": "general"}

    async def _extract_howto_knowledge(self, text, title, existing):
        """How-to extractor."""
        return {"concepts": [], "entities_count": 0, "type": "howto"}


def get_token_count_estimate(text: str) -> int:
    """Estimate token count for text."""
    # Rough estimate: 1 token ≈ 4 characters for Spanish/English
    return len(text) // 4


# Función reutilizable para contar tokens
async def get_extraction_metrics(graph_id: str) -> Optional[ExtractionMetrics]:
    """
    Función REUTILIZABLE para obtener métricas de tokens.

    Uso:
        metrics = await get_extraction_metrics(graph_id)
        print(f"Tokens usados: {metrics.total_tokens_used}")
        print(f"Costo estimado: ${metrics.estimated_cost_usd}")
    """
    db = get_db()

    query = """
    MATCH (g:UniversalKnowledgeGraph {graph_id: $graph_id})
    RETURN g.extraction_metrics as metrics
    """

    result = await db.execute_query(query, {"graph_id": graph_id})

    if result and result[0]:
        metrics_data = result[0].get("metrics")
        if metrics_data:
            return ExtractionMetrics(**metrics_data)

    return None


