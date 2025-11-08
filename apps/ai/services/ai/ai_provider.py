"""AI Provider Integration - Vertex AI / Gemini."""

import re
from typing import Any

# Import the new Vertex AI client
from apps.ai.services.vertex_ai_client import get_vertex_client
from shared.config import get_settings
from shared.logging import get_logger

logger = get_logger(__name__)

# LangChain integration (optional, for advanced features)
_LANGCHAIN_AVAILABLE = False
try:
    from apps.ai.services.langchain_integration import get_langchain_llm

    _LANGCHAIN_AVAILABLE = True
except ImportError:
    logger.warning("LangChain not available. Text-to-Cypher and advanced features disabled.")


class AIProvider:
    """Provider for AI model interactions using Vertex AI."""

    def __init__(self):
        self.settings = get_settings()
        self.vertex_client = get_vertex_client()
        self.model = None  # Legacy compatibility
        self._initialize()

    def _initialize(self):
        """Initialize AI model based on configuration."""
        if self.vertex_client.is_available():
            logger.info("✅ AI Provider initialized with Vertex AI")
            self.model = True  # Flag that we have a model
        else:
            logger.warning("⚠️  Vertex AI not configured. Using demo responses.")
            logger.info("To use Vertex AI, set VERTEX_AI_API_KEY in .env file")
            self.model = None

    async def generate_response(
        self,
        prompt: str,
        context: dict[str, Any] | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> str:
        """Generate a response from the AI model."""

        # If no model configured, use demo responses
        if not self.model or not self.vertex_client.is_available():
            logger.warning("No AI model configured, using demo responses")
            return self._get_demo_response(prompt, context)

        try:
            # Build full prompt with context (only if context provided for chat)
            if context:
                full_prompt = self._build_prompt(prompt, context)
            else:
                # For knowledge extraction, use prompt as-is
                full_prompt = prompt

            # Use the new Vertex AI client
            response_text = await self.vertex_client.generate(
                prompt=full_prompt,
                temperature=temperature or self.settings.ai_temperature,
                max_tokens=max_tokens or self.settings.ai_max_tokens,
            )

            return response_text

        except Exception as e:
            logger.error(f"Error generating AI response: {e}")
            logger.debug(f"Prompt was: {prompt[:200]}...")
            return self._get_demo_response(prompt, context)

    def _build_prompt(self, prompt: str, context: dict[str, Any] | None = None) -> str:
        """Build full prompt with context."""
        parts = []

        # System context
        parts.append("Eres un asistente de IA útil y amigable.")

        # User context if available
        if context:
            if "user_profile" in context:
                profile = context["user_profile"]
                parts.append("\nConoces al usuario:")
                if "name" in profile:
                    parts.append(f"- Nombre: {profile['name']}")
                if "occupation" in profile:
                    parts.append(f"- Ocupación: {profile['occupation']}")
                if "interests" in profile:
                    parts.append(f"- Intereses: {profile['interests']}")
                if "goals" in profile:
                    parts.append(f"- Objetivos: {profile['goals']}")

            if "chat_history" in context:
                parts.append("\nHistorial reciente:")
                for msg in context["chat_history"][-5:]:  # Last 5 messages
                    parts.append(f"- {msg}")

        # User message
        parts.append(f"\nUsuario: {prompt}")
        parts.append("\nResponde de manera natural y útil:")

        return "\n".join(parts)

    def _get_demo_response(self, prompt: str, context: dict[str, Any] | None = None) -> str:
        """Get demo response when AI is not available."""

        # Check if this is a knowledge extraction request
        if "extract knowledge" in prompt.lower() or "subject-predicate-object" in prompt.lower():
            return self._get_demo_extraction_response(prompt)

        # Check for user profile in context
        user_name = "Usuario"
        if context and "user_profile" in context:
            user_name = context["user_profile"].get("name", "Usuario")

        message_lower = prompt.lower()

        # Contextual responses for chat
        if "help" in message_lower or "ayuda" in message_lower:
            return f"{user_name}, puedo ayudarte con:\n- Crear y gestionar entidades\n- Ejecutar flujos de trabajo\n- Responder preguntas sobre tus datos\n- Procesos multi-paso personalizados"

        if "create" in message_lower or "crear" in message_lower:
            return f"Claro {user_name}, puedo ayudarte a crear algo. ¿Qué tipo de entidad te gustaría crear? Te guiaré paso a paso."

        if "hello" in message_lower or "hola" in message_lower:
            return f"¡Hola {user_name}! ¿En qué puedo ayudarte hoy?"

        if "thanks" in message_lower or "gracias" in message_lower:
            return f"¡De nada {user_name}! Estoy aquí para ayudarte siempre que lo necesites."

        # Default response with context
        if context and "user_profile" in context:
            interests = context["user_profile"].get("interests", "")
            if interests:
                return f"Entiendo {user_name}. Dado tu interés en {interests}, puedo ayudarte con soluciones específicas. ¿Qué necesitas?"

        return f"Recibí tu mensaje, {user_name}. En producción usaría IA avanzada para procesar esto mejor. ¿Cómo puedo asistirte?"

    def _get_demo_extraction_response(self, prompt: str) -> str:
        """Get demo response for knowledge extraction."""
        # Extract simple triples from the text in the prompt
        # Look for the TEXT section
        text_match = re.search(r"TEXT:.*?```\n(.*?)```", prompt, re.DOTALL)
        if not text_match:
            text_match = re.search(r"TEXT:\n(.*?)\n\n", prompt, re.DOTALL)

        if not text_match:
            return "[]"

        text = text_match.group(1)

        # Simple extraction based on common patterns
        triples = []

        # Pattern: X invented/created/developed Y
        patterns = [
            (
                r"(\w+(?:\s+\w+)?)\s+(?:invented|created|developed|designed|built|founded)\s+(?:the\s+)?(\w+(?:\s+\w+)?)",
                "created",
            ),
            (
                r"(\w+(?:\s+\w+)?)\s+(?:proposed|introduced|presented)\s+(?:the\s+)?(\w+(?:\s+\w+)?)",
                "proposed",
            ),
            (
                r"(\w+(?:\s+\w+)?)\s+(?:worked|researched|studied)\s+(?:on\s+)?(?:the\s+)?(\w+(?:\s+\w+)?)",
                "worked on",
            ),
            (r"(\w+(?:\s+\w+)?)\s+is\s+(?:a|an|the)\s+(\w+(?:\s+\w+)?)", "is"),
        ]

        for pattern, predicate in patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                subject = match.group(1).lower().strip()
                obj = match.group(2).lower().strip()
                if subject and obj and subject != obj:
                    triples.append({"subject": subject, "predicate": predicate, "object": obj})

        # If no triples found, create some basic ones
        if not triples:
            # Try to find names and nouns
            words = text.split()
            if len(words) > 5:
                triples = [
                    {
                        "subject": words[0].lower(),
                        "predicate": "mentioned in",
                        "object": "document",
                    },
                    {"subject": "document", "predicate": "contains", "object": "information"},
                ]

        import json

        return json.dumps(triples[:20])

    def get_langchain_compatible(self, temperature: float = 0.3):
        """
        Get LangChain-compatible LLM instance.

        This allows using LangChain pre-built chains (like GraphCypherQAChain)
        while maintaining our Vertex AI integration.

        Args:
            temperature: LLM temperature

        Returns:
            LangChain VertexAI instance

        Raises:
            RuntimeError: If LangChain not available or Vertex AI not configured
        """
        if not _LANGCHAIN_AVAILABLE:
            raise RuntimeError(
                "LangChain not available. Install with: "
                "pip install langchain langchain-google-vertexai langchain-neo4j"
            )

        try:
            return get_langchain_llm(temperature=temperature)
        except Exception as e:
            logger.error(f"Failed to get LangChain LLM: {e}")
            raise

    def is_langchain_available(self) -> bool:
        """Check if LangChain integration is available."""
        return _LANGCHAIN_AVAILABLE


# Singleton instance
_ai_provider = None


def get_ai_provider() -> AIProvider:
    """Get or create AI provider instance."""
    global _ai_provider
    if _ai_provider is None:
        _ai_provider = AIProvider()
    return _ai_provider
