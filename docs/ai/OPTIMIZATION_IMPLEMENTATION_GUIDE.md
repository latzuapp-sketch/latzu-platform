# 🚀 Latzu AI System - Optimization Implementation Guide

**Priority-Based Implementation Roadmap**

---

## 📋 Quick Wins (1-2 Days)

### 1. Extract JSON Parsing Utility

**File**: `shared/utils/llm_helpers.py`

```python
"""LLM helper utilities for common operations."""

import json
import re
from typing import Any, Union


def parse_json_from_llm(
    response: str,
    expect_list: bool = False,
    expect_dict: bool = False
) -> Union[dict, list, None]:
    """
    Parse JSON from LLM response, handling markdown and mixed content.

    Args:
        response: Raw LLM response text
        expect_list: If True, only return if result is list
        expect_dict: If True, only return if result is dict

    Returns:
        Parsed JSON (dict or list) or None if parsing fails

    Examples:
        >>> parse_json_from_llm('```json\\n[{"a": 1}]\\n```')
        [{'a': 1}]

        >>> parse_json_from_llm('Here is JSON: {"key": "value"}')
        {'key': 'value'}
    """
    if not response or not response.strip():
        return None

    # Step 1: Remove markdown code blocks
    cleaned = re.sub(r'```json\n?', '', response)
    cleaned = re.sub(r'```\n?', '', cleaned)

    # Step 2: Try to extract JSON pattern
    if expect_list or not expect_dict:
        # Try to find array first
        json_match = re.search(r'\[.*\]', cleaned, re.DOTALL)
        if json_match:
            try:
                result = json.loads(json_match.group(0))
                if isinstance(result, list):
                    return result
            except json.JSONDecodeError:
                pass

    if expect_dict or not expect_list:
        # Try to find object
        json_match = re.search(r'\{.*\}', cleaned, re.DOTALL)
        if json_match:
            try:
                result = json.loads(json_match.group(0))
                if isinstance(result, dict):
                    return result
            except json.JSONDecodeError:
                pass

    # Step 3: Try parsing entire cleaned response
    try:
        result = json.loads(cleaned.strip())

        # Type check if requested
        if expect_list and not isinstance(result, list):
            return None
        if expect_dict and not isinstance(result, dict):
            return None

        return result
    except json.JSONDecodeError:
        return None


def clean_llm_text(text: str) -> str:
    """
    Clean common artifacts from LLM responses.

    Args:
        text: Raw LLM text

    Returns:
        Cleaned text
    """
    # Remove markdown code blocks
    text = re.sub(r'```[a-z]*\n?', '', text)

    # Remove common prefixes
    text = re.sub(r'^(Here is|Here\'s|JSON:)\s*', '', text, flags=re.IGNORECASE)

    # Strip whitespace
    return text.strip()


def build_prompt_with_context(
    base_prompt: str,
    context: dict = None,
    system_message: str = None
) -> str:
    """
    Build a prompt with context information.

    Args:
        base_prompt: The main prompt
        context: Dictionary of context info
        system_message: Optional system message

    Returns:
        Complete prompt string
    """
    parts = []

    if system_message:
        parts.append(system_message)

    if context:
        parts.append("\nCONTEXT:")
        for key, value in context.items():
            if isinstance(value, list):
                parts.append(f"{key}: {', '.join(map(str, value))}")
            else:
                parts.append(f"{key}: {value}")

    parts.append("\n" + base_prompt)

    return "\n".join(parts)
```

**Update these files**:
- `apps/ai/services/vertex_ai_client.py:171-188` → Use `parse_json_from_llm`
- `apps/ai/services/knowledge_extraction.py:249-271` → Use `parse_json_from_llm`
- All extractor files → Use shared utility

---

### 2. Singleton Decorator

**File**: `shared/utils/singleton.py`

```python
"""Singleton pattern decorator."""

from functools import wraps
from typing import Any, Callable, TypeVar


T = TypeVar('T')


def singleton(cls: type[T]) -> Callable[..., T]:
    """
    Decorator to make a class a singleton.

    Usage:
        @singleton
        class MyService:
            def __init__(self):
                self.data = "shared"

        service1 = MyService()  # Creates instance
        service2 = MyService()  # Returns same instance
        assert service1 is service2  # True
    """
    instances = {}

    @wraps(cls)
    def get_instance(*args, **kwargs) -> T:
        if cls not in instances:
            instances[cls] = cls(*args, **kwargs)
        return instances[cls]

    # Add reset method for testing
    def reset_instance():
        instances.pop(cls, None)

    get_instance.reset = reset_instance

    return get_instance


