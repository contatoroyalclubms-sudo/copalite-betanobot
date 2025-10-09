"""
Collector Module - OCR and Screen Capture
Automatic detection of Baccarat results from screen
"""

__version__ = "1.0.0"

from .ocr_stream import OCRStream
from .preprocessor import ImagePreprocessor

__all__ = ['OCRStream', 'ImagePreprocessor']
