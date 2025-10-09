"""
Automation Module - Browser Navigation and Anti-Detection
Automated login and navigation to Baccarat tables
"""

__version__ = "1.0.0"

from .betano_nav import BetanoNavigator
from .human_behavior import HumanBehavior

__all__ = ['BetanoNavigator', 'HumanBehavior']