def singleton_with_key(key_func: Callable[..., Any]):
    """
    Singleton with custom key (for parameterized singletons).

    Usage:
        @singleton_with_key(lambda model: model)
        class AIClient:
            def __init__(self, model: str):
                self.model = model

        client1 = AIClient("gemini-2.0")
        client2 = AIClient("gemini-2.0")  # Same instance
        client3 = AIClient("gemini-1.5")  # Different instance
    """
    def decorator(cls):
        instances = {}

        @wraps(cls)
        def get_instance(*args, **kwargs):
            key = key_func(*args, **kwargs)
            if key not in instances:
                instances[key] = cls(*args, **kwargs)
            return instances[key]

        def reset_instance(key=None):
            if key is None:
                instances.clear()
            else:
                instances.pop(key, None)

        get_instance.reset = reset_instance

        return get_instance

    return decorator
```

**Example migration**:

**Before** (`apps/ai/services/vertex_ai_client.py`):
```python
_vertex_client = None

def get_vertex_client() -> VertexAIClient:
    global _vertex_client
    if _vertex_client is None:
        _vertex_client = VertexAIClient()
    return _vertex_client
```

**After**:
```python
from shared.utils.singleton import singleton

@singleton
class VertexAIClient:
    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        # ... existing init code

# Usage stays the same:
def get_vertex_client() -> VertexAIClient:
    return VertexAIClient()
```

---

### 3. Neo4j Query Builder

**File**: `shared/utils/neo4j_patterns.py`

```python
"""Common Neo4j query patterns and builders."""

from typing import Any, Optional


class Neo4jQuery:
    """Builder for common Neo4j query patterns."""

    @staticmethod
    def create_node_with_tenant(
        node_label: str,
        properties: dict[str, Any],
        tenant_id: str,
        relationship: str = "HAS"
    ) -> tuple[str, dict[str, Any]]:
        """
        Generate query to create node linked to tenant.

        Args:
            node_label: Label for the new node (e.g., "NarrativeGraph")
            properties: Properties for the node
            tenant_id: Tenant ID
            relationship: Relationship type from Tenant to node

        Returns:
            Tuple of (query_string, parameters_dict)

        Example:
            query, params = Neo4jQuery.create_node_with_tenant(
                "NarrativeGraph",
                {"graph_id": "abc", "title": "My Story"},
                "demo",
                "HAS_NARRATIVE_GRAPH"
            )
        """
        # Build property assignments
        prop_assignments = []
        for key in properties.keys():
            prop_assignments.append(f"n.{key} = ${key}")

        query = f"""
        MATCH (t:Tenant {{tenant_id: $tenant_id}})
        CREATE (n:{node_label})
        SET {', '.join(prop_assignments)}
        MERGE (t)-[:{relationship}]->(n)
        RETURN n
        """

        params = {**properties, "tenant_id": tenant_id}

        return query.strip(), params

    @staticmethod
    def merge_node_with_tenant(
        node_label: str,
        match_properties: dict[str, Any],
        set_properties: dict[str, Any],
        tenant_id: str,
        relationship: str = "HAS"
    ) -> tuple[str, dict[str, Any]]:
        """
        MERGE node (create if not exists) linked to tenant.

        Example:
            query, params = Neo4jQuery.merge_node_with_tenant(
                "Character",
                {"name": "raskolnikov", "graph_id": "abc"},
                {"role": "protagonist", "description": "..."},
                "demo",
                "HAS_CHARACTER"
            )
        """
        # Build match conditions
        match_conditions = []
        for key in match_properties.keys():
            match_conditions.append(f"n.{key} = $match_{key}")

        # Build set assignments
        set_assignments = []
        for key in set_properties.keys():
            set_assignments.append(f"n.{key} = $set_{key}")

        query = f"""
        MATCH (t:Tenant {{tenant_id: $tenant_id}})
        MERGE (n:{node_label} {{{', '.join(match_conditions)}}})
        ON CREATE SET {', '.join(set_assignments)}
        ON MATCH SET {', '.join(set_assignments)}
        MERGE (t)-[:{relationship}]->(n)
        RETURN n
        """

        params = {
            **{f"match_{k}": v for k, v in match_properties.items()},
            **{f"set_{k}": v for k, v in set_properties.items()},
            "tenant_id": tenant_id
        }

        return query.strip(), params

    @staticmethod
    def create_relationship(
        from_node_label: str,
        from_match: dict[str, Any],
        to_node_label: str,
        to_match: dict[str, Any],
        relationship_type: str,
        relationship_props: Optional[dict[str, Any]] = None
    ) -> tuple[str, dict[str, Any]]:
        """
        Create relationship between two nodes.

        Example:
            query, params = Neo4jQuery.create_relationship(
                "Character",
                {"name": "raskolnikov", "graph_id": "abc"},
                "Character",
                {"name": "sonya", "graph_id": "abc"},
                "LOVES",
                {"intensity": "deep", "since": "chapter_3"}
            )
        """
        # Build match conditions
        from_conditions = ' AND '.join([f"from.{k} = $from_{k}" for k in from_match.keys()])
        to_conditions = ' AND '.join([f"to.{k} = $to_{k}" for k in to_match.keys()])

        # Build relationship properties
        if relationship_props:
            prop_assignments = ', '.join([f"{k}: $rel_{k}" for k in relationship_props.keys()])
            rel_props_str = f" {{{prop_assignments}}}"
        else:
            rel_props_str = ""

        query = f"""
        MATCH (from:{from_node_label})
        WHERE {from_conditions}
        MATCH (to:{to_node_label})
        WHERE {to_conditions}
        CREATE (from)-[r:{relationship_type}{rel_props_str}]->(to)
        RETURN r
        """

        params = {
            **{f"from_{k}": v for k, v in from_match.items()},
            **{f"to_{k}": v for k, v in to_match.items()},
        }

        if relationship_props:
            params.update({f"rel_{k}": v for k, v in relationship_props.items()})

        return query.strip(), params
