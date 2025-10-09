"""
Human Behavior Simulation - Anti-Detection
Simulates human-like interactions to avoid bot detection
"""
import random
import time
import math
from typing import Tuple
import logging

logger = logging.getLogger(__name__)


class HumanBehavior:
    """
    Simulates human behavior patterns for browser automation
    """

    @staticmethod
    def random_delay(min_seconds: float = 0.5, max_seconds: float = 2.0) -> float:
        """
        Random delay between actions

        Args:
            min_seconds: Minimum delay
            max_seconds: Maximum delay

        Returns:
            Delay in seconds
        """
        delay = random.uniform(min_seconds, max_seconds)
        time.sleep(delay)
        return delay

    @staticmethod
    def typing_delay() -> float:
        """
        Delay between keystrokes (human-like typing)

        Returns:
            Delay in seconds
        """
        # Humans type between 40-80 WPM (words per minute)
        # Average 5 chars per word = 200-400 CPM
        # = 3.3-6.7 chars per second
        # = 0.15-0.30 seconds per char
        delay = random.uniform(0.08, 0.20)
        time.sleep(delay)
        return delay

    @staticmethod
    def mouse_movement_delay() -> float:
        """Delay for mouse movements"""
        delay = random.uniform(0.05, 0.15)
        time.sleep(delay)
        return delay

    @staticmethod
    def bezier_curve(start: Tuple[int, int], end: Tuple[int, int], steps: int = 20) -> list:
        """
        Generate Bézier curve points for natural mouse movement

        Args:
            start: (x, y) start position
            end: (x, y) end position
            steps: Number of points in curve

        Returns:
            List of (x, y) tuples
        """
        # Control points for curve
        x1, y1 = start
        x4, y4 = end

        # Random control points for natural curve
        x2 = x1 + random.randint(-100, 100)
        y2 = y1 + random.randint(-100, 100)
        x3 = x4 + random.randint(-100, 100)
        y3 = y4 + random.randint(-100, 100)

        points = []
        for i in range(steps + 1):
            t = i / steps

            # Cubic Bézier formula
            x = (
                (1 - t) ** 3 * x1 +
                3 * (1 - t) ** 2 * t * x2 +
                3 * (1 - t) * t ** 2 * x3 +
                t ** 3 * x4
            )
            y = (
                (1 - t) ** 3 * y1 +
                3 * (1 - t) ** 2 * t * y2 +
                3 * (1 - t) * t ** 2 * y3 +
                t ** 3 * y4
            )

            points.append((int(x), int(y)))

        return points

    @staticmethod
    def random_scroll() -> int:
        """
        Random scroll amount (pixels)

        Returns:
            Scroll delta in pixels
        """
        # Humans typically scroll 100-500 pixels
        return random.randint(100, 500) * random.choice([-1, 1])

    @staticmethod
    def reading_pause(text_length: int) -> float:
        """
        Pause time based on text length (simulating reading)

        Args:
            text_length: Number of characters to "read"

        Returns:
            Pause in seconds
        """
        # Average reading speed: 200-300 words per minute
        # = ~1000-1500 characters per minute
        # = ~17-25 characters per second
        chars_per_second = random.uniform(17, 25)
        pause = text_length / chars_per_second
        pause = max(0.5, min(pause, 5.0))  # Clamp between 0.5-5s
        time.sleep(pause)
        return pause

    @staticmethod
    def random_user_agent() -> str:
        """
        Get random Brazilian user agent

        Returns:
            User agent string
        """
        agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:131.0) Gecko/20100101 Firefox/131.0',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15'
        ]
        return random.choice(agents)

    @staticmethod
    def random_viewport() -> Tuple[int, int]:
        """
        Get random viewport size

        Returns:
            (width, height) tuple
        """
        viewports = [
            (1920, 1080),
            (1680, 1050),
            (1600, 900),
            (1440, 900),
            (1366, 768),
            (2560, 1440)
        ]
        return random.choice(viewports)

    @staticmethod
    def jitter(value: float, variation: float = 0.1) -> float:
        """
        Add jitter to a value

        Args:
            value: Base value
            variation: Variation percentage (0.1 = 10%)

        Returns:
            Jittered value
        """
        delta = value * variation
        return value + random.uniform(-delta, delta)

    @staticmethod
    def should_make_mistake() -> bool:
        """
        Randomly decide if should make a "human mistake"
        (e.g., typo, wrong click)

        Returns:
            True if should make mistake (5% chance)
        """
        return random.random() < 0.05

    @staticmethod
    def get_timezone() -> str:
        """Get Brazilian timezone"""
        return random.choice([
            'America/Sao_Paulo',
            'America/Fortaleza',
            'America/Manaus',
            'America/Belem'
        ])

    @staticmethod
    def get_locale() -> str:
        """Get Brazilian locale"""
        return 'pt-BR'

    @staticmethod
    def get_geolocation() -> dict:
        """
        Get random Brazilian geolocation

        Returns:
            Dict with latitude, longitude, accuracy
        """
        # Major Brazilian cities
        cities = [
            {'name': 'São Paulo', 'lat': -23.5505, 'lon': -46.6333},
            {'name': 'Rio de Janeiro', 'lat': -22.9068, 'lon': -43.1729},
            {'name': 'Brasília', 'lat': -15.7939, 'lon': -47.8828},
            {'name': 'Salvador', 'lat': -12.9714, 'lon': -38.5014},
            {'name': 'Belo Horizonte', 'lat': -19.9167, 'lon': -43.9345}
        ]

        city = random.choice(cities)

        # Add small random offset for variation
        return {
            'latitude': city['lat'] + random.uniform(-0.1, 0.1),
            'longitude': city['lon'] + random.uniform(-0.1, 0.1),
            'accuracy': random.randint(20, 100)
        }
