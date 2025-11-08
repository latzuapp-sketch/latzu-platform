"""Interactive chat service with flow management."""

import uuid
from datetime import datetime
from typing import Any, Optional

from apps.ai.models.chat import (
    ChatMessage,
    ChatResponse,
    ChatSession,
    FlowContext,
    FlowStep,
    FlowStepType,
    MessageRole,
)
from apps.ai.services.ai_provider import get_ai_provider
from apps.ai.services.mcp_service import MCPService
from core.db.connection import get_db
from shared.logging import get_logger

logger = get_logger(__name__)


class ChatService:
    """Service for managing interactive chat sessions and flows."""

    def __init__(self):
        self.db = get_db()
        self.mcp_service = MCPService()
        self.ai_provider = get_ai_provider()
        self.sessions: dict[str, ChatSession] = {}  # In-memory cache

    async def create_session(
        self, tenant_id: str, user_id: Optional[str] = None, metadata: Optional[dict] = None
    ) -> ChatSession:
        """Create a new chat session."""
        session_id = str(uuid.uuid4())

        session = ChatSession(
            session_id=session_id,
            tenant_id=tenant_id,
            user_id=user_id,
            metadata=metadata or {},
        )

        # Store in memory
        self.sessions[session_id] = session

        # Persist to Neo4j
        await self._persist_session(session)

        logger.info(f"Created chat session: {session_id}")
        return session

    async def _persist_session(self, session: ChatSession):
        """Persist session to Neo4j."""
        import json

        query = """
        MERGE (t:Tenant {tenant_id: $tenant_id})
        CREATE (s:ChatSession {
            session_id: $session_id,
            tenant_id: $tenant_id,
            user_id: $user_id,
            created_at: datetime($created_at),
            updated_at: datetime($updated_at),
            metadata: $metadata
        })
        MERGE (t)-[:HAS_SESSION]->(s)
        """

        params = {
            "session_id": session.session_id,
            "tenant_id": session.tenant_id,
            "user_id": session.user_id,
            "created_at": session.created_at.isoformat(),
            "updated_at": session.updated_at.isoformat(),
            "metadata": json.dumps(session.metadata),  # JSON serialize for Neo4j
        }

        await self.db.execute_query(query, params)

    async def get_session(self, session_id: str) -> Optional[ChatSession]:
        """Get a chat session."""
        # Check memory first
        if session_id in self.sessions:
            return self.sessions[session_id]

        # Load from Neo4j
        query = """
        MATCH (s:ChatSession {session_id: $session_id})
        OPTIONAL MATCH (s)-[:HAS_MESSAGE]->(m:ChatMessage)
        RETURN s, collect(m) as messages
        ORDER BY m.timestamp
        """

        result = await self.db.execute_query(query, {"session_id": session_id})

        if not result:
            return None

        import json

        session_data = result[0]["s"]
        messages_data = result[0]["messages"]

        # Deserialize metadata from JSON string
        metadata = session_data.get("metadata", "{}")
        if isinstance(metadata, str):
            try:
                metadata = json.loads(metadata)
            except json.JSONDecodeError:
                metadata = {}
        elif metadata is None:
            metadata = {}

        # Reconstruct session
        session = ChatSession(
            session_id=session_data["session_id"],
            tenant_id=session_data["tenant_id"],
            user_id=session_data.get("user_id"),
            created_at=session_data["created_at"],
            updated_at=session_data["updated_at"],
            metadata=metadata,
        )

        # Add messages
        for msg_data in messages_data:
            if msg_data:
                message = ChatMessage(
                    role=MessageRole(msg_data["role"]),
                    content=msg_data["content"],
                    timestamp=msg_data["timestamp"],
                    metadata=msg_data.get("metadata", {}),
                )
                session.messages.append(message)

        self.sessions[session_id] = session
        return session

    async def send_message(
        self,
        session_id: str,
        message: str,
        tenant_id: str,
        user_id: Optional[str] = None,
        metadata: Optional[dict] = None,
    ) -> ChatResponse:
        """
        Send a message and get a response.

        Handles flow management automatically.
        """
        session = await self.get_session(session_id)
        if not session:
            return ChatResponse(
                message="Session not found. Please start a new conversation.",
                session_id=session_id,
                metadata={"error": "session_not_found"},
            )

        # Add user message
        session.add_message(MessageRole.USER, message, metadata=metadata or {})

        # Check if we're in a flow
        if session.flow_context:
            return await self._handle_flow_message(session, message)

        # Regular chat (no flow)
        return await self._handle_regular_message(session, message)

    async def _handle_regular_message(
        self, session: ChatSession, message: str
    ) -> ChatResponse:
        """Handle regular chat message (no flow)."""
        # Here you'd integrate with your AI model (OpenAI, Claude, etc.)
        # For now, a simple response

        response_text = await self._generate_ai_response(session, message)

        # Add assistant message
        session.add_message(MessageRole.ASSISTANT, response_text)

        # Persist messages
        await self._persist_messages(session)

        return ChatResponse(
            message=response_text,
            session_id=session.session_id,
            requires_input=False,
        )

    async def _handle_flow_message(self, session: ChatSession, message: str) -> ChatResponse:
        """Handle message within a flow context."""
        flow = session.flow_context

        if not flow:
            return await self._handle_regular_message(session, message)

        # Get current step
        current_step = next((s for s in flow.steps if s.step_id == flow.current_step), None)

        if not current_step:
            return ChatResponse(
                message="Flow error. Starting over.",
                session_id=session.session_id,
            )

        # Validate input if needed
        if current_step.validation_rules:
            is_valid, error_msg = await self._validate_step_input(
                message, current_step.validation_rules
            )
            if not is_valid:
                return ChatResponse(
                    message=f"Invalid input: {error_msg}\n\n{current_step.prompt}",
                    session_id=session.session_id,
                    requires_input=True,
                    flow_step=current_step,
                )

        # Store collected data
        flow.collected_data[current_step.step_id] = message

        # Move to next step
        next_step = await self._get_next_step(flow, current_step, message)

        if not next_step:
            # Flow complete
            flow.completed = True
            flow.completed_at = datetime.utcnow()

            # Execute flow completion
            result = await self._complete_flow(session, flow)

            session.add_message(
                MessageRole.ASSISTANT, f"Flow completed successfully! Result: {result}"
            )

            return ChatResponse(
                message=f"Flow completed successfully! Result: {result}",
                session_id=session.session_id,
                requires_input=False,
                metadata={"flow_result": result},
            )

        # Update flow context
        flow.current_step = next_step.step_id

        # Ask next question
        session.add_message(MessageRole.ASSISTANT, next_step.prompt)

        await self._persist_messages(session)

        return ChatResponse(
            message=next_step.prompt,
            session_id=session.session_id,
            requires_input=True,
            flow_step=next_step,
        )

    async def start_flow(
        self, session_id: str, flow_id: str, steps: list[FlowStep]
    ) -> ChatResponse:
        """Start a conversational flow."""
        session = await self.get_session(session_id)
        if not session:
            return ChatResponse(
                message="Session not found.",
                session_id=session_id,
                metadata={"error": "session_not_found"},
            )

        # Create flow context
        flow_context = FlowContext(
            flow_id=flow_id,
            current_step=steps[0].step_id,
            steps=steps,
        )

        session.flow_context = flow_context

        # Start with first step
        first_step = steps[0]
        session.add_message(MessageRole.ASSISTANT, first_step.prompt)

        await self._persist_messages(session)

        return ChatResponse(
            message=first_step.prompt,
            session_id=session_id,
            requires_input=True,
            flow_step=first_step,
        )

    async def _validate_step_input(
        self, input_value: str, validation_rules: dict[str, Any]
    ) -> tuple[bool, Optional[str]]:
        """Validate user input against rules."""
        # Simple validation - extend as needed
        if "min_length" in validation_rules:
            if len(input_value) < validation_rules["min_length"]:
                return False, f"Input too short (min: {validation_rules['min_length']})"

        if "max_length" in validation_rules:
            if len(input_value) > validation_rules["max_length"]:
                return False, f"Input too long (max: {validation_rules['max_length']})"

        if "pattern" in validation_rules:
            import re

            if not re.match(validation_rules["pattern"], input_value):
                return False, "Input doesn't match required pattern"

        if "type" in validation_rules:
            expected_type = validation_rules["type"]
            if expected_type == "number":
                try:
                    float(input_value)
                except ValueError:
                    return False, "Please enter a valid number"

        return True, None

    async def _get_next_step(
        self, flow: FlowContext, current_step: FlowStep, user_input: str
    ) -> Optional[FlowStep]:
        """Determine next step in flow (supports conditional branching)."""
        # Check conditions
        if current_step.conditions:
            # Evaluate conditions to determine next step
            # This is a simple implementation - extend for complex logic
            for condition_value, next_step_id in current_step.conditions.items():
                if condition_value.lower() in user_input.lower():
                    return next((s for s in flow.steps if s.step_id == next_step_id), None)

        # No conditions or no match - use default next_step
        if current_step.next_step:
            return next((s for s in flow.steps if s.step_id == current_step.next_step), None)

        return None

    async def _complete_flow(self, session: ChatSession, flow: FlowContext) -> Any:
        """Execute actions when flow is complete."""
        logger.info(f"Completing flow {flow.flow_id} with data: {flow.collected_data}")

        # Save to Neo4j based on flow type
        if flow.flow_id == "user_profile_collection":
            result = await self._save_user_profile(session, flow.collected_data)
        else:
            # Generic entity creation
            result = await self._save_generic_entity(flow.flow_id, flow.collected_data)

        return result

    async def _save_user_profile(self, session: ChatSession, profile_data: dict) -> dict:
        """Save user profile to Neo4j."""
        try:
            query = """
            MERGE (u:User {user_id: $user_id})
            SET u.name = $name,
                u.occupation = $occupation,
                u.interests = $interests,
                u.goals = $goals,
                u.experience = $experience,
                u.updated_at = datetime($timestamp),
                u.session_id = $session_id
            WITH u
            MERGE (t:Tenant {tenant_id: $tenant_id})
            MERGE (t)-[:HAS_USER]->(u)
            RETURN u
            """

            params = {
                "user_id": session.user_id or f"user_{session.session_id}",
                "tenant_id": session.tenant_id,
                "session_id": session.session_id,
                "name": profile_data.get("name", "Usuario"),
                "occupation": profile_data.get("occupation", "N/A"),
                "interests": profile_data.get("interests", "N/A"),
                "goals": profile_data.get("goals", "N/A"),
                "experience": profile_data.get("experience", "N/A"),
                "timestamp": datetime.utcnow().isoformat(),
            }

            result = await self.db.execute_query(query, params)

            # Update session context with profile
            session.context["user_profile"] = profile_data

            logger.info(f"✅ User profile saved to Neo4j: {params['name']}")

            return {
                "status": "success",
                "message": "Perfil guardado en Neo4j exitosamente",
                "user_id": params["user_id"],
                "data": profile_data,
                "timestamp": params["timestamp"],
            }

        except Exception as e:
            logger.error(f"Error saving user profile to Neo4j: {e}")
            return {
                "status": "error",
                "message": f"Error guardando perfil: {str(e)}",
                "data": profile_data,
            }

    async def _save_generic_entity(self, entity_type: str, entity_data: dict) -> dict:
        """Save generic entity to Neo4j."""
        try:
            query = """
            CREATE (e:Entity {
                entity_id: $entity_id,
                entity_type: $entity_type,
                created_at: datetime($timestamp)
            })
            SET e += $properties
            RETURN e
            """

            entity_id = f"{entity_type}_{datetime.utcnow().timestamp()}"

            params = {
                "entity_id": entity_id,
                "entity_type": entity_type,
                "timestamp": datetime.utcnow().isoformat(),
                "properties": entity_data,
            }

            result = await self.db.execute_query(query, params)

            logger.info(f"✅ Entity saved to Neo4j: {entity_type}")

            return {
                "status": "success",
                "message": f"Entidad {entity_type} guardada en Neo4j",
                "entity_id": entity_id,
                "data": entity_data,
            }

        except Exception as e:
            logger.error(f"Error saving entity to Neo4j: {e}")
            return {
                "status": "error",
                "message": f"Error guardando entidad: {str(e)}",
            }

    async def _generate_ai_response(self, session: ChatSession, message: str) -> str:
        """
        Generate AI response using Vertex AI or demo mode.
        """
        # Build context from session
        context = {
            "user_profile": session.context.get("user_profile", {}),
            "chat_history": [
                f"{msg.role.value}: {msg.content}"
                for msg in session.messages[-10:]
            ]
        }

        # Generate response using AI provider
        response = await self.ai_provider.generate_response(
            prompt=message,
            context=context
        )

        return response

    async def _persist_messages(self, session: ChatSession):
        """Persist messages to Neo4j."""
        for message in session.messages[-2:]:  # Only persist last 2 messages (new ones)
            query = """
            MATCH (s:ChatSession {session_id: $session_id})
            CREATE (m:ChatMessage {
                message_id: $message_id,
                role: $role,
                content: $content,
                timestamp: datetime($timestamp),
                metadata: $metadata
            })
            MERGE (s)-[:HAS_MESSAGE]->(m)
            """

            params = {
                "session_id": session.session_id,
                "message_id": str(uuid.uuid4()),
                "role": message.role.value,
                "content": message.content,
                "timestamp": message.timestamp.isoformat(),
                "metadata": message.metadata,
            }

            await self.db.execute_query(query, params)

        # Update session timestamp
        update_query = """
        MATCH (s:ChatSession {session_id: $session_id})
        SET s.updated_at = datetime($updated_at)
        """

        await self.db.execute_query(
            update_query,
            {
                "session_id": session.session_id,
                "updated_at": session.updated_at.isoformat(),
            },
        )

