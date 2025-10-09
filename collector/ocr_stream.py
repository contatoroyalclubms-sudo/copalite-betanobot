"""
OCR Stream - Real-time screen capture and text recognition
Multi-strategy detection: EasyOCR + Color + Template Matching
"""
import asyncio
import time
import logging
from typing import Callable, Optional, Tuple, Literal
from pathlib import Path
import numpy as np

try:
    import pyautogui
    import cv2
    import easyocr
except ImportError as e:
    print(f"Missing dependency: {e}")
    print("Install: pip install pyautogui opencv-python easyocr")
    raise

from .preprocessor import ImagePreprocessor

logger = logging.getLogger(__name__)

ResultSymbol = Literal['P', 'B', 'T']


class OCRStream:
    """
    Real-time OCR stream for Baccarat results
    Captures screen ROI and detects P/B/T automatically
    """

    def __init__(self,
                 roi: Tuple[int, int, int, int],
                 fps: float = 2.0,
                 confidence_threshold: float = 0.75,
                 enable_color: bool = True,
                 enable_templates: bool = False):
        """
        Args:
            roi: (x, y, width, height) region of interest
            fps: Frames per second to capture (2 = every 500ms)
            confidence_threshold: Minimum confidence for OCR (0.0-1.0)
            enable_color: Use color detection strategy
            enable_templates: Use template matching strategy
        """
        self.roi = roi
        self.interval = 1.0 / fps
        self.confidence_threshold = confidence_threshold
        self.enable_color = enable_color
        self.enable_templates = enable_templates

        # Preprocessing
        self.preprocessor = ImagePreprocessor()

        # EasyOCR reader
        logger.info("Initializing EasyOCR (first time may take a minute)...")
        self.reader = easyocr.Reader(['pt', 'en'], gpu=False, verbose=False)
        logger.info("EasyOCR ready!")

        # Templates (load if enabled)
        self.templates = {}
        if enable_templates:
            self._load_templates()

        # State
        self.is_running = False
        self.last_result = None
        self.last_timestamp = 0
        self.on_result: Optional[Callable[[ResultSymbol, float], None]] = None

        # Stats
        self.stats = {
            'captures': 0,
            'detections': 0,
            'failures': 0,
            'by_strategy': {'ocr': 0, 'color': 0, 'template': 0}
        }

    def _load_templates(self):
        """Load template images for matching"""
        template_dir = Path(__file__).parent.parent / 'tests' / 'fixtures' / 'templates'

        if not template_dir.exists():
            logger.warning(f"Template directory not found: {template_dir}")
            return

        for symbol in ['P', 'B', 'T']:
            template_path = template_dir / f"{symbol}.png"
            if template_path.exists():
                self.templates[symbol] = cv2.imread(str(template_path))
                logger.debug(f"Loaded template: {symbol}")

    async def start(self):
        """Start OCR stream"""
        logger.info(f"Starting OCR stream on ROI {self.roi} @ {1/self.interval:.1f} FPS")
        self.is_running = True

        try:
            while self.is_running:
                await self._capture_and_detect()
                await asyncio.sleep(self.interval)

        except Exception as e:
            logger.error(f"OCR stream error: {e}")
            raise

    def stop(self):
        """Stop OCR stream"""
        logger.info("Stopping OCR stream...")
        self.is_running = False

    async def wait_until_stopped(self):
        """Wait until stream is stopped"""
        while self.is_running:
            await asyncio.sleep(0.5)

    async def _capture_and_detect(self):
        """Capture screen and detect result"""
        try:
            # Capture ROI
            x, y, w, h = self.roi
            screenshot = pyautogui.screenshot(region=(x, y, w, h))
            frame = np.array(screenshot)
            frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)

            self.stats['captures'] += 1

            # Multi-strategy detection
            result = await self._detect_multi_strategy(frame)

            if result:
                symbol, confidence, strategy = result

                # Avoid duplicate detections (same result within 5 seconds)
                current_time = time.time()
                if (symbol != self.last_result or
                    current_time - self.last_timestamp > 5.0):

                    self.last_result = symbol
                    self.last_timestamp = current_time
                    self.stats['detections'] += 1
                    self.stats['by_strategy'][strategy] += 1

                    logger.info(f"✅ Detected: {symbol} (confidence: {confidence:.2f}, strategy: {strategy})")

                    # Trigger callback
                    if self.on_result:
                        if asyncio.iscoroutinefunction(self.on_result):
                            await self.on_result(symbol, current_time)
                        else:
                            self.on_result(symbol, current_time)
            else:
                self.stats['failures'] += 1

        except Exception as e:
            logger.error(f"Capture error: {e}")
            self.stats['failures'] += 1

    async def _detect_multi_strategy(self, frame: np.ndarray) -> Optional[Tuple[ResultSymbol, float, str]]:
        """
        Multi-strategy detection with voting

        Returns:
            (symbol, confidence, strategy_name) or None
        """
        votes = []

        # Strategy 1: EasyOCR (text detection)
        ocr_result = await self._detect_ocr(frame)
        if ocr_result:
            votes.append((ocr_result[0], ocr_result[1], 'ocr'))

        # Strategy 2: Color detection
        if self.enable_color:
            color_result = self._detect_color(frame)
            if color_result:
                votes.append((color_result, 0.8, 'color'))  # Fixed confidence for color

        # Strategy 3: Template matching
        if self.enable_templates and self.templates:
            template_result = self.preprocessor.template_match(frame, self.templates)
            if template_result[0]:
                votes.append((template_result[0], template_result[1], 'template'))

        # Consensus voting (2/3 or best confidence)
        if not votes:
            return None

        # If multiple strategies agree, return that
        if len(votes) >= 2:
            symbols = [v[0] for v in votes]
            for symbol in ['P', 'B', 'T']:
                if symbols.count(symbol) >= 2:
                    avg_conf = np.mean([v[1] for v in votes if v[0] == symbol])
                    return (symbol, avg_conf, 'consensus')

        # Otherwise return highest confidence
        best_vote = max(votes, key=lambda v: v[1])
        return best_vote

    async def _detect_ocr(self, frame: np.ndarray) -> Optional[Tuple[ResultSymbol, float]]:
        """OCR text detection"""
        try:
            # Preprocess
            processed = self.preprocessor.process(frame)

            # Run OCR
            results = self.reader.readtext(processed, detail=1)

            # Parse results
            for (bbox, text, conf) in results:
                text_clean = text.upper().strip()

                # Map variations to P/B/T
                mappings = {
                    'P': ['P', 'PLAYER', 'JOGADOR', 'PLAY'],
                    'B': ['B', 'BANKER', 'BANCA', 'BANK'],
                    'T': ['T', 'TIE', 'EMPATE', 'EMPAT']
                }

                for symbol, variations in mappings.items():
                    for variation in variations:
                        if variation in text_clean:
                            if conf >= self.confidence_threshold:
                                return (symbol, conf)

            return None

        except Exception as e:
            logger.debug(f"OCR detection error: {e}")
            return None

    def _detect_color(self, frame: np.ndarray) -> Optional[ResultSymbol]:
        """Color-based detection"""
        return self.preprocessor.detect_color(frame)

    def get_stats(self) -> dict:
        """Get detection statistics"""
        total = self.stats['captures']
        if total == 0:
            return self.stats

        return {
            **self.stats,
            'detection_rate': self.stats['detections'] / total,
            'failure_rate': self.stats['failures'] / total
        }


