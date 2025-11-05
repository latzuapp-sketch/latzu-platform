"""Interaction tracking models."""

from datetime import datetime
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


class InteractionType(str, Enum):
    """Type of interaction."""

    CHAT_MESSAGE = "chat_message"
    FUNCTION_CALL = "function_call"
    API_REQUEST = "api_request"
    FLOW_COMPLETION = "flow_completion"
    ERROR = "error"
    SYSTEM_EVENT = "system_event"


class InteractionCategory(str, Enum):
    """Category for interaction classification."""

    INFORMATION_RETRIEVAL = "information_retrieval"
    DATA_CREATION = "data_creation"
    DATA_MODIFICATION = "data_modification"
    DATA_DELETION = "data_deletion"
    WORKFLOW_EXECUTION = "workflow_execution"
    ERROR_HANDLING = "error_handling"
    USER_ONBOARDING = "user_onboarding"
    SYSTEM_CONFIGURATION = "system_configuration"
    REPORTING = "reporting"
    OTHER = "other"


class InteractionSource(str, Enum):
    """Source of the interaction."""

    USER = "user"
    AI = "ai"
    SYSTEM = "system"


class InteractionLog(BaseModel):
    """Complete log of an interaction."""

    interaction_id: str
    tenant_id: str
    session_id: Optional[str] = None
    user_id: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    # Interaction details
    interaction_type: InteractionType
    source: InteractionSource
    category: Optional[InteractionCategory] = None

    # Content
    input_data: dict[str, Any] = Field(default_factory=dict)
    output_data: dict[str, Any] = Field(default_factory=dict)
    context: dict[str, Any] = Field(default_factory=dict)

    # Metrics
    duration_ms: Optional[float] = None
    success: bool = True
    error_message: Optional[str] = None

    # Metadata
    metadata: dict[str, Any] = Field(default_factory=dict)
    tags: list[str] = Field(default_factory=list)

    # Auto-categorization
    auto_categorized: bool = False
    confidence_score: Optional[float] = None


class InteractionMetrics(BaseModel):
    """Aggregated metrics for interactions."""

    tenant_id: str
    category: InteractionCategory
    total_count: int = 0
    success_count: int = 0
    error_count: int = 0
    avg_duration_ms: float = 0.0
    total_duration_ms: float = 0.0
    last_interaction: Optional[datetime] = None
    common_patterns: list[str] = Field(default_factory=list)
    optimization_suggestions: list[str] = Field(default_factory=list)

