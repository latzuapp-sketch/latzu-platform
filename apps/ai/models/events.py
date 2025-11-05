"""
Event models for data pipeline.

Based on "Designing Data-Intensive Applications" principles:
- Immutable events
- Rich context
- Schema evolution support
"""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class EventSource(str, Enum):
    """Source of the event."""
    USER = "user"
    AI_MODEL = "ai_model"
    SYSTEM = "system"


class InteractionType(str, Enum):
    """Type of user interaction."""
    CHAT_MESSAGE = "chat_message"
    BOOK_EXTRACTION = "book_extraction"
    CONCEPT_EXPLORATION = "concept_exploration"
    QUESTION_ASKED = "question_asked"
    FEEDBACK_GIVEN = "feedback_given"
    NAVIGATION = "navigation"


class FeedbackType(str, Enum):
    """Type of feedback."""
    EXPLICIT_POSITIVE = "explicit_positive"  # "helpful", "gracias"
    EXPLICIT_NEGATIVE = "explicit_negative"  # "not helpful", "wrong"
    IMPLICIT_POSITIVE = "implicit_positive"  # Explored more, asked follow-up
    IMPLICIT_NEGATIVE = "implicit_negative"  # Left immediately, corrected AI


class BaseEvent(BaseModel):
    """Base event schema - all events inherit from this."""

    event_id: str
    event_type: str
    source: EventSource
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    # Context
    tenant_id: str
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    graph_id: Optional[str] = None

    # Metadata
    metadata: Dict[str, Any] = Field(default_factory=dict)

    # Schema version (for evolution)
    schema_version: str = "1.0"


class UserInteractionEvent(BaseEvent):
    """User interaction event."""

    event_type: str = "user_interaction"
    source: EventSource = EventSource.USER

    # Interaction details
    interaction_type: InteractionType
    content: str  # User's message/query

    # Context at time of interaction
    conversation_history: List[Dict] = Field(default_factory=list)
    current_topic: Optional[str] = None
    user_intent: Optional[str] = None  # Detected intent

    # Navigation context
    previous_action: Optional[str] = None
    time_on_page: Optional[float] = None


class ModelResponseEvent(BaseEvent):
    """AI model response event."""

    event_type: str = "model_response"
    source: EventSource = EventSource.AI_MODEL

    # Request details
    prompt: str
    prompt_tokens: int = 0

    # Response details
    response: str
    response_tokens: int = 0
    model_name: str
    temperature: float

    # Performance
    latency_ms: float

    # Quality indicators
    confidence: Optional[float] = None
    used_graph_context: bool = False
    graph_concepts_used: List[str] = Field(default_factory=list)


class ExtractionEvent(BaseEvent):
    """Book extraction event."""

    event_type: str = "extraction"
    source: EventSource = EventSource.SYSTEM

    # Book details
    book_title: str
    book_type: str  # narrative, strategy_guide, etc.
    word_count: int

    # Extraction details
    extraction_strategy: str
    chapters_processed: int
    principles_extracted: int

    # Performance
    total_time_seconds: float
    total_cost_usd: float
    model_calls: int

    # Quality
    avg_principle_quality: Optional[float] = None


class FeedbackEvent(BaseEvent):
    """User feedback event."""

    event_type: str = "feedback"
    source: EventSource = EventSource.USER

    feedback_type: FeedbackType

    # What the feedback is about
    target_response_id: Optional[str] = None
    target_concept_id: Optional[str] = None

    # Feedback content
    feedback_text: Optional[str] = None
    rating: Optional[int] = None  # 1-5 stars

    # Implicit feedback signals
    action_taken: Optional[str] = None  # "explored_more", "left", "asked_followup"
    time_to_feedback: Optional[float] = None


class EnrichmentJobEvent(BaseEvent):
    """Graph enrichment job event."""

    event_type: str = "enrichment_job"
    source: EventSource = EventSource.SYSTEM

    job_type: str  # "deep_inference", "embeddings", "cross_book", "thematic"
    status: str  # "queued", "processing", "completed", "failed"

    # Job details
    target_graph_id: str
    priority: int = 5

    # Results (when completed)
    improvements_made: List[Dict] = Field(default_factory=list)
    execution_time_seconds: Optional[float] = None


class KnowledgeGapEvent(BaseEvent):
    """Detected knowledge gap event."""

    event_type: str = "knowledge_gap"
    source: EventSource = EventSource.SYSTEM

    # Gap details
    gap_type: str  # "missing_connection", "unclear_explanation", "missing_example"
    affected_concept: str
    user_query_that_revealed_gap: str

    # Severity
    severity: int = Field(default=5, ge=1, le=10)
    frequency: int = 1  # How many times this gap encountered

    # Suggested fix
    suggested_enrichment: Optional[str] = None


class GraphQualityMetric(BaseModel):
    """Quality metrics for a knowledge graph."""

    graph_id: str
    measured_at: datetime = Field(default_factory=datetime.utcnow)

    # Completeness
    concept_coverage: float  # % of book concepts extracted
    connection_density: float  # avg connections per node

    # Quality
    explanation_clarity: float  # based on user feedback
    example_richness: float  # avg examples per concept
    actionability_score: float  # how actionable

    # Usage
    total_queries: int
    unique_users: int
    avg_satisfaction: float  # from feedback

    # Improvement velocity
    enrichments_applied: int
    quality_trend: float  # positive = improving


# Pulsar topic configuration
PULSAR_TOPICS = {
    "user-interactions": "persistent://public/default/user-interactions",
    "model-responses": "persistent://public/default/model-responses",
    "extraction-events": "persistent://public/default/extraction-events",
    "feedback-events": "persistent://public/default/feedback-events",
    "enrichment-jobs": "persistent://public/default/enrichment-jobs",
    "knowledge-gaps": "persistent://public/default/knowledge-gaps",
    "improvements": "persistent://public/default/improvements",
}

