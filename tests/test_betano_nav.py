"""
Tests for Betano Navigator
"""
import pytest
from automation.betano_nav import BetanoNavigator
from automation.human_behavior import HumanBehavior


class TestHumanBehavior:
    """Test human behavior simulation"""

    def test_random_delay(self):
        """Test random delay generation"""
        delay = HumanBehavior.random_delay(0.1, 0.2)
        assert 0.1 <= delay <= 0.2

    def test_typing_delay(self):
        """Test typing delay"""
        delay = HumanBehavior.typing_delay()
        assert 0.05 <= delay <= 0.25

    def test_user_agent(self):
        """Test user agent generation"""
        ua = HumanBehavior.random_user_agent()
        assert isinstance(ua, str)
        assert len(ua) > 0

    def test_viewport(self):
        """Test viewport generation"""
        viewport = HumanBehavior.random_viewport()
        assert isinstance(viewport, tuple)
        assert len(viewport) == 2
        assert viewport[0] > 0
        assert viewport[1] > 0

    def test_geolocation(self):
        """Test Brazilian geolocation"""
        geo = HumanBehavior.get_geolocation()
        assert 'latitude' in geo
        assert 'longitude' in geo
        assert 'accuracy' in geo

        # Check if coordinates are in Brazil range
        assert -35 < geo['latitude'] < 5
        assert -75 < geo['longitude'] < -30

    def test_bezier_curve(self):
        """Test Bézier curve generation"""
        start = (0, 0)
        end = (100, 100)
        points = HumanBehavior.bezier_curve(start, end, steps=10)

        assert len(points) == 11  # steps + 1
        assert points[0] == start
        assert points[-1] == end


class TestBetanoNavigator:
    """Test Betano Navigator (mocked)"""

    def test_initialization(self):
        """Test navigator initialization"""
        nav = BetanoNavigator(headless=True, timeout=10)

        assert nav.headless == True
        assert nav.timeout == 10
        assert nav.driver is None
        assert nav.is_logged_in == False

    def test_is_alive_no_driver(self):
        """Test is_alive with no driver"""
        nav = BetanoNavigator()
        assert nav.is_alive() == False


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
