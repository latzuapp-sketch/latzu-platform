"""
Pulsar Functions for stream processing.

Real-time processing of event streams:
- Categorization
- Feedback extraction
- Knowledge gap detection
- Pattern recognition
"""

import json
from datetime import datetime
from typing import Any, Dict

try:
    import pulsar
    PULSAR_AVAILABLE = True
except ImportError:
    PULSAR_AVAILABLE = False

from apps.ai.models.events import PULSAR_TOPICS
from apps.ai.services.vertex_ai_client import get_vertex_client
from core.db.connection import get_db
from shared.logging import get_logger

logger = get_logger(__name__)


class PulsarStreamProcessor:
    """
    Stream processor for Pulsar events.

    Implements stream processing patterns from DDIA:
    - Stateless transformations
    - Stateful aggregations
    - Join streams
    - Windowed operations
    """

    def __init__(self, pulsar_url: str = "pulsar://localhost:6650"):
        self.pulsar_url = pulsar_url
        self.client = None
        self.consumers = {}
        self.vertex_client = get_vertex_client()
        self.db = get_db()

    def start_consumers(self):
        """Start all Pulsar consumers."""

        if not PULSAR_AVAILABLE:
            logger.error("Pulsar not available")
            return

        self.client = pulsar.Client(self.pulsar_url)

        # Consumer 1: Categorization
        self.consumers['categorization'] = self.client.subscribe(
            PULSAR_TOPICS['user-interactions'],
            subscription_name='categorization-sub',
            consumer_type=pulsar.ConsumerType.Shared
        )

        # Consumer 2: Feedback extraction
        self.consumers['feedback'] = self.client.subscribe(
            [PULSAR_TOPICS['user-interactions'], PULSAR_TOPICS['model-responses']],
            subscription_name='feedback-extraction-sub',
            consumer_type=pulsar.ConsumerType.Shared
        )

        # Consumer 3: Knowledge gap detection
        self.consumers['gaps'] = self.client.subscribe(
            PULSAR_TOPICS['model-responses'],
            subscription_name='gap-detection-sub',
            consumer_type=pulsar.ConsumerType.Shared
        )

        logger.info("✅ Pulsar consumers started")

    async def process_categorization(self):
        """Process user interactions for categorization."""

        consumer = self.consumers.get('categorization')
        if not consumer:
            return

        while True:
            try:
                msg = consumer.receive(timeout_millis=5000)

                # Parse event
                event_data = json.loads(msg.data().decode('utf-8'))

                # Categorize with ML/LLM
                categorized = await self._categorize_interaction(event_data)

                # Send to categorized topic
                await self._send_to_topic('categorized-events', categorized)

                # Acknowledge
                consumer.acknowledge(msg)

            except Exception as e:
                logger.error(f"Error in categorization: {e}")

    async def _categorize_interaction(self, event: Dict) -> Dict:
        """
        Categorize interaction using AI.

        Determines:
        - Intent (question, feedback, exploration)
        - Sentiment (positive, negative, neutral)
        - Complexity (simple, moderate, complex)
        - Topic relevance
        """

        content = event.get('content', '')

        # Use cheap model for categorization
        prompt = f"""Categorize this user interaction:

User message: "{content}"

Determine:
1. Intent: question/feedback/exploration/navigation
2. Sentiment: positive/neutral/negative
3. Complexity: simple/moderate/complex
4. Topic: main topic of interest

Return JSON: {{"intent": "...", "sentiment": "...", "complexity": "...", "topic": "..."}}

JSON:"""

        try:
            if self.vertex_client.is_available():
                categorization = await self.vertex_client.generate_json(
                    prompt,
                    model="gemini-2.0-flash-lite-001",
                    temperature=0.1
                )
            else:
                # Fallback heuristic
                categorization = self._heuristic_categorization(content)

            # Add to event
            event['categorization'] = categorization
            event['categorized_at'] = datetime.utcnow().isoformat()

            return event

        except Exception as e:
            logger.error(f"Error categorizing: {e}")
            return event

    def _heuristic_categorization(self, content: str) -> Dict:
        """Fallback heuristic categorization."""
        content_lower = content.lower()

        # Detect intent
        if '?' in content or 'por qué' in content_lower or 'cómo' in content_lower:
            intent = 'question'
        elif 'gracias' in content_lower or 'helpful' in content_lower:
            intent = 'feedback'
        else:
            intent = 'exploration'

        # Detect sentiment
        positive_words = ['gracias', 'excelente', 'bueno', 'perfecto']
        negative_words = ['mal', 'error', 'confuso', 'no entiendo']

        if any(word in content_lower for word in positive_words):
            sentiment = 'positive'
        elif any(word in content_lower for word in negative_words):
            sentiment = 'negative'
        else:
            sentiment = 'neutral'

        return {
            'intent': intent,
            'sentiment': sentiment,
            'complexity': 'moderate',
            'topic': 'unknown'
        }

    async def extract_feedback_signals(self, events: list[Dict]) -> Dict:
        """
        Extract implicit feedback from sequence of events.

        Patterns:
        - User asked followup → previous answer incomplete
        - User left quickly → answer not helpful
        - User explored concept more → answer sparked interest
        - User corrected AI → answer was wrong
        """

        signals = {
            'implicit_positive': [],
            'implicit_negative': [],
            'patterns': []
        }

        # Analyze sequence
        for i, event in enumerate(events):
            if i > 0:
                prev = events[i-1]

                # Pattern: Quick followup question
                time_diff = (event['timestamp'] - prev['timestamp']).seconds
                if time_diff < 30 and event.get('interaction_type') == 'question_asked':
                    signals['implicit_negative'].append({
                        'signal': 'quick_followup',
                        'interpretation': 'Previous answer incomplete',
                        'target_response': prev.get('response_id')
                    })

                # Pattern: User said "gracias"
                if 'gracias' in event.get('content', '').lower():
                    signals['implicit_positive'].append({
                        'signal': 'gratitude_expressed',
                        'interpretation': 'Answer was helpful',
                        'target_response': prev.get('response_id')
                    })

        return signals

    async def detect_knowledge_gap(self, response_event: Dict) -> Optional[Dict]:
        """
        Detect if a knowledge gap exists based on model response.

        Indicators:
        - Response is vague/generic
        - No graph context used
        - Low confidence
        - User asked clarification
        """

        gaps = []

        # Check if graph context was used
        if not response_event.get('used_graph_context'):
            gaps.append({
                'type': 'missing_connection',
                'severity': 7,
                'description': 'AI did not use graph context for answer'
            })

        # Check response quality
        response_text = response_event.get('response', '')
        if len(response_text) < 50:
            gaps.append({
                'type': 'insufficient_detail',
                'severity': 5,
                'description': 'Response too short/vague'
            })

        # Check if generic response
        generic_phrases = ['lo siento', 'no estoy seguro', 'no tengo suficiente']
        if any(phrase in response_text.lower() for phrase in generic_phrases):
            gaps.append({
                'type': 'knowledge_missing',
                'severity': 8,
                'description': 'AI admitted knowledge gap'
            })

        if gaps:
            return {
                'graph_id': response_event.get('graph_id'),
                'query': response_event.get('prompt'),
                'gaps': gaps,
                'detected_at': datetime.utcnow().isoformat()
            }

        return None

    async def _send_to_topic(self, topic_name: str, data: Dict):
        """Send processed data to topic."""
        if topic_name not in self.producers:
            logger.warning(f"Producer for {topic_name} not found")
            return

        try:
            producer = self.producers[topic_name]
            producer.send(json.dumps(data).encode('utf-8'))
        except Exception as e:
            logger.error(f"Error sending to {topic_name}: {e}")


# Singleton
_stream_processor = None


def get_stream_processor() -> PulsarStreamProcessor:
    """Get or create stream processor."""
    global _stream_processor
    if _stream_processor is None:
        _stream_processor = PulsarStreamProcessor()
    return _stream_processor

