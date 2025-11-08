"""Chat API endpoints."""

from typing import Any, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from apps.ai.models.chat import ChatResponse, FlowStep
from apps.ai.services.chat.chat_service import ChatService
from shared.logging import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/ai/chat", tags=["AI Chat"])

# Request/Response models


class CreateSessionRequest(BaseModel):
    """Request to create a new chat session."""

    tenant_id: str
    user_id: Optional[str] = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class CreateSessionResponse(BaseModel):
    """Response with new session details."""

    session_id: str
    tenant_id: str
    created_at: str


class SendMessageRequest(BaseModel):
    """Request to send a chat message."""

    session_id: str
    tenant_id: str
    message: str
    user_id: Optional[str] = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class StartFlowRequest(BaseModel):
    """Request to start a conversational flow."""

    session_id: str
    flow_id: str
    steps: list[FlowStep]


# Initialize service
chat_service = ChatService()


@router.post("/sessions", response_model=CreateSessionResponse)
async def create_session(request: CreateSessionRequest):
    """Create a new chat session."""
    try:
        session = await chat_service.create_session(
            tenant_id=request.tenant_id,
            user_id=request.user_id,
            metadata=request.metadata,
        )

        return CreateSessionResponse(
            session_id=session.session_id,
            tenant_id=session.tenant_id,
            created_at=session.created_at.isoformat(),
        )
    except Exception as e:
        logger.error(f"Error creating session: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/messages", response_model=ChatResponse)
async def send_message(request: SendMessageRequest):
    """Send a message to the chat and get a response."""
    try:
        response = await chat_service.send_message(
            session_id=request.session_id,
            message=request.message,
            tenant_id=request.tenant_id,
            user_id=request.user_id,
            metadata=request.metadata,
        )

        return response
    except Exception as e:
        logger.error(f"Error sending message: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sessions/{session_id}")
async def get_session(session_id: str):
    """Get a chat session with its history."""
    try:
        session = await chat_service.get_session(session_id)

        if not session:
            raise HTTPException(status_code=404, detail="Session not found")

        return {
            "session_id": session.session_id,
            "tenant_id": session.tenant_id,
            "user_id": session.user_id,
            "message_count": len(session.messages),
            "messages": [
                {
                    "role": msg.role.value,
                    "content": msg.content,
                    "timestamp": msg.timestamp.isoformat(),
                }
                for msg in session.messages
            ],
            "has_active_flow": session.flow_context is not None,
            "created_at": session.created_at.isoformat(),
            "updated_at": session.updated_at.isoformat(),
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting session: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/flows/start", response_model=ChatResponse)
async def start_flow(request: StartFlowRequest):
    """Start a conversational flow."""
    try:
        response = await chat_service.start_flow(
            session_id=request.session_id,
            flow_id=request.flow_id,
            steps=request.steps,
        )

        return response
    except Exception as e:
        logger.error(f"Error starting flow: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check():
    """Health check for chat service."""
    return {
        "status": "healthy",
        "service": "ai_chat",
        "active_sessions": len(chat_service.sessions),
    }

