"""
Pipeline Module - Event Orchestration and Data Flow
Manages OCR → Analysis → Signals pipeline
"""

__version__ = "1.0.0"

from .live_pipeline import LivePipeline
from .event_queue import EventQueue
from .watchdog import Watchdog

__all__ = ['LivePipeline', 'EventQueue', 'Watchdog']
