"""
Live Pipeline - Main orchestrator for automated collection and analysis
Coordinates OCR, Navigator, Event Queue, and CSV logging
"""
import asyncio
import csv
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional
import sys

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from collector.ocr_stream import OCRStream
from automation.betano_nav import BetanoNavigator
from pipeline.event_queue import EventQueue, RoundResult
from pipeline.watchdog import Watchdog

logger = logging.getLogger(__name__)


class LivePipeline:
    """
    Main orchestrator for live data collection

    Coordinates:
    - OCR stream for automatic detection
    - Browser navigation
    - Event queue
    - CSV logging
    - Watchdog monitoring
    """

    def __init__(self,
                 roi: tuple = (100, 200, 360, 120),
                 fps: float = 2.0,
                 csv_dir: str = "data/live",
                 auto_navigate: bool = True,
                 enable_watchdog: bool = True):
        """
        Args:
            roi: OCR region of interest (x, y, width, height)
            fps: Frames per second for OCR
            csv_dir: Directory for CSV logs
            auto_navigate: Automatically open browser and navigate
            enable_watchdog: Enable automatic recovery
        """
        self.roi = roi
        self.fps = fps
        self.csv_dir = Path(csv_dir)
        self.auto_navigate = auto_navigate
        self.enable_watchdog = enable_watchdog

        # Ensure directories exist
        self.csv_dir.mkdir(parents=True, exist_ok=True)

        # Components
        self.ocr: Optional[OCRStream] = None
        self.navigator: Optional[BetanoNavigator] = None
        self.event_queue = EventQueue(maxsize=1000)
        self.watchdog: Optional[Watchdog] = None

        # State
        self.is_running = False
        self.round_counter = 0
        self.csv_file = None
        self.csv_writer = None

        # Stats
        self.stats = {
            'start_time': None,
            'rounds_processed': 0,
            'last_result': None,
            'last_timestamp': None
        }

    async def start(self):
        """Start the pipeline"""
        logger.info("=" * 60)
        logger.info("🚀 LIVE PIPELINE - STARTING")
        logger.info("=" * 60)

        self.is_running = True
        self.stats['start_time'] = datetime.now()

        # 1. Initialize CSV
        self._init_csv()

        # 2. Start navigator (if enabled)
        if self.auto_navigate:
            logger.info("🌐 Starting browser navigation...")
            self.navigator = BetanoNavigator(headless=False)
            try:
                self.navigator.start()
                self.navigator.login()
                self.navigator.goto_baccarat("Baccarat A")
                logger.info("✅ Navigation complete!")
            except Exception as e:
                logger.error(f"❌ Navigation failed: {e}")
                logger.info("💡 Please open the table manually")
                input("Press ENTER when table is open...")
        else:
            logger.info("📝 Auto-navigation disabled")
            logger.info("💡 Please open the Baccarat table manually")
            input("Press ENTER when ready...")

        # 3. Initialize OCR
        logger.info("🔍 Starting OCR stream...")
        self.ocr = OCRStream(
            roi=self.roi,
            fps=self.fps,
            confidence_threshold=0.75,
            enable_color=True,
            enable_templates=False
        )

        # Register callback
        self.ocr.on_result = self._on_ocr_result

        # 4. Start watchdog (if enabled)
        if self.enable_watchdog:
            logger.info("👁️ Starting watchdog...")
            self.watchdog = Watchdog(
                check_interval=30,
                failure_threshold=5
            )
            self.watchdog.register_ocr(self.ocr)
            if self.navigator:
                self.watchdog.register_navigator(self.navigator)

            # Start watchdog in background
            asyncio.create_task(self.watchdog.start())

        # 5. Start OCR
        logger.info("✅ PIPELINE READY!")
        logger.info(f"📊 ROI: {self.roi}")
        logger.info(f"🎥 FPS: {self.fps}")
        logger.info(f"📁 CSV: {self.csv_dir}")
        logger.info("\n👀 Monitoring for results...\n")

        # Start OCR in background
        asyncio.create_task(self.ocr.start())

        # Keep running
        await self._run_forever()

    async def _run_forever(self):
        """Main loop"""
        try:
            while self.is_running:
                await asyncio.sleep(1)

        except KeyboardInterrupt:
            logger.info("\n⚠️ Interrupted by user")

    def stop(self):
        """Stop the pipeline"""
        logger.info("🛑 Stopping pipeline...")
        self.is_running = False

        if self.ocr:
            self.ocr.stop()

        if self.navigator:
            self.navigator.stop()

        if self.watchdog:
            self.watchdog.stop()

        if self.csv_file:
            self.csv_file.close()

        logger.info("✅ Pipeline stopped")

    async def _on_ocr_result(self, symbol: str, timestamp: float):
        """
        Callback when OCR detects a result

        Args:
            symbol: 'P', 'B', or 'T'
            timestamp: Unix timestamp
        """
        self.round_counter += 1

        # Create event
        event = RoundResult(
            result=symbol,
            timestamp=timestamp,
            round_id=self.round_counter,
            source='ocr'
        )

        # Add to queue
        await self.event_queue.put(event)

        # Log to CSV
        self._log_to_csv(event)

        # Update stats
        self.stats['rounds_processed'] += 1
        self.stats['last_result'] = symbol
        self.stats['last_timestamp'] = timestamp

        # Log
        logger.info(f"📊 Round {self.round_counter}: {symbol} @ {datetime.fromtimestamp(timestamp).strftime('%H:%M:%S')}")

        # Report success to watchdog
        if self.watchdog:
            self.watchdog.report_success()

    def _init_csv(self):
        """Initialize CSV file for logging"""
        # Rotate by date
        date_str = datetime.now().strftime("%Y%m%d")
        csv_path = self.csv_dir / f"live_results_{date_str}.csv"

        # Check if file exists
        file_exists = csv_path.exists()

        # Open file
        self.csv_file = open(csv_path, 'a', newline='', encoding='utf-8')
        self.csv_writer = csv.writer(self.csv_file)

        # Write header if new file
        if not file_exists:
            self.csv_writer.writerow(['timestamp', 'datetime', 'round_id', 'result', 'source'])
            logger.info(f"📄 Created new CSV: {csv_path}")
        else:
            logger.info(f"📄 Appending to CSV: {csv_path}")

    def _log_to_csv(self, event: RoundResult):
        """Log event to CSV"""
        try:
            self.csv_writer.writerow([
                event.timestamp,
                datetime.fromtimestamp(event.timestamp).isoformat(),
                event.round_id,
                event.result,
                event.source
            ])
            self.csv_file.flush()

        except Exception as e:
            logger.error(f"Failed to log to CSV: {e}")

    def get_stats(self) -> dict:
        """Get pipeline statistics"""
        uptime = (datetime.now() - self.stats['start_time']).total_seconds() if self.stats['start_time'] else 0

        return {
            **self.stats,
            'uptime_seconds': uptime,
            'rounds_per_minute': self.stats['rounds_processed'] / (uptime / 60) if uptime > 0 else 0,
            'ocr_stats': self.ocr.get_stats() if self.ocr else {},
            'queue_stats': self.event_queue.get_stats()
        }


