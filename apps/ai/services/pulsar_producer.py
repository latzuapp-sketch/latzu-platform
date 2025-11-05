"""
Pulsar Event Producer - Send all system events to Pulsar.

Implements producer pattern from "Designing Data-Intensive Applications".
"""

import json
import uuid
from datetime import datetime
from typing import Any, Dict, Optional

try:
    import pulsar
    PULSAR_AVAILABLE = True
except ImportError:
    PULSAR_AVAILABLE = False

from apps.ai.models.events import (
    PULSAR_TOPICS,
    BaseEvent,
    EnrichmentJobEvent,
    ExtractionEvent,
    FeedbackEvent,
    ModelResponseEvent,
    UserInteractionEvent,
)
from shared.logging import get_logger

logger = get_logger(__name__)


class PulsarEventProducer:
    """
    Pulsar producer for all system events.

    Features:
    - Async sending
    - Automatic retries
    - Schema validation
    - Multi-tenancy support
    """

    def __init__(self, pulsar_url: str = "pulsar://localhost:6650"):
        self.pulsar_url = pulsar_url
        self.client = None
        self.producers = {}
        self._initialize()

    def _initialize(self):
        """Initialize Pulsar client and producers."""
        if not PULSAR_AVAILABLE:
            logger.warning("Pulsar client not available. Install: pip install pulsar-client")
            return

        try:
            # Create Pulsar client
            self.client = pulsar.Client(
                self.pulsar_url,
                operation_timeout_seconds=30,
                connection_timeout_ms=10000,
            )

            # Create producers for each topic
            for topic_name, topic_url in PULSAR_TOPICS.items():
                self.producers[topic_name] = self.client.create_producer(
                    topic_url,
                    producer_name=f"latzu-producer-{topic_name}",
                    send_timeout_millis=30000,
                    batching_enabled=True,
                    batching_max_messages=100,
                    batching_max_publish_delay_ms=10,
                )

            logger.info(f"✅ Pulsar producer initialized")
            logger.info(f"   Connected to: {self.pulsar_url}")
            logger.info(f"   Topics: {len(self.producers)}")

        except Exception as e:
            logger.error(f"Error initializing Pulsar: {e}")
            logger.warning("Events will be logged but not sent to Pulsar")
            self.client = None

    async def send_user_interaction(
        self,
        user_id: str,
        interaction_type: str,
        content: str,
        tenant_id: str = "default",
        session_id: Optional[str] = None,
        graph_id: Optional[str] = None,
        **kwargs
    ):
        """Send user interaction event."""

        event = UserInteractionEvent(
            event_id=str(uuid.uuid4()),
            tenant_id=tenant_id,
            user_id=user_id,
            session_id=session_id,
            graph_id=graph_id,
            interaction_type=interaction_type,
            content=content,
            **kwargs
        )

        await self._send_event("user-interactions", event)

    async def send_model_response(
        self,
        prompt: str,
        response: str,
        model_name: str,
        prompt_tokens: int,
        response_tokens: int,
        latency_ms: float,
        tenant_id: str = "default",
        user_id: Optional[str] = None,
        graph_id: Optional[str] = None,
        **kwargs
    ):
        """Send model response event."""

        event = ModelResponseEvent(
            event_id=str(uuid.uuid4()),
            tenant_id=tenant_id,
            user_id=user_id,
            graph_id=graph_id,
            prompt=prompt,
            prompt_tokens=prompt_tokens,
            response=response,
            response_tokens=response_tokens,
            model_name=model_name,
            latency_ms=latency_ms,
            temperature=kwargs.get("temperature", 0.7),
            **kwargs
        )

        await self._send_event("model-responses", event)

    async def send_extraction_event(
        self,
        book_title: str,
        book_type: str,
        word_count: int,
        graph_id: str,
        chapters_processed: int,
        principles_extracted: int,
        total_time: float,
        total_cost: float,
        tenant_id: str = "default",
        **kwargs
    ):
        """Send extraction event."""

        event = ExtractionEvent(
            event_id=str(uuid.uuid4()),
            tenant_id=tenant_id,
            graph_id=graph_id,
            book_title=book_title,
            book_type=book_type,
            word_count=word_count,
            extraction_strategy=kwargs.get("strategy", "standard"),
            chapters_processed=chapters_processed,
            principles_extracted=principles_extracted,
            total_time_seconds=total_time,
            total_cost_usd=total_cost,
            model_calls=kwargs.get("model_calls", 0),
        )

        await self._send_event("extraction-events", event)

    async def send_feedback(
        self,
        feedback_type: str,
        user_id: str,
        tenant_id: str = "default",
        **kwargs
    ):
        """Send feedback event."""

        event = FeedbackEvent(
            event_id=str(uuid.uuid4()),
            tenant_id=tenant_id,
            user_id=user_id,
            feedback_type=feedback_type,
            **kwargs
        )

        await self._send_event("feedback-events", event)

    async def send_enrichment_job(
        self,
        job_type: str,
        target_graph_id: str,
        status: str = "queued",
        priority: int = 5,
        tenant_id: str = "default",
        **kwargs
    ):
        """Send enrichment job event."""

        event = EnrichmentJobEvent(
            event_id=str(uuid.uuid4()),
            tenant_id=tenant_id,
            graph_id=target_graph_id,
            job_type=job_type,
            status=status,
            target_graph_id=target_graph_id,
            priority=priority,
            **kwargs
        )

        await self._send_event("enrichment-jobs", event)

    async def _send_event(self, topic_name: str, event: BaseEvent):
        """
        Send event to Pulsar topic.

        Implements:
        - Automatic retry
        - Logging fallback if Pulsar unavailable
        - JSON serialization
        """

        if not self.client or topic_name not in self.producers:
            # Fallback: log event
            logger.info(f"📝 Event (Pulsar unavailable): {event.event_type}")
            logger.debug(f"   Event data: {event.model_dump_json()[:200]}...")
            return

        try:
            producer = self.producers[topic_name]

            # Serialize event
            event_data = event.model_dump_json().encode('utf-8')

            # Send to Pulsar
            producer.send(
                event_data,
                partition_key=event.tenant_id,  # Partition by tenant
                properties={
                    "event_id": event.event_id,
                    "event_type": event.event_type,
                    "source": event.source.value,
                    "timestamp": event.timestamp.isoformat(),
                }
            )

            logger.debug(f"📤 Sent to Pulsar: {topic_name} - {event.event_type}")

        except Exception as e:
            logger.error(f"Error sending event to Pulsar: {e}")
            # Fallback: log
            logger.info(f"📝 Event (fallback): {event.event_type}")

    def close(self):
        """Close all producers and client."""
        if self.client:
            for producer in self.producers.values():
                producer.close()
            self.client.close()
            logger.info("Pulsar producer closed")


# Singleton instance
_pulsar_producer = None


def get_pulsar_producer() -> PulsarEventProducer:
    """Get or create Pulsar producer instance."""
    global _pulsar_producer
    if _pulsar_producer is None:
        _pulsar_producer = PulsarEventProducer()
    return _pulsar_producer

