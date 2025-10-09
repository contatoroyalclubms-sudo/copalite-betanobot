"""
Tests for OCR Stream
"""
import pytest
import numpy as np
import cv2
from collector.ocr_stream import OCRStream
from collector.preprocessor import ImagePreprocessor


class TestImagePreprocessor:
    """Test image preprocessing"""

    def test_process(self):
        """Test full preprocessing pipeline"""
        # Create synthetic image
        img = np.zeros((100, 200, 3), dtype=np.uint8)
        cv2.putText(img, "PLAYER", (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

        preprocessor = ImagePreprocessor()
        result = preprocessor.process(img)

        assert result is not None
        assert len(result.shape) == 2  # Grayscale
        assert result.shape[0] > 0
        assert result.shape[1] > 0

    def test_color_detection_player(self):
        """Test color detection for Player (blue)"""
        # Create blue image
        img = np.zeros((100, 100, 3), dtype=np.uint8)
        img[:, :] = [255, 0, 0]  # BGR: Blue

        preprocessor = ImagePreprocessor()
        result = preprocessor.detect_color(img)

        assert result == 'P'

    def test_color_detection_banker(self):
        """Test color detection for Banker (red)"""
        # Create red image
        img = np.zeros((100, 100, 3), dtype=np.uint8)
        img[:, :] = [0, 0, 255]  # BGR: Red

        preprocessor = ImagePreprocessor()
        result = preprocessor.detect_color(img)

        assert result == 'B'

    def test_color_detection_tie(self):
        """Test color detection for Tie (green)"""
        # Create green image
        img = np.zeros((100, 100, 3), dtype=np.uint8)
        img[:, :] = [0, 255, 0]  # BGR: Green

        preprocessor = ImagePreprocessor()
        result = preprocessor.detect_color(img)

        assert result == 'T'


class TestOCRStream:
    """Test OCR stream"""

    def test_initialization(self):
        """Test OCR stream initialization"""
        stream = OCRStream(
            roi=(100, 200, 360, 120),
            fps=2.0
        )

        assert stream.roi == (100, 200, 360, 120)
        assert stream.interval == 0.5
        assert stream.is_running == False

    def test_stats_tracking(self):
        """Test statistics tracking"""
        stream = OCRStream(roi=(0, 0, 100, 100), fps=1.0)

        assert stream.stats['captures'] == 0
        assert stream.stats['detections'] == 0
        assert stream.stats['failures'] == 0


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
