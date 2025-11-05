"""
Gemini AI Client - Reusable wrapper for Google Gen AI SDK.

Cliente simplificado que solo necesita API key.
No requiere Google Cloud Project ni configuraciones complejas.
"""

import os
from typing import Any, Optional

try:
    from google import genai
    from google.genai.types import GenerateContentConfig
    GENAI_AVAILABLE = True
except ImportError:
    GENAI_AVAILABLE = False

from shared.config import get_settings
from shared.logging import get_logger

logger = get_logger(__name__)


class VertexAIClient:
    """
    Cliente reutilizable para Gemini AI - SOLO NECESITA API KEY.

    Uso Simple:
        client = VertexAIClient()
        response = await client.generate(prompt="Hello AI!")
        print(response)
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
    ):
        """
        Inicializar cliente de Gemini AI.

        Args:
            api_key: API key de Gemini (obtén en https://makersuite.google.com/app/apikey)
            model: Modelo a usar (default: gemini-2.0-flash-001)
        """
        self.settings = get_settings()
        self.client = None
        self.model_name = model or "gemini-2.0-flash-001"

        # Get API key from multiple sources (prioriza GEMINI_API_KEY)
        self.api_key = (
            api_key or
            os.getenv("GEMINI_API_KEY") or
            getattr(self.settings, 'gemini_api_key', None) or
            os.getenv("VERTEX_AI_API_KEY") or
            self.settings.vertex_ai_api_key or
            self.settings.ai_api_key or
            os.getenv("AI_API_KEY")
        )

        self._initialize()

    def _initialize(self):
        """Initialize Gemini client - SOLO CON API KEY."""
        if not GENAI_AVAILABLE:
            logger.error("Google Gen AI SDK not installed. Install with: pip install google-genai")
            return

        if not self.api_key:
            logger.warning("No API key configured for Gemini")
            logger.info("Set GEMINI_API_KEY or VERTEX_AI_API_KEY in .env file")
            return

        try:
            # Initialize client - MODO SIMPLE con solo API key
            self.client = genai.Client(api_key=self.api_key)

            logger.info(f"✅ Gemini AI client initialized")
            logger.info(f"   Model: {self.model_name}")
            logger.info(f"   API Key: ***{self.api_key[-8:]}")

        except Exception as e:
            logger.error(f"Error initializing Gemini client: {e}")
            logger.error(f"   Check your API key is valid")
            self.client = None

    async def generate(
        self,
        prompt: str,
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        """
        Generar respuesta usando Vertex AI.

        Args:
            prompt: Texto del prompt
            model: Modelo a usar (override default)
            temperature: Temperatura (0-1)
            max_tokens: Máximo de tokens
            **kwargs: Otros parámetros para el modelo

        Returns:
            Texto de la respuesta
        """
        if not self.client:
            raise ValueError("Vertex AI client not initialized. Check API key configuration.")

        try:
            # Configure generation
            config = GenerateContentConfig(
                temperature=temperature or self.settings.ai_temperature,
                max_output_tokens=max_tokens or self.settings.ai_max_tokens,
                **kwargs
            )

            # Generate content
            response = self.client.models.generate_content(
                model=model or self.model_name,
                contents=prompt,
                config=config,
            )

            # Extract text from response
            if hasattr(response, 'text'):
                return response.text
            elif hasattr(response, 'candidates') and response.candidates:
                return response.candidates[0].content.parts[0].text
            else:
                logger.error("Unexpected response format from Vertex AI")
                return ""

        except Exception as e:
            logger.error(f"Error generating content with Vertex AI: {e}")
            raise

    async def generate_json(
        self,
        prompt: str,
        model: Optional[str] = None,
        temperature: float = 0.2,
        **kwargs
    ) -> Any:
        """
        Generar respuesta en formato JSON.

        Útil para extracción de conocimiento estructurado.

        Args:
            prompt: Prompt que pide JSON como respuesta
            model: Modelo a usar
            temperature: Temperatura (más bajo = más determinista)

        Returns:
            Objeto Python parseado del JSON
        """
        response_text = await self.generate(
            prompt=prompt,
            model=model,
            temperature=temperature,
            **kwargs
        )

        # Parse JSON from response
        import json
        import re

        # Remove markdown code blocks
        response_text = re.sub(r'```json\n?', '', response_text)
        response_text = re.sub(r'```\n?', '', response_text)

        # Try to find JSON
        json_match = re.search(r'\{.*\}|\[.*\]', response_text, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group(0))
            except json.JSONDecodeError:
                pass

        # Try parsing whole response
        try:
            return json.loads(response_text.strip())
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON from response: {e}")
            logger.debug(f"Response was: {response_text[:500]}")
            raise ValueError(f"LLM did not return valid JSON: {response_text[:200]}")

    def is_available(self) -> bool:
        """Check if Vertex AI client is available and configured."""
        return self.client is not None


# Singleton instance
_vertex_client = None


def get_vertex_client() -> VertexAIClient:
    """Get or create Vertex AI client instance."""
    global _vertex_client
    if _vertex_client is None:
        _vertex_client = VertexAIClient()
    return _vertex_client


# Convenience functions for reusability

async def generate_text(
    prompt: str,
    temperature: float = 0.7,
    max_tokens: int = 2000,
) -> str:
    """
    Función de conveniencia para generar texto.

    Uso:
        response = await generate_text("Hello AI!")
    """
    client = get_vertex_client()
    return await client.generate(prompt, temperature=temperature, max_tokens=max_tokens)


async def generate_json_response(
    prompt: str,
    temperature: float = 0.2,
) -> Any:
    """
    Función de conveniencia para generar respuestas JSON.

    Uso:
        data = await generate_json_response("Extract entities as JSON: ...")
    """
    client = get_vertex_client()
    return await client.generate_json(prompt, temperature=temperature)


async def extract_knowledge(text: str) -> list[dict]:
    """
    Función de conveniencia para extraer triples SPO.

    Uso:
        triples = await extract_knowledge("Steve Jobs founded Apple...")
        # Returns: [{"subject": "steve jobs", "predicate": "founded", "object": "apple"}]
    """
    prompt = f"""Extract Subject-Predicate-Object relationships from this text.
Return ONLY a JSON array of objects with "subject", "predicate", and "object" fields.

TEXT:
{text}

JSON:"""

    client = get_vertex_client()
    try:
        result = await client.generate_json(prompt)
        if isinstance(result, list):
            return result
        return []
    except Exception as e:
        logger.error(f"Error extracting knowledge: {e}")
        return []

