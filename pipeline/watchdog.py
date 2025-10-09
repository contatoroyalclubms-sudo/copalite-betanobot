"""
Watchdog - Auto-recovery and monitoring
Detects failures and attempts automatic recovery
"""
import asyncio
import logging
from typing import Optional, Callable
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)


class Watchdog:
    """
    Monitors system health and attempts recovery
    """

    def __init__(self,
                 check_interval: int = 30,
                 failure_threshold: int = 5,
                 on_alert: Optional[Callable] = None):
        """
        Args:
            check_interval: Seconds between health checks
            failure_threshold: Failures before triggering recovery
            on_alert: Callback function for alerts (optional)
        """
        self.check_interval = check_interval
        self.failure_threshold = failure_threshold
        self.on_alert = on_alert

        self.is_running = False
        self.failure_count = 0
        self.last_success_time = datetime.now()
        self.recovery_attempts = 0

        # Components to monitor
        self.ocr_stream = None
        self.navigator = None

    def register_ocr(self, ocr_stream):
        """Register OCR stream for monitoring"""
        self.ocr_stream = ocr_stream
        logger.info("✅ OCR registered with watchdog")

    def register_navigator(self, navigator):
        """Register navigator for monitoring"""
        self.navigator = navigator
        logger.info("✅ Navigator registered with watchdog")

    async def start(self):
        """Start watchdog monitoring"""
        logger.info(f"👁️ Watchdog started (check every {self.check_interval}s)")
        self.is_running = True

        try:
            while self.is_running:
                await self._health_check()
                await asyncio.sleep(self.check_interval)

        except Exception as e:
            logger.error(f"Watchdog error: {e}")

    def stop(self):
        """Stop watchdog"""
        logger.info("🛑 Watchdog stopped")
        self.is_running = False

    async def _health_check(self):
        """Perform health check"""
        try:
            all_healthy = True

            # Check OCR
            if self.ocr_stream:
                ocr_stats = self.ocr_stream.get_stats()
                failure_rate = ocr_stats.get('failure_rate', 0)

                if failure_rate > 0.8:  # 80% failure rate
                    logger.warning(f"⚠️ OCR failure rate high: {failure_rate:.1%}")
                    all_healthy = False
                    await self._handle_ocr_failure()

            # Check Navigator
            if self.navigator:
                if not self.navigator.is_alive():
                    logger.error("❌ Navigator is dead!")
                    all_healthy = False
                    await self._handle_navigator_failure()

            # Update status
            if all_healthy:
                self.failure_count = 0
                self.last_success_time = datetime.now()
            else:
                self.failure_count += 1

                if self.failure_count >= self.failure_threshold:
                    await self._trigger_recovery()

        except Exception as e:
            logger.error(f"Health check error: {e}")

    async def _handle_ocr_failure(self):
        """Handle OCR failures"""
        logger.warning("🔧 Attempting OCR recovery...")

        try:
            # Save debug screenshot
            if self.navigator and self.navigator.driver:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                debug_path = f"logs/debug_ocr_failure_{timestamp}.png"
                Path("logs").mkdir(exist_ok=True)
                self.navigator.take_screenshot(debug_path)
                logger.info(f"📸 Debug screenshot saved: {debug_path}")

            # Alert user
            if self.on_alert:
                await self.on_alert(
                    "⚠️ OCR Falha",
                    "Taxa de falha alta no OCR. Verifique ROI e layout."
                )

        except Exception as e:
            logger.error(f"OCR recovery failed: {e}")

    async def _handle_navigator_failure(self):
        """Handle navigator failures"""
        logger.warning("🔧 Attempting navigator recovery...")

        try:
            if self.navigator:
                # Try to restart
                await self.navigator.restart()

                # Alert user
                if self.on_alert:
                    await self.on_alert(
                        "⚠️ Navegador Reiniciado",
                        "Navegador crashou e foi reiniciado automaticamente."
                    )

                logger.info("✅ Navigator restarted successfully")

        except Exception as e:
            logger.error(f"Navigator recovery failed: {e}")

            if self.on_alert:
                await self.on_alert(
                    "❌ Falha Crítica",
                    "Não foi possível reiniciar o navegador. Intervenção manual necessária."
                )

    async def _trigger_recovery(self):
        """Trigger full system recovery"""
        logger.error(f"🚨 Triggering recovery (failures: {self.failure_count})")

        self.recovery_attempts += 1

        if self.recovery_attempts > 3:
            logger.critical("❌ Recovery attempts exceeded. Manual intervention required.")

            if self.on_alert:
                await self.on_alert(
                    "🚨 Sistema Crítico",
                    "Múltiplas falhas detectadas. Sistema precisa de intervenção manual."
                )

            self.stop()
            return

        # Reset failure count
        self.failure_count = 0

        # Try recovery steps
        try:
            # 1. Restart OCR if needed
            if self.ocr_stream and self.ocr_stream.is_running:
                logger.info("🔄 Restarting OCR...")
                self.ocr_stream.stop()
                await asyncio.sleep(2)
                await self.ocr_stream.start()

            # 2. Restart navigator if needed
            if self.navigator:
                logger.info("🔄 Restarting Navigator...")
                await self.navigator.restart()

            logger.info("✅ Recovery completed")

            if self.on_alert:
                await self.on_alert(
                    "✅ Recuperação",
                    "Sistema recuperado automaticamente."
                )

        except Exception as e:
            logger.error(f"Recovery failed: {e}")

    def report_success(self):
        """Manually report successful operation"""
        self.failure_count = max(0, self.failure_count - 1)
        self.last_success_time = datetime.now()

    def report_failure(self):
        """Manually report failure"""
        self.failure_count += 1
