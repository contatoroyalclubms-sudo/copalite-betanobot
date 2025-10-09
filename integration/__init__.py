"""
Integration Module - Bridge between OCR and existing analysis system
Connects automated collection to betano_analyzer without modifications
"""

__version__ = "1.0.0"

from .bridge import AutomationBridge

__all__ = ['AutomationBridge']
