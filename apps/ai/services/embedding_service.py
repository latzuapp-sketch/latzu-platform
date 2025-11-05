"""
Embedding Service - Generate vector embeddings using Vertex AI.

Provides text embedding generation for semantic search and RAG.
Uses Google's textembedding-gecko model via Vertex AI.
"""

from typing import List, Optional
from functools import lru_cache
import hashlib
from shared.logging import get_logger

logger = get_logger(__name__)

# Try to import Vertex AI embedding model
_EMBEDDINGS_AVAILABLE = False
try:
    from langchain_google_vertexai import VertexAIEmbeddings
    _EMBEDDINGS_AVAILABLE = True
except ImportError:
    logger.warning("VertexAIEmbeddings not available. Install langchain-google-vertexai.")


class EmbeddingService:
    """
    Service for generating text embeddings using Vertex AI.

    Features:
    - Batch embedding generation
    - Single text embedding
    - Caching for common queries
    - Error handling and retries

    Usage:
        service = EmbeddingService()
        embedding = await service.generate_embedding("some text")
        embeddings = await service.generate_embeddings(["text1", "text2"])
    """

    def __init__(
        self,
        model_name: str = "textembedding-gecko@003",
        cache_size: int = 1000
    ):
        """
        Initialize embedding service.

        Args:
            model_name: Vertex AI embedding model to use
            cache_size: Size of LRU cache for embeddings
        """
        if not _EMBEDDINGS_AVAILABLE:
            raise RuntimeError(
                "Vertex AI embeddings not available. Install with: "
                "pip install langchain-google-vertexai"
            )

        try:
            self.embeddings = VertexAIEmbeddings(
                model_name=model_name
            )
            self.model_name = model_name
            self.cache_size = cache_size

            logger.info(f"✅ Embedding Service initialized: {model_name}")
            logger.debug(f"   Cache size: {cache_size}")

        except Exception as e:
            logger.error(f"Failed to initialize Embedding Service: {e}")
            raise RuntimeError(f"Failed to initialize embeddings: {e}") from e

    async def generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for single text.

        Args:
            text: Text to embed

        Returns:
            List of floats representing the embedding vector

        Example:
            embedding = await service.generate_embedding("Hello world")
            # Returns: [0.123, -0.456, ...]  (768 dimensions)
        """
        try:
            # Check cache first
            cached = self._get_from_cache(text)
            if cached is not None:
                logger.debug(f"Cache hit for text: {text[:50]}...")
                return cached

            logger.debug(f"Generating embedding for text: {text[:100]}...")

            # Generate embedding
            embedding = await self.embeddings.aembed_query(text)

            # Cache result
            self._add_to_cache(text, embedding)

            logger.debug(f"✓ Generated embedding: {len(embedding)} dimensions")

            return embedding

        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            logger.error(f"Text was: {text[:200]}...")
            raise

    async def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for multiple texts (batch).

        Args:
            texts: List of texts to embed

        Returns:
            List of embedding vectors

        Example:
            embeddings = await service.generate_embeddings([
                "Text 1",
                "Text 2",
                "Text 3"
            ])
            # Returns: [[...], [...], [...]]
        """
        try:
            logger.debug(f"Generating embeddings for {len(texts)} texts...")

            # Check cache for each text
            results = []
            uncached_indices = []
            uncached_texts = []

            for i, text in enumerate(texts):
                cached = self._get_from_cache(text)
                if cached is not None:
                    results.append(cached)
                else:
                    results.append(None)  # Placeholder
                    uncached_indices.append(i)
                    uncached_texts.append(text)

            # Generate embeddings for uncached texts
            if uncached_texts:
                logger.debug(f"   {len(uncached_texts)} texts not in cache, generating...")
                new_embeddings = await self.embeddings.aembed_documents(uncached_texts)

                # Insert into results and cache
                for idx, embedding in zip(uncached_indices, new_embeddings):
                    results[idx] = embedding
                    self._add_to_cache(texts[idx], embedding)

            logger.debug(f"✓ Generated {len(results)} embeddings")

            return results

        except Exception as e:
            logger.error(f"Error generating batch embeddings: {e}")
            logger.error(f"Texts count: {len(texts)}")
            raise

    def _get_cache_key(self, text: str) -> str:
        """Generate cache key for text."""
        return hashlib.md5(text.encode()).hexdigest()

    def _get_from_cache(self, text: str) -> Optional[List[float]]:
        """
        Get embedding from cache.

        Returns None if not in cache.
        """
        # Using simple dict cache for now
        # In production, use Redis or similar
        cache_key = self._get_cache_key(text)
        return getattr(self, '_cache', {}).get(cache_key)

    def _add_to_cache(self, text: str, embedding: List[float]):
        """Add embedding to cache."""
        if not hasattr(self, '_cache'):
            self._cache = {}

        cache_key = self._get_cache_key(text)

        # Simple LRU: if cache full, remove oldest
        if len(self._cache) >= self.cache_size:
            # Remove first item (oldest)
            first_key = next(iter(self._cache))
            del self._cache[first_key]

        self._cache[cache_key] = embedding

    def clear_cache(self):
        """Clear the embedding cache."""
        if hasattr(self, '_cache'):
            self._cache.clear()
            logger.info("Embedding cache cleared")

    def get_cache_stats(self) -> dict:
        """Get cache statistics."""
        cache = getattr(self, '_cache', {})
        return {
            "cache_size": len(cache),
            "cache_max": self.cache_size,
            "cache_usage": len(cache) / self.cache_size if self.cache_size > 0 else 0,
        }

    def get_embedding_dimension(self) -> int:
        """
        Get dimension of embedding vectors.

        For textembedding-gecko@003, this is 768.
        """
        # Model-specific dimensions
        dimensions = {
            "textembedding-gecko@001": 768,
            "textembedding-gecko@002": 768,
            "textembedding-gecko@003": 768,
            "textembedding-gecko@latest": 768,
        }
        return dimensions.get(self.model_name, 768)


# Singleton instance
_embedding_service: Optional[EmbeddingService] = None


def get_embedding_service(
    model_name: str = "textembedding-gecko@003"
) -> EmbeddingService:
    """
    Get or create embedding service instance.

    Uses singleton pattern for efficiency.
    """
    global _embedding_service

    if _embedding_service is None:
        _embedding_service = EmbeddingService(model_name=model_name)

    return _embedding_service


def reset_embedding_service():
    """Reset singleton (useful for testing)."""
    global _embedding_service
    _embedding_service = None
    logger.debug("Reset embedding service singleton")


