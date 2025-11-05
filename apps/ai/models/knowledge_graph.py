"""Knowledge Graph models for extraction and visualization."""

from datetime import datetime
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


class TripleSource(str, Enum):
    """Source of a triple."""

    EXTRACTED = "extracted"
    INFERRED = "inferred"
    STANDARDIZED = "standardized"


class Triple(BaseModel):
    """Subject-Predicate-Object triple."""

    subject: str
    predicate: str
    object: str
    chunk: Optional[int] = None
    inferred: bool = False
    confidence: float = 1.0
    source: TripleSource = TripleSource.EXTRACTED


class Entity(BaseModel):
    """Entity in knowledge graph."""

    entity_id: str
    name: str
    entity_type: Optional[str] = None
    aliases: list[str] = Field(default_factory=list)
    properties: dict[str, Any] = Field(default_factory=dict)


class KnowledgeGraph(BaseModel):
    """Complete knowledge graph."""

    graph_id: str
    tenant_id: str
    title: str
    source_text: Optional[str] = None
    source_file: Optional[str] = None
    triples: list[Triple] = Field(default_factory=list)
    entities: list[Entity] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    metadata: dict[str, Any] = Field(default_factory=dict)

    # Statistics
    num_nodes: int = 0
    num_edges: int = 0
    num_inferred: int = 0
    num_communities: int = 0


class ExtractionConfig(BaseModel):
    """Configuration for knowledge extraction."""

    chunk_size: int = 500  # words
    overlap: int = 50  # words
    max_tokens: int = 8192
    temperature: float = 0.2

    # Features
    enable_standardization: bool = True
    enable_inference: bool = True
    enable_community_detection: bool = True

    # Constraints
    max_predicate_words: int = 3
    min_confidence: float = 0.5


class DocumentUpload(BaseModel):
    """Document upload request."""

    tenant_id: str
    title: str
    content: Optional[str] = None
    file_name: Optional[str] = None
    file_type: Optional[str] = None
    config: Optional[ExtractionConfig] = None

