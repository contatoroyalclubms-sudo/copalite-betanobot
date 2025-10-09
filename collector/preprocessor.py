"""
Image Preprocessing Pipeline for OCR
Optimized for Baccarat result detection
"""
import cv2
import numpy as np
from typing import Tuple, Optional
import logging

logger = logging.getLogger(__name__)


class ImagePreprocessor:
    """
    OpenCV preprocessing pipeline for OCR accuracy
    """

    def __init__(self,
                 resize_factor: float = 2.0,
                 adaptive_block_size: int = 11,
                 adaptive_c: int = 2):
        """
        Args:
            resize_factor: Scale factor for image (2.0 = 2x larger)
            adaptive_block_size: Block size for adaptive threshold
            adaptive_c: Constant for adaptive threshold
        """
        self.resize_factor = resize_factor
        self.adaptive_block_size = adaptive_block_size
        self.adaptive_c = adaptive_c

    def process(self, image: np.ndarray) -> np.ndarray:
        """
        Full preprocessing pipeline

        Args:
            image: BGR image from screen capture

        Returns:
            Preprocessed grayscale image ready for OCR
        """
        try:
            # 1. Resize for better OCR accuracy
            if self.resize_factor != 1.0:
                new_size = (
                    int(image.shape[1] * self.resize_factor),
                    int(image.shape[0] * self.resize_factor)
                )
                image = cv2.resize(image, new_size, interpolation=cv2.INTER_CUBIC)

            # 2. Convert to grayscale
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray = image

            # 3. Denoise
            denoised = cv2.fastNlMeansDenoising(gray, h=10)

            # 4. Adaptive threshold
            thresh = cv2.adaptiveThreshold(
                denoised,
                255,
                cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                cv2.THRESH_BINARY,
                self.adaptive_block_size,
                self.adaptive_c
            )

            # 5. Morphological operations
            kernel = np.ones((3, 3), np.uint8)

            # Dilation to connect text
            dilated = cv2.dilate(thresh, kernel, iterations=1)

            # Erosion to remove noise
            final = cv2.erode(dilated, kernel, iterations=1)

            return final

        except Exception as e:
            logger.error(f"Preprocessing error: {e}")
            return image

    def detect_color(self, image: np.ndarray) -> Optional[str]:
        """
        Detect dominant color for Player/Banker/Tie

        Returns:
            'P' for blue (Player)
            'B' for red (Banker)
            'T' for green (Tie)
            None if no match
        """
        try:
            # Convert to HSV
            hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

            # Color ranges in HSV
            ranges = {
                'P': ([100, 150, 50], [140, 255, 255]),   # Blue
                'B': ([0, 150, 50], [10, 255, 255]),       # Red (lower)
                'B2': ([170, 150, 50], [180, 255, 255]),   # Red (upper)
                'T': ([40, 150, 50], [80, 255, 255])       # Green
            }

            max_pixels = 0
            detected = None

            for symbol, (lower, upper) in ranges.items():
                mask = cv2.inRange(hsv, np.array(lower), np.array(upper))
                pixel_count = cv2.countNonZero(mask)

                if pixel_count > max_pixels:
                    max_pixels = pixel_count
                    detected = symbol[0] if symbol != 'B2' else 'B'

            # Require at least 5% of image to be the color
            total_pixels = image.shape[0] * image.shape[1]
            if max_pixels > total_pixels * 0.05:
                return detected

            return None

        except Exception as e:
            logger.error(f"Color detection error: {e}")
            return None

    def template_match(self, image: np.ndarray, templates: dict) -> Tuple[Optional[str], float]:
        """
        Template matching for icon detection

        Args:
            image: Input image
            templates: Dict of {'P': template_img, 'B': template_img, 'T': template_img}

        Returns:
            (symbol, confidence) or (None, 0.0)
        """
        try:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image

            best_match = None
            best_score = 0.0

            for symbol, template in templates.items():
                # Convert template to grayscale if needed
                if len(template.shape) == 3:
                    template = cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)

                # Match template
                result = cv2.matchTemplate(gray, template, cv2.TM_CCOEFF_NORMED)
                min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)

                if max_val > best_score:
                    best_score = max_val
                    best_match = symbol

            # Require confidence > 0.7
            if best_score > 0.7:
                return best_match, best_score

            return None, 0.0

        except Exception as e:
            logger.error(f"Template matching error: {e}")
            return None, 0.0

    def save_debug_image(self, image: np.ndarray, path: str):
        """Save preprocessed image for debugging"""
        try:
            cv2.imwrite(path, image)
            logger.debug(f"Debug image saved: {path}")
        except Exception as e:
            logger.error(f"Failed to save debug image: {e}")
