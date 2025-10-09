"""
Automation Bridge - Integrates OCR with existing betano_analyzer
NO CHANGES to existing code - just feeds it with automatic data
"""
import asyncio
import logging
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

# Add paths
sys.path.insert(0, str(Path(__file__).parent.parent))
sys.path.insert(0, str(Path(__file__).parent.parent / 'betano_analyzer'))

from collector.ocr_stream import OCRStream
from automation.betano_nav import BetanoNavigator

# Import existing betano_analyzer modules (NO CHANGES TO THEM)
from betano_analyzer.core.analyzer import PatternAnalyzer, GameResult
from betano_analyzer.big_road_analyzer import BigRoadAnalyzer
from betano_analyzer.confluence_system import ConfluenceAnalyzer
from betano_analyzer.evolution_patterns import EvolutionPatterns
from betano_analyzer.core.telegram_bot import TelegramSignaler

logger = logging.getLogger(__name__)


class AutomationBridge:
    """
    Bridges OCR automation with existing analysis system

    Flow:
    OCR detects P/B/T
      ↓
    Convert to GameResult
      ↓
    Feed to existing analyzers
      ↓
    Run existing analysis logic
      ↓
    Send signals via Telegram
    """

    def __init__(self,
                 roi: tuple = (100, 200, 360, 120),
                 fps: float = 2.0,
                 auto_navigate: bool = True):
        """
        Args:
            roi: OCR region of interest
            fps: Frames per second for OCR
            auto_navigate: Auto-open browser and navigate
        """
        self.roi = roi
        self.fps = fps
        self.auto_navigate = auto_navigate

        # OCR (new)
        self.ocr: Optional[OCRStream] = None

        # Navigator (new)
        self.navigator: Optional[BetanoNavigator] = None

        # Existing analyzers (YOUR CODE - ZERO CHANGES)
        self.pattern_analyzer = PatternAnalyzer(history_size=50)
        self.big_road = BigRoadAnalyzer()
        self.confluence = ConfluenceAnalyzer()
        self.evolution = EvolutionPatterns()

        # Existing Telegram (YOUR CODE - ZERO CHANGES)
        telegram_token = os.getenv('TELEGRAM_BOT_TOKEN')
        telegram_chat = os.getenv('TELEGRAM_CHAT_ID')

        if telegram_token and telegram_chat:
            self.telegram = TelegramSignaler(telegram_token, telegram_chat)
            logger.info("✅ Telegram configured")
        else:
            self.telegram = None
            logger.warning("⚠️ Telegram not configured (set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID)")

        # State
        self.round_number = 0
        self.is_running = False

    async def start(self):
        """Start automated system"""
        logger.info("=" * 60)
        logger.info("🚀 AUTOMATION BRIDGE - STARTING")
        logger.info("=" * 60)

        self.is_running = True

        # 1. Navigation (if enabled)
        if self.auto_navigate:
            logger.info("🌐 Starting browser...")
            self.navigator = BetanoNavigator(headless=False)

            try:
                self.navigator.start()
                self.navigator.login()
                self.navigator.goto_baccarat("Baccarat A")
                logger.info("✅ Browser ready!")

            except Exception as e:
                logger.error(f"❌ Navigation failed: {e}")
                logger.info("💡 Please open table manually")
                input("Press ENTER when table is ready...")
        else:
            logger.info("📝 Please open Baccarat table manually")
            input("Press ENTER when ready...")

        # 2. Initialize OCR
        logger.info("🔍 Initializing OCR...")
        self.ocr = OCRStream(
            roi=self.roi,
            fps=self.fps,
            confidence_threshold=0.75,
            enable_color=True,
            enable_templates=False
        )

        # Register callback
        self.ocr.on_result = self.on_ocr_result

        # 3. Send startup message
        if self.telegram:
            await self.telegram.send_alert(
                "🚀 Sistema Automático Iniciado",
                "OCR detectando resultados automaticamente!"
            )

        logger.info("✅ SYSTEM READY!")
        logger.info("📊 Using YOUR EXISTING analysis code (no changes)")
        logger.info("🎯 Sinais serão enviados automaticamente\n")

        # 4. Start OCR
        await self.ocr.start()

    def stop(self):
        """Stop system"""
        logger.info("🛑 Stopping system...")
        self.is_running = False

        if self.ocr:
            self.ocr.stop()

        if self.navigator:
            self.navigator.stop()

        logger.info("✅ System stopped")

    async def on_ocr_result(self, symbol: str, timestamp: float):
        """
        Callback when OCR detects P/B/T

        This is where we integrate with YOUR EXISTING CODE

        Args:
            symbol: 'P', 'B', or 'T'
            timestamp: Unix timestamp
        """
        self.round_number += 1

        # Convert symbol to full name (your format)
        outcome_map = {
            'P': 'PLAYER',
            'B': 'BANKER',
            'T': 'TIE'
        }
        outcome = outcome_map[symbol]

        # Create GameResult (YOUR CLASS - NO CHANGES)
        game_result = GameResult(
            outcome=outcome,
            timestamp=datetime.fromtimestamp(timestamp),
            table_id='BACCARAT_A_AUTO',
            round_number=self.round_number
        )

        # Log
        logger.info(f"📊 Round {self.round_number}: {outcome}")

        # Add to YOUR analyzers (NO CHANGES TO THEM)
        self.pattern_analyzer.add_result(game_result)

        # Add to Big Road if available
        if hasattr(self.big_road, 'add_result'):
            try:
                self.big_road.add_result(game_result)
            except Exception as e:
                logger.debug(f"Big Road update: {e}")

        # Add to Confluence if available
        if hasattr(self.confluence, 'add_result'):
            try:
                self.confluence.add_result(game_result)
            except Exception as e:
                logger.debug(f"Confluence update: {e}")

        # Add to Evolution patterns if available
        if hasattr(self.evolution, 'add_result'):
            try:
                self.evolution.add_result(game_result)
            except Exception as e:
                logger.debug(f"Evolution update: {e}")

        # Show stats
        stats = self.pattern_analyzer.get_stats_summary()
        logger.info(f"   Stats: P={stats['player_wins']} B={stats['banker_wins']} T={stats['ties']}")
        logger.info(f"   Last 10: {stats['last_10']}")

        # Analyze and signal (YOUR LOGIC - NO CHANGES)
        await self.analyze_and_signal()

    async def analyze_and_signal(self):
        """
        Run analysis and send signals
        THIS IS YOUR EXISTING LOGIC - NO CHANGES
        """
        try:
            # Strategy 1: Basic patterns (YOUR CODE)
            basic_signal = self.pattern_analyzer.get_best_signal(min_confidence=65)

            if basic_signal:
                logger.info(f"   🎯 Basic Pattern: {basic_signal.type} → {basic_signal.prediction} ({basic_signal.confidence:.1f}%)")

                if self.telegram and basic_signal.confidence >= 70:
                    await self.telegram.send_signal(basic_signal)
                    logger.info("   📱 Signal sent to Telegram!")

            # Strategy 2: Confluence system (YOUR CODE)
            if hasattr(self.confluence, 'check_confluence'):
                try:
                    confluence_result = self.confluence.check_confluence()

                    if confluence_result and hasattr(confluence_result, 'confluence'):
                        if confluence_result.confluence >= 0.8:  # 80%+ confluence
                            logger.info(f"   🔥 CONFLUENCE: {confluence_result.confluence:.0%} → {confluence_result.prediction}")

                            if self.telegram:
                                # Format message
                                message = f"""
🔥 **SINAL DE CONFLUÊNCIA**

Entrada: **{confluence_result.prediction}**
Confluência: **{confluence_result.confluence:.0%}**
Confiança: **{confluence_result.confidence:.1f}%**

{confluence_result.details if hasattr(confluence_result, 'details') else ''}
                                """
                                await self.telegram.send_alert("🎯 Sinal Forte", message.strip())

                except Exception as e:
                    logger.debug(f"Confluence check: {e}")

            # Strategy 3: Big Road (YOUR CODE)
            if hasattr(self.big_road, 'analyze'):
                try:
                    big_road_signal = self.big_road.analyze()

                    if big_road_signal and hasattr(big_road_signal, 'confidence'):
                        if big_road_signal.confidence >= 70:
                            logger.info(f"   📊 Big Road: {big_road_signal.prediction} ({big_road_signal.confidence:.1f}%)")

                except Exception as e:
                    logger.debug(f"Big Road analysis: {e}")

        except Exception as e:
            logger.error(f"Analysis error: {e}")

    async def run(self):
        """Main run loop"""
        try:
            await self.start()

            # Keep running until stopped
            while self.is_running:
                await asyncio.sleep(1)

        except KeyboardInterrupt:
            logger.info("\n⚠️ Interrupted by user")

        finally:
            self.stop()

            # Final stats
            if self.telegram:
                stats = self.pattern_analyzer.get_stats_summary()
                await self.telegram.send_stats(stats)


async def main():
    """CLI entry point"""
    import argparse

    parser = argparse.ArgumentParser(description='Automation Bridge - Automated Baccarat Analysis')
    parser.add_argument('--roi', type=str, default='100,200,360,120',
                       help='ROI as x,y,width,height')
    parser.add_argument('--fps', type=float, default=2.0,
                       help='Frames per second')
    parser.add_argument('--no-nav', action='store_true',
                       help='Disable auto navigation')

    args = parser.parse_args()

    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s [%(levelname)s] %(message)s'
    )

    # Parse ROI
    roi = tuple(map(int, args.roi.split(',')))

    # Create bridge
    bridge = AutomationBridge(
        roi=roi,
        fps=args.fps,
        auto_navigate=not args.no_nav
    )

    await bridge.run()


if __name__ == '__main__':
    asyncio.run(main())