async def main():
    """CLI entry point for testing"""
    import argparse

    parser = argparse.ArgumentParser(description='OCR Stream for Baccarat')
    parser.add_argument('--roi', type=str, default='100,200,360,120',
                       help='ROI as x,y,width,height (default: 100,200,360,120)')
    parser.add_argument('--fps', type=float, default=2.0,
                       help='Frames per second (default: 2)')
    parser.add_argument('--confidence', type=float, default=0.75,
                       help='Confidence threshold (default: 0.75)')
    parser.add_argument('--no-color', action='store_true',
                       help='Disable color detection')
    parser.add_argument('--templates', action='store_true',
                       help='Enable template matching')

    args = parser.parse_args()

    # Parse ROI
    roi = tuple(map(int, args.roi.split(',')))

    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s [%(levelname)s] %(message)s'
    )

    # Callback
    def on_result(symbol: str, timestamp: float):
        print(f"\n🎯 DETECTED: {symbol} @ {time.strftime('%H:%M:%S', time.localtime(timestamp))}")

    # Create stream
    stream = OCRStream(
        roi=roi,
        fps=args.fps,
        confidence_threshold=args.confidence,
        enable_color=not args.no_color,
        enable_templates=args.templates
    )

    stream.on_result = on_result

    print("=" * 60)
    print("🔍 OCR STREAM - BACCARAT DETECTOR")
    print("=" * 60)
    print(f"ROI: {roi}")
    print(f"FPS: {args.fps}")
    print(f"Confidence: {args.confidence}")
    print("\nPress Ctrl+C to stop\n")

    try:
        await stream.start()
    except KeyboardInterrupt:
        print("\n\n⚠️ Stopping...")
        stream.stop()

        # Print stats
        stats = stream.get_stats()
        print("\n📊 STATISTICS:")
        print(f"  Captures: {stats['captures']}")
        print(f"  Detections: {stats['detections']}")
        print(f"  Failures: {stats['failures']}")
        print(f"  Detection Rate: {stats.get('detection_rate', 0):.1%}")
        print("\n  By Strategy:")
        for strategy, count in stats['by_strategy'].items():
            print(f"    {strategy}: {count}")


if __name__ == '__main__':
    asyncio.run(main())