```

**Usage Example**:

**Before**:
```python
query = """
MATCH (t:Tenant {tenant_id: $tenant_id})
CREATE (n:NarrativeGraph {
    graph_id: $graph_id,
    title: $title,
    created_at: datetime($created_at)
})
MERGE (t)-[:HAS_NARRATIVE_GRAPH]->(n)
RETURN n
"""

await self.db.execute_query(query, {
    "tenant_id": tenant_id,
    "graph_id": self.graph_id,
    "title": title,
    "created_at": datetime.utcnow().isoformat(),
})
```

**After**:
```python
from shared.utils.neo4j_patterns import Neo4jQuery

query, params = Neo4jQuery.create_node_with_tenant(
    "NarrativeGraph",
    {
        "graph_id": self.graph_id,
        "title": title,
        "created_at": datetime.utcnow().isoformat(),
    },
    tenant_id,
    "HAS_NARRATIVE_GRAPH"
)

await self.db.execute_query(query, params)
```

---

## 🎯 High-Impact Optimizations (1 Week)

### 4. Add LLM Query Caching

**File**: `apps/ai/services/cypher_qa_service.py` (modifications)

```python
"""Cypher QA Service with caching."""

import hashlib
import json
from typing import Optional
from datetime import datetime, timedelta

# ... existing imports


