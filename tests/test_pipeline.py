"""
Tests for Pipeline components
"""
import pytest
import asyncio
from pipeline.event_queue import EventQueue, RoundResult
from pipeline.watchdog import Watchdog


class TestEventQueue:
    """Test event queue"""

    @pytest.mark.asyncio
    async def test_put_get(self):
        """Test putting and getting events"""
        queue = EventQueue()

        event = RoundResult(result='P', timestamp=1234567890.0)
        await queue.put(event)

        assert queue.qsize() == 1

        retrieved = await queue.get()
        assert retrieved.result == 'P'
        assert queue.qsize() == 0

    @pytest.mark.asyncio
    async def test_stats(self):
        """Test statistics tracking"""
        queue = EventQueue()

        await queue.put(RoundResult(result='P', timestamp=1.0))
        await queue.put(RoundResult(result='B', timestamp=2.0))
        await queue.put(RoundResult(result='P', timestamp=3.0))

        stats = queue.get_stats()

        assert stats['total_events'] == 3
        assert stats['by_result']['P'] == 2
        assert stats['by_result']['B'] == 1

    def test_to_dict(self):
        """Test RoundResult to dict conversion"""
        event = RoundResult(
            result='P',
            timestamp=1234567890.0,
            round_id=42,
            confidence=0.95
        )

        d = event.to_dict()

        assert d['result'] == 'P'
        assert d['round_id'] == 42
        assert d['confidence'] == 0.95


class TestWatchdog:
    """Test watchdog"""

    def test_initialization(self):
        """Test watchdog initialization"""
        watchdog = Watchdog(check_interval=10, failure_threshold=3)

        assert watchdog.check_interval == 10
        assert watchdog.failure_threshold == 3
        assert watchdog.is_running == False
        assert watchdog.failure_count == 0

    def test_report_success(self):
        """Test reporting success"""
        watchdog = Watchdog()
        watchdog.failure_count = 5

        watchdog.report_success()

        assert watchdog.failure_count == 4

    def test_report_failure(self):
        """Test reporting failure"""
        watchdog = Watchdog()

        watchdog.report_failure()

        assert watchdog.failure_count == 1


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
