"""Models for informative books with hybrid structure."""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class BookStructureType(str, Enum):
    """Type of book structure."""

    NUMBERED_LAWS = "numbered_laws"  # 48 Leyes, etc.
    NUMBERED_PRINCIPLES = "numbered_principles"
    CHAPTERS = "chapters"
    PARTS_AND_CHAPTERS = "parts_and_chapters"
    SECTIONS = "sections"
    MIXED = "mixed"


class ApplicationContext(str, Enum):
    """Context where a principle can be applied."""

    BUSINESS = "business"
    PERSONAL_DEVELOPMENT = "personal_development"
    RELATIONSHIPS = "relationships"
    LEADERSHIP = "leadership"
    NEGOTIATION = "negotiation"
    WARFARE = "warfare"
    POLITICS = "politics"
    SALES = "sales"
    STRATEGY = "strategy"
    EDUCATION = "education"
    MILITARY = "military"
    GENERAL = "general"


class Chapter(BaseModel):
    """Chapter or main section of a book."""

    chapter_id: str
    number: int
    title: str
    summary: Optional[str] = None
    key_themes: List[str] = Field(default_factory=list)
    word_count: Optional[int] = None


class Principle(BaseModel):
    """A principle, law, or key concept from informative book."""

    principle_id: str
    number: Optional[int] = None  # For numbered laws/principles
    title: str
    core_idea: str  # 1 sentence essence
    detailed_explanation: str

    # When and how to use
    when_to_apply: List[str] = Field(default_factory=list)
    when_not_to_apply: List[str] = Field(default_factory=list)
    how_to_apply: List[str] = Field(default_factory=list)

    # Examples
    historical_examples: List[Dict[str, str]] = Field(default_factory=list)
    modern_applications: List[Dict[str, str]] = Field(default_factory=list)

    # Psychological/theoretical basis
    psychological_basis: Optional[str] = None
    theoretical_foundation: Optional[str] = None

    # Learning metadata
    difficulty: int = Field(default=5, ge=1, le=10)
    actionability: int = Field(default=5, ge=1, le=10)  # How easily can you apply it
    importance: int = Field(default=5, ge=1, le=10)
    learning_time_minutes: int = 15

    # Connections
    prerequisites: List[str] = Field(default_factory=list)
    builds_upon: List[str] = Field(default_factory=list)
    related_principles: List[str] = Field(default_factory=list)
    contradicts: List[str] = Field(default_factory=list)

    # Application contexts
    applies_to: List[ApplicationContext] = Field(default_factory=list)

    # Categorization
    category: Optional[str] = None
    tags: List[str] = Field(default_factory=list)


class ConceptCluster(BaseModel):
    """Meta-node grouping related concepts."""

    cluster_id: str
    name: str
    description: str
    concepts_included: List[str] = Field(default_factory=list)
    spans_chapters: List[int] = Field(default_factory=list)
    unified_theme: str


class UserLearningProfile(BaseModel):
    """User profile for personalized learning."""

    user_id: str

    # Learning preferences
    knowledge_level: str = "intermediate"  # beginner, intermediate, advanced, expert
    learning_style: str = "balanced"  # visual, text, practical, theoretical, balanced
    learning_speed: str = "medium"  # slow, medium, fast
    depth_preference: str = "moderate"  # overview, moderate, deep

    # Goals and interests
    learning_goals: List[str] = Field(default_factory=list)
    application_contexts: List[ApplicationContext] = Field(default_factory=list)
    interests: List[str] = Field(default_factory=list)

    # Progress tracking
    concepts_learned: List[str] = Field(default_factory=list)
    books_studied: List[str] = Field(default_factory=list)
    current_focus: Optional[str] = None


class PersonalizedSummary(BaseModel):
    """Personalized summary of a book for a specific user."""

    book_id: str
    user_id: str

    # Tailored content
    executive_summary: str
    key_takeaways: List[str]
    relevant_principles: List[Principle]
    recommended_learning_path: List[str]
    estimated_total_time: int  # minutes

    # Personalization metadata
    adapted_for_level: str
    adapted_for_goals: List[str]
    filtered_by_context: List[ApplicationContext]

    created_at: datetime = Field(default_factory=datetime.utcnow)


class InformativeBookGraph(BaseModel):
    """Complete graph for an informative book with hybrid structure."""

    graph_id: str
    title: str
    author: Optional[str] = None
    structure_type: BookStructureType

    # Hierarchical organization
    chapters: List[Chapter] = Field(default_factory=list)

    # Content
    principles: List[Principle] = Field(default_factory=list)
    concept_clusters: List[ConceptCluster] = Field(default_factory=list)

    # Metadata
    total_principles: int = 0
    total_chapters: int = 0
    average_difficulty: float = 5.0
    main_themes: List[str] = Field(default_factory=list)
    application_domains: List[ApplicationContext] = Field(default_factory=list)

    created_at: datetime = Field(default_factory=datetime.utcnow)