class CypherQAService:
    """Service with LLM query caching."""

    def __init__(self, temperature: float = 0.2, enable_cache: bool = True):
        # ... existing init
        self.enable_cache = enable_cache
        self._cache = {}  # Simple in-memory cache
        self._cache_ttl = timedelta(hours=1)  # Cache for 1 hour
        self._cache_stats = {"hits": 0, "misses": 0}

    def _get_cache_key(
        self,
        question: str,
        graph_id: str,
        tenant_id: str,
        additional_params: Optional[dict] = None
    ) -> str:
        """Generate cache key for a query."""
        # Create deterministic key from inputs
        key_parts = [
            question.lower().strip(),
            graph_id,
            tenant_id,
            json.dumps(additional_params or {}, sort_keys=True)
        ]
        key_string = "|".join(key_parts)
        return hashlib.sha256(key_string.encode()).hexdigest()

    def _get_from_cache(self, cache_key: str) -> Optional[dict]:
        """Get result from cache if valid."""
        if not self.enable_cache:
            return None

        if cache_key not in self._cache:
            self._cache_stats["misses"] += 1
            return None

        entry = self._cache[cache_key]

        # Check TTL
        if datetime.utcnow() - entry["cached_at"] > self._cache_ttl:
            del self._cache[cache_key]
            self._cache_stats["misses"] += 1
            return None

        self._cache_stats["hits"] += 1
        logger.info(f"Cache HIT for question: {entry['result']['question'][:50]}...")
        return entry["result"]

    def _add_to_cache(self, cache_key: str, result: dict):
        """Add result to cache."""
        if not self.enable_cache:
            return

        self._cache[cache_key] = {
            "result": result,
            "cached_at": datetime.utcnow()
        }

        # Simple cache size limit (1000 entries)
        if len(self._cache) > 1000:
            # Remove oldest entry
            oldest_key = min(
                self._cache.keys(),
                key=lambda k: self._cache[k]["cached_at"]
            )
            del self._cache[oldest_key]

    async def query(
        self,
        question: str,
        graph_id: str,
        tenant_id: str,
        additional_params: Optional[dict] = None
    ) -> dict:
        """Answer a question using generated Cypher query (with caching)."""

        # Check cache first
        cache_key = self._get_cache_key(question, graph_id, tenant_id, additional_params)
        cached_result = self._get_from_cache(cache_key)

        if cached_result is not None:
            return cached_result

        # Cache miss - execute query as normal
        logger.info(f"Cache MISS - executing LLM query")

        try:
            # ... existing query execution code
            result = await self._execute_query(question, graph_id, tenant_id, additional_params)

            # Cache the result
            self._add_to_cache(cache_key, result)

            return result

        except Exception as e:
            # ... existing error handling
            pass

    def get_cache_stats(self) -> dict:
        """Get cache statistics."""
        total = self._cache_stats["hits"] + self._cache_stats["misses"]
        hit_rate = self._cache_stats["hits"] / total if total > 0 else 0

        return {
            "enabled": self.enable_cache,
            "size": len(self._cache),
            "hits": self._cache_stats["hits"],
            "misses": self._cache_stats["misses"],
            "hit_rate": f"{hit_rate:.1%}",
            "ttl_seconds": self._cache_ttl.total_seconds()
        }

    def clear_cache(self):
        """Clear the cache."""
        self._cache.clear()
        logger.info("Cypher QA cache cleared")
```

**Add endpoint to check cache stats**:

```python
# In apps/ai/routers/cypher_qa.py

@router.get("/cache/stats")
async def get_cache_stats():
    """Get cache statistics."""
    service = get_cypher_qa_service()
    return service.get_cache_stats()

@router.post("/cache/clear")
async def clear_cache():
    """Clear the cache."""
    service = get_cypher_qa_service()
    service.clear_cache()
    return {"status": "cache_cleared"}
```

**Expected Impact**:
- 30-50% reduction in LLM calls
- Save $$ on API costs
- Faster responses for repeated questions

---

### 5. Redis Integration (Production-Ready Caching)

**File**: `shared/utils/cache.py`

```python
"""Distributed caching with Redis."""

import json
import hashlib
from typing import Any, Optional
import redis.asyncio as redis
from shared.logging import get_logger
from shared.config import get_settings

logger = get_logger(__name__)


