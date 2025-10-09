"""
Event Queue - Thread-safe queue for round results
"""
import asyncio
from typing import Dict, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


@dataclass
class RoundResult:
    """Single round result event"""
    result: str  # 'P', 'B', or 'T'
    timestamp: float
    round_id: Optional[int] = None
    confidence: float = 1.0
    source: str = 'ocr'
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            'result': self.result,
            'timestamp': self.timestamp,
            'round_id': self.round_id,
            'confidence': self.confidence,
            'source': self.source,
            'metadata': self.metadata,
            'datetime': datetime.fromtimestamp(self.timestamp).isoformat()
        }


class EventQueue:
    """
    Thread-safe event queue for round results
    """

    def __init__(self, maxsize: int = 1000):
        """
        Args:
            maxsize: Maximum queue size
        """
        self.queue: asyncio.Queue = asyncio.Queue(maxsize=maxsize)
        self.stats = {
            'total_events': 0,
            'by_result': {'P': 0, 'B': 0, 'T': 0},
            'by_source': {}
        }

    async def put(self, event: RoundResult):
        """
        Add event to queue

        Args:
            event: RoundResult to add
        """
        try:
            await self.queue.put(event)

            # Update stats
            self.stats['total_events'] += 1
            self.stats['by_result'][event.result] = self.stats['by_result'].get(event.result, 0) + 1
            self.stats['by_source'][event.source] = self.stats['by_source'].get(event.source, 0) + 1

            logger.debug(f"Event queued: {event.result} (queue size: {self.queue.qsize()})")

        except asyncio.QueueFull:
            logger.error("Event queue is full! Dropping event.")

    async def get(self) -> RoundResult:
        """
        Get next event from queue (blocks if empty)

        Returns:
            RoundResult
        """
        return await self.queue.get()

    async def get_nowait(self) -> Optional[RoundResult]:
        """
        Get next event without blocking

        Returns:
            RoundResult or None if empty
        """
        try:
            return self.queue.get_nowait()
        except asyncio.QueueEmpty:
            return None

    def qsize(self) -> int:
        """Get current queue size"""
        return self.queue.qsize()

    def empty(self) -> bool:
        """Check if queue is empty"""
        return self.queue.empty()

    def get_stats(self) -> dict:
        """Get queue statistics"""
        return {
            **self.stats,
            'queue_size': self.qsize()
        }
