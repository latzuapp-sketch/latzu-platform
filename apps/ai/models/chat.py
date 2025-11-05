"""Chat models and schemas."""

from datetime import datetime
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


class MessageRole(str, Enum):
    """Message role in a conversation."""

    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"
    FUNCTION = "function"


class FlowStepType(str, Enum):
    """Type of flow step."""

    QUESTION = "question"
    VALIDATION = "validation"
    ACTION = "action"
    DECISION = "decision"
    COMPLETE = "complete"


class ChatMessage(BaseModel):
    """Individual chat message."""

    role: MessageRole
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    metadata: dict[str, Any] = Field(default_factory=dict)
    function_call: Optional[dict[str, Any]] = None


class FlowStep(BaseModel):
    """Represents a step in a conversational flow."""

    step_id: str
    step_type: FlowStepType
    prompt: str
    required: bool = True
    validation_rules: Optional[dict[str, Any]] = None
    next_step: Optional[str] = None
    conditions: Optional[dict[str, Any]] = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class FlowContext(BaseModel):
    """Context for managing conversational flows."""

    flow_id: str
    current_step: str
    collected_data: dict[str, Any] = Field(default_factory=dict)
    steps: list[FlowStep]
    completed: bool = False
    started_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None


class ChatSession(BaseModel):
    """Chat session with history and context."""

    session_id: str
    tenant_id: str
    user_id: Optional[str] = None
    messages: list[ChatMessage] = Field(default_factory=list)
    context: dict[str, Any] = Field(default_factory=dict)
    flow_context: Optional[FlowContext] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    metadata: dict[str, Any] = Field(default_factory=dict)

    def add_message(self, role: MessageRole, content: str, **kwargs) -> ChatMessage:
        """Add a message to the session."""
        message = ChatMessage(role=role, content=content, **kwargs)
        self.messages.append(message)
        self.updated_at = datetime.utcnow()
        return message


class ChatResponse(BaseModel):
    """Response from the chat system."""

    message: str
    session_id: str
    requires_input: bool = False
    flow_step: Optional[FlowStep] = None
    suggestions: list[str] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=datetime.utcnow)