class CacheService:
    """Redis-based caching service."""

    def __init__(self):
        self.settings = get_settings()
        self.redis_url = getattr(self.settings, 'redis_url', 'redis://localhost:6379')
        self.client: Optional[redis.Redis] = None
        self._initialized = False

    async def _ensure_connected(self):
        """Ensure Redis connection is established."""
        if not self._initialized:
            try:
                self.client = await redis.from_url(
                    self.redis_url,
                    encoding="utf-8",
                    decode_responses=True
                )
                await self.client.ping()
                self._initialized = True
                logger.info(f"✅ Redis connected: {self.redis_url}")
            except Exception as e:
                logger.error(f"Failed to connect to Redis: {e}")
                self.client = None

    async def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache.

        Args:
            key: Cache key

        Returns:
            Cached value (deserialized) or None
        """
        await self._ensure_connected()

        if not self.client:
            return None

        try:
            value = await self.client.get(key)
            if value:
                return json.loads(value)
            return None
        except Exception as e:
            logger.error(f"Cache get error: {e}")
            return None

    async def set(
        self,
        key: str,
        value: Any,
        ttl_seconds: Optional[int] = 3600
    ) -> bool:
        """
        Set value in cache.

        Args:
            key: Cache key
            value: Value to cache (will be JSON serialized)
            ttl_seconds: Time to live in seconds (default 1 hour)

        Returns:
            True if successful, False otherwise
        """
        await self._ensure_connected()

        if not self.client:
            return False

        try:
            serialized = json.dumps(value)

            if ttl_seconds:
                await self.client.setex(key, ttl_seconds, serialized)
            else:
                await self.client.set(key, serialized)

            return True
        except Exception as e:
            logger.error(f"Cache set error: {e}")
            return False

    async def delete(self, key: str) -> bool:
        """Delete key from cache."""
        await self._ensure_connected()

        if not self.client:
            return False

        try:
            await self.client.delete(key)
            return True
        except Exception as e:
            logger.error(f"Cache delete error: {e}")
            return False

    async def clear_pattern(self, pattern: str) -> int:
        """
        Clear all keys matching pattern.

        Args:
            pattern: Redis key pattern (e.g., "cypher_qa:*")

        Returns:
            Number of keys deleted
        """
        await self._ensure_connected()

        if not self.client:
            return 0

        try:
            keys = []
            async for key in self.client.scan_iter(match=pattern):
                keys.append(key)

            if keys:
                await self.client.delete(*keys)
                logger.info(f"Cleared {len(keys)} keys matching {pattern}")
                return len(keys)

            return 0
        except Exception as e:
            logger.error(f"Cache clear pattern error: {e}")
            return 0

    @staticmethod
    def make_key(prefix: str, *args: Any) -> str:
        """
        Generate cache key from prefix and arguments.

        Example:
            key = CacheService.make_key("cypher_qa", graph_id, question)
            # Returns: "cypher_qa:abc123:hash_of_question"
        """
        parts = [prefix]
        for arg in args:
            if isinstance(arg, (dict, list)):
                # Hash complex objects
                arg_str = json.dumps(arg, sort_keys=True)
                arg_hash = hashlib.md5(arg_str.encode()).hexdigest()[:12]
                parts.append(arg_hash)
            else:
                parts.append(str(arg))

        return ":".join(parts)


# Singleton instance
_cache_service: Optional[CacheService] = None


def get_cache_service() -> CacheService:
    """Get or create cache service instance."""
    global _cache_service

    if _cache_service is None:
        _cache_service = CacheService()

    return _cache_service
```

**Update `.env`**:
```bash
REDIS_URL=redis://localhost:6379
```

**Update `shared/config/settings.py`**:
```python
class Settings(BaseSettings):
    # ... existing settings
    redis_url: str = "redis://localhost:6379"
```

**Usage in CypherQAService**:
```python
from shared.utils.cache import get_cache_service, CacheService

class CypherQAService:
    def __init__(self, temperature: float = 0.2):
        # ... existing init
        self.cache = get_cache_service()

    async def query(self, question, graph_id, tenant_id, additional_params=None):
        # Generate cache key
        cache_key = CacheService.make_key(
            "cypher_qa",
            graph_id,
            tenant_id,
            question.lower().strip()
        )

        # Try cache
        cached = await self.cache.get(cache_key)
        if cached:
            logger.info(f"Cache HIT: {question[:50]}")
            return cached

        # Execute query
        result = await self._execute_query(...)

        # Cache for 1 hour
        await self.cache.set(cache_key, result, ttl_seconds=3600)

        return result
```

---

### 6. Background Job Processing

**Install Celery**:
```bash
pip install celery[redis]
```

**File**: `apps/ai/tasks/celery_app.py`

```python
"""Celery application for background tasks."""

from celery import Celery
from shared.config import get_settings

settings = get_settings()

celery_app = Celery(
    'latzu_ai',
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=['apps.ai.tasks.extraction']
)

# Configuration
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=3600,  # 1 hour max
    task_soft_time_limit=3000,  # 50 minutes soft limit
)
```

**File**: `apps/ai/tasks/extraction.py`

```python
"""Background extraction tasks."""

from apps.ai.tasks.celery_app import celery_app
from apps.ai.services.knowledge_extraction import KnowledgeExtractionService
from shared.logging import get_logger

logger = get_logger(__name__)


@celery_app.task(bind=True, name='extract_knowledge')
def extract_knowledge_task(self, text: str, tenant_id: str, title: str):
    """
    Background task for knowledge extraction.

    Usage:
        from apps.ai.tasks.extraction import extract_knowledge_task
        task = extract_knowledge_task.delay(text, tenant_id, title)
        task_id = task.id
    """
    try:
        logger.info(f"Starting extraction: {title}")

        # Update task state
        self.update_state(
            state='PROCESSING',
            meta={'status': 'Analyzing document type...'}
        )

        # Run extraction
        service = KnowledgeExtractionService()

        # We need async context - use asyncio.run
        import asyncio
        result = asyncio.run(
            service.extract_from_text(text, tenant_id, title)
        )

        logger.info(f"✅ Extraction complete: {result.graph_id}")

        return {
            'status': 'completed',
            'graph_id': result.graph_id,
            'title': result.title,
            'num_nodes': getattr(result, 'num_nodes', 0),
            'num_edges': getattr(result, 'num_edges', 0)
        }

    except Exception as e:
        logger.error(f"Extraction failed: {e}")
        self.update_state(
            state='FAILURE',
            meta={'error': str(e)}
        )
        raise
```

**Update router** (`apps/ai/routers/knowledge_graph.py` - create if not exists):

```python
"""Knowledge Graph extraction endpoints."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from apps.ai.tasks.extraction import extract_knowledge_task

