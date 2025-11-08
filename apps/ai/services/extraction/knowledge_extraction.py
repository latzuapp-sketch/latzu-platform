"""Knowledge extraction service using LLMs - UPDATED with intelligent type detection."""

import json
import re
import uuid
from typing import Any

from apps.ai.models.document_types import DocumentType
from apps.ai.models.knowledge_graph import (
    Entity,
    ExtractionConfig,
    KnowledgeGraph,
    Triple,
    TripleSource,
)
from apps.ai.services.ai_provider import get_ai_provider
from apps.ai.services.document_classifier import DocumentClassifierService
from apps.ai.services.incremental_narrative_extractor import IncrementalNarrativeExtractor
from apps.ai.services.informative_book_extractor import InformativeBookExtractor
from core.db.connection import get_db
from shared.logging import get_logger

logger = get_logger(__name__)


class KnowledgeExtractionService:
    """Service for extracting knowledge graphs from text using LLMs with intelligent adaptation."""

    def __init__(self):
        self.ai_provider = get_ai_provider()
        self.db = get_db()
        self.classifier = DocumentClassifierService()
        self.narrative_extractor = IncrementalNarrativeExtractor()
        self.informative_extractor = InformativeBookExtractor()  # NEW

    async def extract_from_text(
        self,
        text: str,
        tenant_id: str,
        title: str,
        config: ExtractionConfig | None = None,
        auto_detect_type: bool = True,
    ) -> Any:  # Can return KnowledgeGraph or NarrativeGraph
        """
        Extract knowledge graph from text with intelligent type detection.

        The system automatically detects if the document is:
        - NARRATIVE (historia) → Timeline + personajes + eventos
        - TECHNICAL → Componentes + procesos
        - EXPLANATORY → Conceptos + jerarquías
        - etc.

        And adapts the extraction strategy accordingly.
        """
        config = config or ExtractionConfig()

        logger.info(f"Starting intelligent knowledge extraction for '{title}'")

        # PHASE 0: Detect document type
        if auto_detect_type:
            logger.info("🔍 Detecting document type...")
            classification = await self.classifier.classify_document(text, title)
            logger.info(f"✓ Detected: {classification.document_type.value.upper()}")
            logger.info(f"  Confidence: {classification.confidence:.1%}")
            logger.info(f"  Strategy: {classification.suggested_strategy}")

            if classification.characteristics:
                logger.info("  Characteristics:")
                for char in classification.characteristics[:3]:
                    logger.info(f"    • {char}")

            # Use specialized extractor based on type
            if classification.document_type == DocumentType.NARRATIVE:
                logger.info("📖 Using INCREMENTAL NARRATIVE extractor")
                logger.info("   ✓ Saves to Neo4j as it processes")
                logger.info("   ✓ Uses previous context to avoid duplicates")
                logger.info("   ✓ Creates NEXT relationships between events")
                narrative_graph = await self.narrative_extractor.extract_narrative_incremental(
                    text, tenant_id, title
                )
                return narrative_graph

            elif classification.document_type in [
                DocumentType.SELF_HELP,
                DocumentType.STRATEGY_GUIDE,
            ]:
                logger.info("🎯 Using ADVANCED INFORMATIVE BOOK extractor")
                logger.info("   ✓ Hybrid structure: Hierarchy + Semantic relations")
                logger.info("   ✓ Rich metadata: difficulty, actionability, when to use")
                logger.info("   ✓ Cross-chapter connections")
                logger.info("   ✓ Ready for personalization")
                informative_graph = await self.informative_extractor.extract_informative_book(
                    text, tenant_id, title
                )
                return informative_graph

        # For other types, use standard extraction
        logger.info("📊 Using standard knowledge graph extraction")
        return await self._standard_extraction(text, tenant_id, title, config)

    async def _standard_extraction(
        self,
        text: str,
        tenant_id: str,
        title: str,
        config: ExtractionConfig,
    ) -> KnowledgeGraph:
        """Standard knowledge graph extraction (original method)."""

        # Phase 1: Chunk and extract triples
        chunks = self._chunk_text(text, config.chunk_size, config.overlap)
        logger.info(f"Split text into {len(chunks)} chunks")

        triples = []
        for i, chunk in enumerate(chunks, 1):
            logger.info(f"Processing chunk {i}/{len(chunks)}")
            chunk_triples = await self._extract_triples_from_chunk(chunk, i, config)
            triples.extend(chunk_triples)

        logger.info(f"Extracted {len(triples)} initial triples")

        # Phase 2: Standardize entities
        if config.enable_standardization:
            logger.info("Standardizing entities...")
            triples = await self._standardize_entities(triples)
            logger.info(f"After standardization: {len(triples)} triples")

        # Phase 3: Infer relationships
        if config.enable_inference:
            logger.info("Inferring additional relationships...")
            inferred_triples = await self._infer_relationships(triples, config)
            triples.extend(inferred_triples)
            logger.info(f"After inference: {len(triples)} total triples")

        # Extract unique entities
        entities = self._extract_entities(triples)

        # Create knowledge graph
        graph = KnowledgeGraph(
            graph_id=str(uuid.uuid4()),
            tenant_id=tenant_id,
            title=title,
            source_text=text[:1000],
            triples=triples,
            entities=entities,
            num_nodes=len(entities),
            num_edges=len(triples),
            num_inferred=sum(1 for t in triples if t.inferred),
        )

        # Save to Neo4j
        await self._save_to_neo4j(graph)

        logger.info(f"✅ Knowledge graph created: {graph.graph_id}")
        return graph

    def _chunk_text(self, text: str, chunk_size: int, overlap: int) -> list[str]:
        """Split text into overlapping chunks."""
        words = text.split()
        chunks = []

        for i in range(0, len(words), chunk_size - overlap):
            chunk = " ".join(words[i : i + chunk_size])
            if chunk:
                chunks.append(chunk)

        return chunks

    async def _extract_triples_from_chunk(
        self, chunk: str, chunk_num: int, config: ExtractionConfig
    ) -> list[Triple]:
        """Extract SPO triples from a text chunk using LLM."""
        prompt = self._build_extraction_prompt(chunk, config)

        try:
            response = await self.ai_provider.generate_response(
                prompt=prompt,
                context=None,
                temperature=config.temperature,
                max_tokens=config.max_tokens,
            )

            if not response or not response.strip():
                logger.warning(f"Empty response from LLM for chunk {chunk_num}")
                return []

            logger.debug(f"LLM response for chunk {chunk_num}: {response[:300]}...")

            # Parse JSON response
            triples_data = self._parse_llm_response(response)

            if not triples_data:
                logger.warning(f"No triples extracted from chunk {chunk_num}")
                return []

            # Convert to Triple objects
            triples = []
            for data in triples_data:
                if not isinstance(data, dict):
                    continue

                subject = data.get("subject", "").lower().strip()
                predicate = data.get("predicate", "").lower().strip()
                obj = data.get("object", "").lower().strip()

                if not subject or not predicate or not obj:
                    continue

                if len(predicate.split()) > config.max_predicate_words:
                    predicate = " ".join(predicate.split()[: config.max_predicate_words])

                triple = Triple(
                    subject=subject,
                    predicate=predicate,
                    object=obj,
                    chunk=chunk_num,
                    source=TripleSource.EXTRACTED,
                )

                triples.append(triple)

            logger.info(f"✓ Extracted {len(triples)} triples from chunk {chunk_num}")
            return triples

        except Exception as e:
            logger.error(f"Error extracting triples from chunk {chunk_num}: {e}")
            return []

    def _build_extraction_prompt(self, chunk: str, config: ExtractionConfig) -> str:
        """Build prompt for triple extraction."""
        return f"""Extract knowledge relationships as Subject-Predicate-Object triples.

RULES:
1. Predicates max {config.max_predicate_words} words
2. Lowercase all text
3. Replace pronouns with names
4. Be specific

TEXT:
```
{chunk}
```

Return ONLY JSON array:
[{{"subject": "x", "predicate": "y", "object": "z"}}]

JSON:"""

    def _parse_llm_response(self, response: str) -> list[dict]:
        """Parse LLM response to extract JSON."""
        if not response or not response.strip():
            return []

        try:
            response = re.sub(r"```json\n?", "", response)
            response = re.sub(r"```\n?", "", response)

            json_match = re.search(r"\[.*\]", response, re.DOTALL)
            if json_match:
                parsed = json.loads(json_match.group(0))
                if isinstance(parsed, list):
                    return parsed

            parsed = json.loads(response.strip())
            if isinstance(parsed, list):
                return parsed

            return []
        except Exception as e:
            logger.error(f"JSON parsing error: {e}")
            return []

    async def _standardize_entities(self, triples: list[Triple]) -> list[Triple]:
        """Standardize entity names."""
        # Simplified for now
        standardized = []
        for triple in triples:
            if triple.subject != triple.object:
                standardized.append(triple)
        return standardized

    async def _infer_relationships(
        self, triples: list[Triple], config: ExtractionConfig
    ) -> list[Triple]:
        """Infer additional relationships."""
        # Simplified for now
        return []

    def _extract_entities(self, triples: list[Triple]) -> list[Entity]:
        """Extract unique entities."""
        entity_dict = {}

        for triple in triples:
            for entity_name in [triple.subject, triple.object]:
                if entity_name not in entity_dict:
                    entity_dict[entity_name] = Entity(
                        entity_id=str(uuid.uuid4()),
                        name=entity_name,
                    )

        return list(entity_dict.values())

    async def _save_to_neo4j(self, graph: KnowledgeGraph):
        """Save complete graph to Neo4j with entities and relationships."""
        try:
            # 1. Crear nodo del grafo
            graph_query = """
            MERGE (t:Tenant {tenant_id: $tenant_id})
            CREATE (g:KnowledgeGraph {
                graph_id: $graph_id,
                title: $title,
                created_at: datetime($created_at),
                num_nodes: $num_nodes,
                num_edges: $num_edges,
                num_inferred: $num_inferred
            })
            MERGE (t)-[:HAS_KNOWLEDGE_GRAPH]->(g)
            RETURN g
            """

            await self.db.execute_query(
                graph_query,
                {
                    "tenant_id": graph.tenant_id,
                    "graph_id": graph.graph_id,
                    "title": graph.title,
                    "created_at": graph.created_at.isoformat(),
                    "num_nodes": graph.num_nodes,
                    "num_edges": graph.num_edges,
                    "num_inferred": graph.num_inferred,
                },
            )

            logger.info("✅ Created KnowledgeGraph node")

            # 2. Crear entidades (KGEntity) with embeddings
            logger.info(f"   Creating {len(graph.entities)} entities with embeddings...")

            # Generate embeddings for all entities
            try:
                from apps.ai.services.embedding_service import get_embedding_service

                embedding_service = get_embedding_service()
                entity_names = [entity.name for entity in graph.entities]

                logger.info(f"   Generating embeddings for {len(entity_names)} entities...")
                embeddings = await embedding_service.generate_embeddings(entity_names)
                logger.info(f"   ✓ Generated {len(embeddings)} embeddings")

            except Exception as e:
                logger.warning(f"   Could not generate embeddings: {e}")
                logger.warning("   Falling back to creating entities without embeddings")
                embeddings = [None] * len(graph.entities)

            for entity, embedding in zip(graph.entities, embeddings, strict=False):
                if embedding:
                    entity_query = """
                    MATCH (g:KnowledgeGraph {graph_id: $graph_id})
                    MERGE (e:KGEntity {name: $name, graph_id: $graph_id})
                    SET e.entity_id = $entity_id,
                        e.embedding = $embedding,
                        e.tenant_id = $tenant_id
                    MERGE (g)-[:HAS_ENTITY]->(e)
                    RETURN e
                    """

                    await self.db.execute_query(
                        entity_query,
                        {
                            "graph_id": graph.graph_id,
                            "entity_id": entity.entity_id,
                            "name": entity.name,
                            "embedding": embedding,
                            "tenant_id": graph.tenant_id,
                        },
                    )
                else:
                    # Fallback without embedding
                    entity_query = """
                    MATCH (g:KnowledgeGraph {graph_id: $graph_id})
                    MERGE (e:KGEntity {name: $name, graph_id: $graph_id})
                    SET e.entity_id = $entity_id,
                        e.tenant_id = $tenant_id
                    MERGE (g)-[:HAS_ENTITY]->(e)
                    RETURN e
                    """

                    await self.db.execute_query(
                        entity_query,
                        {
                            "graph_id": graph.graph_id,
                            "entity_id": entity.entity_id,
                            "name": entity.name,
                            "tenant_id": graph.tenant_id,
                        },
                    )

            logger.info(f"   ✓ Created {len(graph.entities)} entities with embeddings")

            # 3. Crear relaciones (RELATES_TO)
            logger.info(f"   Creating {len(graph.triples)} relationships...")

            for triple in graph.triples:
                rel_query = """
                MATCH (s:KGEntity {name: $subject, graph_id: $graph_id})
                MATCH (o:KGEntity {name: $object, graph_id: $graph_id})
                MERGE (s)-[r:RELATES_TO {
                    predicate: $predicate,
                    inferred: $inferred,
                    confidence: $confidence,
                    source: $source,
                    graph_id: $graph_id
                }]->(o)
                RETURN r
                """

                await self.db.execute_query(
                    rel_query,
                    {
                        "graph_id": graph.graph_id,
                        "subject": triple.subject,
                        "predicate": triple.predicate,
                        "object": triple.object,
                        "inferred": triple.inferred,
                        "confidence": triple.confidence,
                        "source": triple.source.value,
                    },
                )

            logger.info(f"   ✓ Created {len(graph.triples)} relationships")
            logger.info(f"✅ Complete graph saved to Neo4j: {graph.graph_id}")

        except Exception as e:
            logger.error(f"Error saving to Neo4j: {e}")
            import traceback

            logger.error(traceback.format_exc())
