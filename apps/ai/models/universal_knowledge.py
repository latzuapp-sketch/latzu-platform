"""Universal knowledge models for ANY type of content."""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class ContentType(str, Enum):
    """Universal content types."""

    # Literatura
    NARRATIVE_FICTION = "narrative_fiction"  # Novelas, cuentos

    # Desarrollo Personal
    SELF_HELP = "self_help"  # Libros de autoayuda
    STRATEGY_GUIDE = "strategy_guide"  # 48 Leyes, Arte Guerra
    SEDUCTION_PSYCHOLOGY = "seduction_psychology"  # Arte Seducción
    PRODUCTIVITY = "productivity"  # GTD, Hábitos

    # Académico
    TEXTBOOK_MEDICINE = "textbook_medicine"
    TEXTBOOK_ENGINEERING = "textbook_engineering"
    TEXTBOOK_COMPUTER_SCIENCE = "textbook_cs"
    TEXTBOOK_BUSINESS = "textbook_business"
    TEXTBOOK_LAW = "textbook_law"

    # Práctico
    HOWTO_MANUAL = "howto_manual"  # Manuales prácticos
    TUTORIAL = "tutorial"
    REFERENCE = "reference"

    # Profesional
    TECHNICAL_PAPER = "technical_paper"
    RESEARCH_PAPER = "research_paper"
    WHITE_PAPER = "white_paper"

    # Otros
    PHILOSOPHY = "philosophy"
    HISTORY = "history"
    BIOGRAPHY = "biography"


class AcademicDomain(str, Enum):
    """Academic domains for knowledge organization."""

    MEDICINE = "medicine"
    ENGINEERING = "engineering"
    COMPUTER_SCIENCE = "computer_science"
    BUSINESS = "business"
    LAW = "law"
    PSYCHOLOGY = "psychology"
    PHILOSOPHY = "philosophy"
    MATHEMATICS = "mathematics"
    PHYSICS = "physics"
    CHEMISTRY = "chemistry"


class ExtractionMetrics(BaseModel):
    """Metrics for extraction process."""

    total_tokens_used: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    api_calls_made: int = 0
    sections_processed: int = 0
    entities_created: int = 0
    entities_merged: int = 0  # Deduplicados
    relationships_created: int = 0
    processing_time_seconds: float = 0.0
    estimated_cost_usd: float = 0.0


class PracticalLesson(BaseModel):
    """Lesson extracted from practical books (48 Laws, Art of War, etc.)."""

    lesson_id: str
    law_number: Optional[int] = None  # For numbered laws/principles
    title: str
    summary: str
    detailed_explanation: str
    key_principles: List[str] = Field(default_factory=list)
    examples: List[Dict[str, str]] = Field(default_factory=list)
    counterexamples: List[Dict[str, str]] = Field(default_factory=list)
    how_to_apply: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    related_laws: List[str] = Field(default_factory=list)
    historical_examples: List[Dict] = Field(default_factory=list)


class ConceptNode(BaseModel):
    """Universal concept node - works for any domain."""

    concept_id: str
    name: str
    definition: str
    domain: Optional[AcademicDomain] = None

    # Connections to existing knowledge
    prerequisites: List[str] = Field(default_factory=list)
    builds_upon: List[str] = Field(default_factory=list)
    related_concepts: List[str] = Field(default_factory=list)

    # Learning optimization
    difficulty_level: int = Field(default=5, ge=1, le=10)
    estimated_learning_time_minutes: Optional[int] = None
    key_for_understanding: List[str] = Field(default_factory=list)

    # Rich content
    examples: List[str] = Field(default_factory=list)
    applications: List[str] = Field(default_factory=list)
    common_misconceptions: List[str] = Field(default_factory=list)


class UniversalKnowledgeGraph(BaseModel):
    """Universal knowledge graph for ANY content type."""

    graph_id: str
    title: str
    content_type: ContentType
    domain: Optional[AcademicDomain] = None

    # Universal elements
    concepts: List[ConceptNode] = Field(default_factory=list)
    lessons: List[PracticalLesson] = Field(default_factory=list)

    # Metadata
    extraction_metrics: ExtractionMetrics
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # For curriculum building
    curriculum_path: Optional[List[str]] = None  # Optimal learning order
    prerequisite_knowledge: List[str] = Field(default_factory=list)