router = APIRouter(prefix="/ai/knowledge", tags=["Knowledge Graphs"])


class ExtractAsyncRequest(BaseModel):
    text: str
    tenant_id: str
    title: str


class ExtractAsyncResponse(BaseModel):
    task_id: str
    status: str
    message: str


@router.post("/extract-async", response_model=ExtractAsyncResponse)
async def extract_async(request: ExtractAsyncRequest):
    """
    Start background extraction task.

    Returns task_id which can be used to check status.
    """
    try:
        task = extract_knowledge_task.delay(
            request.text,
            request.tenant_id,
            request.title
        )

        return ExtractAsyncResponse(
            task_id=task.id,
            status="processing",
            message=f"Extraction started for: {request.title}"
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/task/{task_id}")
async def get_task_status(task_id: str):
    """Get status of extraction task."""
    from celery.result import AsyncResult

    task = AsyncResult(task_id, app=celery_app)

    if task.state == 'PENDING':
        response = {
            'state': task.state,
            'status': 'Task is waiting to start'
        }
    elif task.state == 'PROCESSING':
        response = {
            'state': task.state,
            'status': task.info.get('status', 'Processing...'),
            'progress': task.info.get('progress', 0)
        }
    elif task.state == 'SUCCESS':
        response = {
            'state': task.state,
            'result': task.result
        }
    elif task.state == 'FAILURE':
        response = {
            'state': task.state,
            'error': str(task.info)
        }
    else:
        response = {
            'state': task.state,
            'status': str(task.info)
        }

    return response
```

**Start Celery worker**:
```bash
celery -A apps.ai.tasks.celery_app worker --loglevel=info
```

---

## 📊 Monitoring & Metrics (3-4 Days)

### 7. Prometheus Metrics

**Install**:
```bash
pip install prometheus-client
```

**File**: `shared/monitoring/metrics.py`

```python
"""Prometheus metrics for Latzu AI."""

from prometheus_client import Counter, Histogram, Gauge, generate_latest
from functools import wraps
import time

# Define metrics
cypher_queries_total = Counter(
    'cypher_queries_total',
    'Total Cypher QA queries',
    ['tenant_id', 'graph_id', 'status']
)

cypher_query_duration = Histogram(
    'cypher_query_duration_seconds',
    'Cypher query duration',
    ['tenant_id']
)

llm_calls_total = Counter(
    'llm_calls_total',
    'Total LLM API calls',
    ['model', 'service', 'status']
)

llm_call_duration = Histogram(
    'llm_call_duration_seconds',
    'LLM call duration',
    ['model', 'service']
)

cache_operations_total = Counter(
    'cache_operations_total',
    'Cache operations',
    ['operation', 'status']
)

cache_size = Gauge(
    'cache_size_entries',
    'Current cache size',
    ['cache_name']
)

extraction_tasks_total = Counter(
    'extraction_tasks_total',
    'Knowledge extraction tasks',
    ['document_type', 'status']
)

extraction_duration = Histogram(
    'extraction_duration_seconds',
    'Extraction task duration',
    ['document_type']
)


def track_cypher_query(tenant_id: str, graph_id: str):
    """Decorator to track Cypher query metrics."""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            start_time = time.time()
            status = 'success'

            try:
                result = await func(*args, **kwargs)
                return result
            except Exception as e:
                status = 'error'
                raise
            finally:
                duration = time.time() - start_time
                cypher_queries_total.labels(
                    tenant_id=tenant_id,
                    graph_id=graph_id,
                    status=status
                ).inc()
                cypher_query_duration.labels(tenant_id=tenant_id).observe(duration)

        return wrapper
    return decorator
```

**Add metrics endpoint** (`apps/ai/routers/metrics.py`):

```python
"""Metrics endpoint."""

from fastapi import APIRouter, Response
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST

router = APIRouter(prefix="/metrics", tags=["Monitoring"])


@router.get("")
async def metrics():
    """Prometheus metrics endpoint."""
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )
```

**Usage in services**:

```python
from shared.monitoring.metrics import (
    cypher_queries_total,
    cypher_query_duration,
    track_cypher_query
)