async def main():
    """CLI entry point"""
    import argparse

    parser = argparse.ArgumentParser(description='Live Pipeline - Automated Baccarat Collection')
    parser.add_argument('--roi', type=str, default='100,200,360,120',
                       help='ROI as x,y,width,height')
    parser.add_argument('--fps', type=float, default=2.0,
                       help='Frames per second')
    parser.add_argument('--csv-dir', type=str, default='data/live',
                       help='CSV directory')
    parser.add_argument('--no-nav', action='store_true',
                       help='Disable auto navigation')
    parser.add_argument('--no-watchdog', action='store_true',
                       help='Disable watchdog')

    args = parser.parse_args()

    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s [%(levelname)s] %(message)s',
        handlers=[
            logging.FileHandler('logs/live_pipeline.log'),
            logging.StreamHandler()
        ]
    )

    # Parse ROI
    roi = tuple(map(int, args.roi.split(',')))

    # Create pipeline
    pipeline = LivePipeline(
        roi=roi,
        fps=args.fps,
        csv_dir=args.csv_dir,
        auto_navigate=not args.no_nav,
        enable_watchdog=not args.no_watchdog
    )

    try:
        await pipeline.start()

    except KeyboardInterrupt:
        print("\n⚠️ Shutting down...")

    finally:
        pipeline.stop()

        # Print final stats
        stats = pipeline.get_stats()
        print("\n📊 FINAL STATISTICS:")
        print(f"  Uptime: {stats['uptime_seconds']:.0f}s")
        print(f"  Rounds: {stats['rounds_processed']}")
        print(f"  Rate: {stats['rounds_per_minute']:.1f} rounds/min")
        print(f"  Last result: {stats['last_result']}")


if __name__ == '__main__':
    asyncio.run(main())
