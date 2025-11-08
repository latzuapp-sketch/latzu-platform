"""Intelligent document classification service."""

from apps.ai.models.document_types import (
    DocumentClassification,
    DocumentType,
    ExtractionStrategy,
)
from apps.ai.services.vertex_ai_client import get_vertex_client
from shared.logging import get_logger

logger = get_logger(__name__)


class DocumentClassifierService:
    """Service to classify documents and determine extraction strategy."""

    def __init__(self):
        self.vertex_client = get_vertex_client()

    async def classify_document(
        self, text: str, title: str | None = None
    ) -> DocumentClassification:
        """
        Classify a document to determine its type and best extraction strategy.

        Returns:
            DocumentClassification with type, confidence, and suggested strategy
        """
        # Take a sample for classification (first 2000 words)
        words = text.split()
        sample = " ".join(words[:2000])

        prompt = self._build_classification_prompt(sample, title)

        try:
            response = await self.vertex_client.generate_json(
                prompt=prompt,
                temperature=0.1,  # Very deterministic
            )

            return self._parse_classification(response)

        except Exception as e:
            logger.error(f"Error classifying document: {e}")
            # Fallback to basic classification
            return self._basic_classification(text, title)

    def _build_classification_prompt(self, sample_text: str, title: str | None = None) -> str:
        """Build prompt for document classification."""
        return f"""Analyze this document and classify its type.

TITLE: {title or "Unknown"}

TEXT SAMPLE (first 2000 words):
```
{sample_text}
```

Classify this document into ONE of these types:
1. NARRATIVE - Stories, novels, fiction (has plot, characters, timeline)
2. STRATEGY_GUIDE - Strategic/practical guides (Art of War, 48 Laws of Power, etc.)
3. SELF_HELP - Self-help, personal development books
4. TECHNICAL - Technical docs, manuals, API docs
5. EXPLANATORY - Tutorials, explanations, how-to guides
6. HISTORICAL - Historical documents with chronology
7. SCIENTIFIC - Research papers, scientific articles
8. LEGAL - Contracts, legal documents
9. NEWS - News articles, journalism
10. CONVERSATIONAL - Dialogs, interviews, chats
11. OTHER - Doesn't fit above categories

IMPORTANT: If the text discusses military strategy, tactics, warfare, strategic principles,
or practical laws/rules for success, classify as STRATEGY_GUIDE.

Return ONLY this JSON structure:
{{
  "document_type": "narrative",
  "confidence": 0.95,
  "characteristics": [
    "Has characters with names",
    "Contains dialogue",
    "Events follow chronological order",
    "Has narrative arc"
  ],
  "reasoning": "This is clearly a fictional narrative with character development, plot, and temporal progression."
}}

JSON:"""

    def _parse_classification(self, response: dict) -> DocumentClassification:
        """Parse classification response."""
        doc_type_str = response.get("document_type", "other")

        # Map to enum
        try:
            doc_type = DocumentType(doc_type_str.lower())
        except ValueError:
            doc_type = DocumentType.OTHER

        # Determine strategy
        strategy = self._get_strategy_for_type(doc_type)

        return DocumentClassification(
            document_type=doc_type,
            confidence=response.get("confidence", 0.5),
            characteristics=response.get("characteristics", []),
            suggested_strategy=strategy,
            reasoning=response.get("reasoning"),
        )

    def _basic_classification(self, text: str, title: str | None = None) -> DocumentClassification:
        """Fallback basic classification using heuristics."""
        text_lower = text.lower()
        title_lower = (title or "").lower()

        # Check for strategic/practical book indicators
        strategic_indicators = [
            "estrategia",
            "táctica",
            "guerra",
            "victoria",
            "enemigo",
            "ley",
            "principio",
            "poder",
            "seducción",
            "arte de",
            "sun tzu",
        ]
        strategic_score = sum(
            3 for ind in strategic_indicators if ind in text_lower or ind in title_lower
        )  # Weight x3 for stronger detection

        # Check for narrative indicators
        narrative_indicators = ["dijo", "pensó", "miró", "personaje"]
        narrative_score = sum(1 for ind in narrative_indicators if ind in text_lower)

        # Check for technical indicators
        technical_indicators = ["función", "método", "clase", "algoritmo", "sistema"]
        technical_score = sum(1 for ind in technical_indicators if ind in text_lower)

        # Check for explanatory indicators
        explanatory_indicators = ["ejemplo", "significa", "es decir", "por ejemplo"]
        explanatory_score = sum(1 for ind in explanatory_indicators if ind in text_lower)

        # Determine type
        if strategic_score >= 6:
            doc_type = DocumentType.STRATEGY_GUIDE  # Will use informative extractor
            confidence = min(0.95, strategic_score / 15)
        else:
            scores = {
                DocumentType.NARRATIVE: narrative_score,
                DocumentType.TECHNICAL: technical_score,
                DocumentType.EXPLANATORY: explanatory_score,
            }
            doc_type = max(scores, key=scores.get)
            confidence = min(0.8, scores[doc_type] / 10)

        return DocumentClassification(
            document_type=doc_type,
            confidence=confidence,
            characteristics=[
                "Strategic/practical guide detected"
                if strategic_score >= 4
                else f"Basic heuristic: {doc_type.value}"
            ],
            suggested_strategy=self._get_strategy_for_type(doc_type),
        )

    def _get_strategy_for_type(self, doc_type: DocumentType) -> str:
        """Get extraction strategy name for document type."""
        strategies = {
            DocumentType.NARRATIVE: "narrative_timeline",
            DocumentType.STRATEGY_GUIDE: "informative_hybrid",  # NEW
            DocumentType.SELF_HELP: "informative_hybrid",  # NEW
            DocumentType.PRACTICAL_MANUAL: "informative_hybrid",  # NEW
            DocumentType.TECHNICAL: "technical_hierarchy",
            DocumentType.EXPLANATORY: "conceptual_map",
            DocumentType.HISTORICAL: "chronological_timeline",
            DocumentType.SCIENTIFIC: "citation_network",
            DocumentType.LEGAL: "clause_structure",
            DocumentType.NEWS: "event_extraction",
            DocumentType.CONVERSATIONAL: "dialog_flow",
            DocumentType.OTHER: "standard_spo",
        }
        return strategies.get(doc_type, "standard_spo")

    def get_extraction_strategy(self, classification: DocumentClassification) -> ExtractionStrategy:
        """Get detailed extraction strategy for a classification."""

        if classification.document_type == DocumentType.NARRATIVE:
            return self._get_narrative_strategy()
        elif classification.document_type == DocumentType.EXPLANATORY:
            return self._get_explanatory_strategy()
        elif classification.document_type == DocumentType.TECHNICAL:
            return self._get_technical_strategy()
        else:
            return self._get_standard_strategy()

    def _get_narrative_strategy(self) -> ExtractionStrategy:
        """Strategy for narrative/story documents."""
        return ExtractionStrategy(
            document_type=DocumentType.NARRATIVE,
            prompts={
                "extraction": """Extract from this narrative text:

1. CHARACTERS: All character names with descriptions
2. EVENTS: Key plot events in chronological order
3. LOCATIONS: Places mentioned
4. RELATIONSHIPS: How characters relate to each other
5. TIMELINE: When events occur (chapter, time reference)
6. THEMES: Main themes or concepts

Return JSON:
{
  "characters": [{"name": "...", "role": "...", "description": "..."}],
  "events": [{"title": "...", "description": "...", "chapter": "...", "characters": [...]}],
  "locations": ["..."],
  "relationships": [{"character1": "...", "relation": "...", "character2": "..."}],
  "themes": ["..."]
}""",
                "standardization": "Standardize character names (e.g., 'Raskolnikov' vs 'Rodion' vs 'el protagonista')",
                "inference": "Infer character motivations, plot connections, and thematic relationships",
            },
            focus_areas=[
                "Character development",
                "Plot progression",
                "Temporal sequence",
                "Character relationships",
                "Thematic elements",
            ],
            visualization_type="timeline",
            special_features=[
                "chronological_timeline",
                "character_network",
                "plot_arc_visualization",
                "location_map",
            ],
        )

    def _get_explanatory_strategy(self) -> ExtractionStrategy:
        """Strategy for explanatory documents."""
        return ExtractionStrategy(
            document_type=DocumentType.EXPLANATORY,
            prompts={
                "extraction": """Extract from this explanatory text:

1. CONCEPTS: Main concepts being explained
2. DEFINITIONS: Clear definitions of terms
3. HIERARCHIES: Parent-child concept relationships
4. PROCESSES: Step-by-step procedures
5. EXAMPLES: Concrete examples given

Return JSON with these categories.""",
                "inference": "Infer prerequisite knowledge and concept dependencies",
            },
            focus_areas=["Concept hierarchy", "Dependencies", "Examples"],
            visualization_type="concept_map",
            special_features=["hierarchy_tree", "dependency_graph"],
        )

    def _get_technical_strategy(self) -> ExtractionStrategy:
        """Strategy for technical documents."""
        return ExtractionStrategy(
            document_type=DocumentType.TECHNICAL,
            prompts={
                "extraction": """Extract technical information:

1. COMPONENTS: System components, modules, classes
2. PROCESSES: Workflows, algorithms, procedures
3. DEPENDENCIES: What depends on what
4. APIS: Functions, methods, interfaces
5. DATA_FLOW: How data moves through system

Return structured JSON.""",
            },
            focus_areas=["Architecture", "Dependencies", "Data flow"],
            visualization_type="flowchart",
            special_features=["architecture_diagram", "dependency_graph"],
        )

    def _get_standard_strategy(self) -> ExtractionStrategy:
        """Standard strategy for unknown types."""
        return ExtractionStrategy(
            document_type=DocumentType.OTHER,
            prompts={
                "extraction": "Extract Subject-Predicate-Object triples",
            },
            focus_areas=["Entities", "Relationships"],
            visualization_type="network",
            special_features=[],
        )