class CypherQAService:
    async def query(self, question, graph_id, tenant_id, additional_params=None):
        # Manual metrics
        with cypher_query_duration.labels(tenant_id=tenant_id).time():
            try:
                result = await self._execute_query(...)
                cypher_queries_total.labels(
                    tenant_id=tenant_id,
                    graph_id=graph_id,
                    status='success'
                ).inc()
                return result
            except Exception as e:
                cypher_queries_total.labels(
                    tenant_id=tenant_id,
                    graph_id=graph_id,
                    status='error'
                ).inc()
                raise
```

---

## 🧪 Testing the Optimizations

### Test Cache Performance

```python
# test_cache_performance.py

import asyncio
import time
from apps.ai.services.cypher_qa_service import get_cypher_qa_service


async def test_cache():
    service = get_cypher_qa_service()

    question = "Who are the main characters?"
    graph_id = "test-graph"
    tenant_id = "demo"

    # First call (cache miss)
    start = time.time()
    result1 = await service.query(question, graph_id, tenant_id)
    duration1 = time.time() - start
    print(f"First call (cache miss): {duration1:.2f}s")

    # Second call (cache hit)
    start = time.time()
    result2 = await service.query(question, graph_id, tenant_id)
    duration2 = time.time() - start
    print(f"Second call (cache hit): {duration2:.2f}s")

    # Speedup
    speedup = duration1 / duration2
    print(f"Speedup: {speedup:.1f}x")

    # Cache stats
    stats = service.get_cache_stats()
    print(f"Cache stats: {stats}")


if __name__ == "__main__":
    asyncio.run(test_cache())
```

---

## 📈 Expected Results

### Performance Improvements

| Optimization | Expected Impact | Difficulty |
|--------------|----------------|------------|
| LLM Query Caching | 30-50% reduction in LLM calls | Easy |
| Redis Cache | 3x scalability | Medium |
| Background Jobs | Handle 10x larger docs | Medium |
| Query Builder | 20% code reduction | Easy |
| Singleton Decorator | Cleaner code | Easy |
| Prometheus Metrics | Production observability | Medium |

### Cost Savings

**Baseline** (without caching):
- 1000 Cypher QA queries/day
- $0.002 per query (LLM cost)
- **Cost: $60/month**

**With Caching** (40% hit rate):
- 600 LLM calls (400 cached)
- **Cost: $36/month**
- **Savings: $24/month (40%)**

### Response Times

| Operation | Before | After Cache | Improvement |
|-----------|--------|-------------|-------------|
| Cypher QA (cached) | 2.5s | 0.05s | **50x faster** |
| Extraction (background) | Blocking | Non-blocking | **UX improvement** |
| Chat with context | 1.8s | 1.8s | No change |

---

## 🚀 Deployment Checklist

- [ ] Install Redis: `docker run -d -p 6379:6379 redis:alpine`
- [ ] Update `.env` with `REDIS_URL`
- [ ] Test Redis connection
- [ ] Deploy cache utilities
- [ ] Update services to use cache
- [ ] Deploy Celery workers
- [ ] Test background tasks
- [ ] Add Prometheus metrics
- [ ] Configure monitoring dashboard (Grafana)
- [ ] Load test with caching
- [ ] Monitor cache hit rates
- [ ] Tune cache TTLs based on usage

---

This implementation guide provides concrete, production-ready code for all major optimizations. Start with Quick Wins, then implement high-impact optimizations based on your deployment scale and needs.

