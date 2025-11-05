"""Document type classification and specialized extraction models."""

from datetime import datetime
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


class DocumentType(str, Enum):
    """Type of document detected."""

    NARRATIVE = "narrative"  # Historias, novelas, cuentos
    TECHNICAL = "technical"  # Documentos técnicos, papers
    EXPLANATORY = "explanatory"  # Explicaciones, tutoriales
    HISTORICAL = "historical"  # Documentos históricos con cronología
    LEGAL = "legal"  # Contratos, términos legales
    SCIENTIFIC = "scientific"  # Papers científicos
    NEWS = "news"  # Noticias, artículos periodísticos
    CONVERSATIONAL = "conversational"  # Chat, diálogos

    # Informative/Practical books
    SELF_HELP = "self_help"  # Desarrollo personal
    STRATEGY_GUIDE = "strategy_guide"  # Arte Guerra, 48 Leyes
    PRACTICAL_MANUAL = "practical_manual"  # Manuales prácticos

    OTHER = "other"


class DocumentClassification(BaseModel):
    """Classification result of a document."""

    document_type: DocumentType
    confidence: float = Field(ge=0.0, le=1.0)
    characteristics: list[str] = Field(default_factory=list)
    suggested_strategy: str
    reasoning: Optional[str] = None


class TimelineEvent(BaseModel):
    """Event in a timeline (for narratives/historical docs)."""

    event_id: str
    title: str
    description: str
    timestamp: Optional[str] = None  # "Capítulo 1", "1950", etc.
    entities_involved: list[str] = Field(default_factory=list)
    location: Optional[str] = None
    importance: int = Field(default=5, ge=1, le=10)
    sequence_number: Optional[int] = None


class Character(BaseModel):
    """Character in a narrative."""

    name: str
    aliases: list[str] = Field(default_factory=list)
    role: Optional[str] = None  # protagonist, antagonist, supporting
    description: Optional[str] = None
    relationships: list[dict[str, str]] = Field(default_factory=list)
    first_appearance: Optional[str] = None
    traits: list[str] = Field(default_factory=list)


class NarrativeGraph(BaseModel):
    """Specialized graph for narrative/story documents."""

    graph_id: str
    title: str
    document_type: DocumentType = DocumentType.NARRATIVE

    # Timeline
    timeline: list[TimelineEvent] = Field(default_factory=list)

    # Characters
    characters: list[Character] = Field(default_factory=list)

    # Locations
    locations: list[str] = Field(default_factory=list)

    # Themes
    themes: list[str] = Field(default_factory=list)

    # Plot structure
    exposition: Optional[str] = None
    rising_action: list[str] = Field(default_factory=list)
    climax: Optional[str] = None
    falling_action: list[str] = Field(default_factory=list)
    resolution: Optional[str] = None

    # Standard graph elements
    entities: list[dict] = Field(default_factory=list)
    relationships: list[dict] = Field(default_factory=list)


class ConceptualGraph(BaseModel):
    """Specialized graph for explanatory/technical documents."""

    graph_id: str
    title: str
    document_type: DocumentType = DocumentType.EXPLANATORY

    # Main concepts
    concepts: list[dict[str, Any]] = Field(default_factory=list)

    # Definitions
    definitions: dict[str, str] = Field(default_factory=dict)

    # Hierarchies (parent-child relationships)
    hierarchies: list[dict] = Field(default_factory=list)

    # Processes/Steps
    processes: list[dict] = Field(default_factory=list)

    # Dependencies
    dependencies: list[dict] = Field(default_factory=list)

    # Examples
    examples: list[dict] = Field(default_factory=list)


class ExtractionStrategy(BaseModel):
    """Strategy for extracting knowledge based on document type."""

    document_type: DocumentType
    prompts: dict[str, str] = Field(default_factory=dict)
    focus_areas: list[str] = Field(default_factory=list)
    visualization_type: str = "standard"  # timeline, concept_map, network, flowchart
    special_features: list[str] = Field(default_factory=list)


