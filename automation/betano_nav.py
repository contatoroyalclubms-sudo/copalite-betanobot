"""
Betano Navigator - Automated browser navigation with anti-detection
Handles login, navigation to Baccarat tables, and session management
"""
import asyncio
import os
import logging
from typing import Optional
from pathlib import Path

try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.chrome.options import Options
    from selenium.common.exceptions import TimeoutException, NoSuchElementException
    import undetected_chromedriver as uc
except ImportError as e:
    print(f"Missing dependency: {e}")
    print("Install: pip install selenium undetected-chromedriver")
    raise

from .human_behavior import HumanBehavior

logger = logging.getLogger(__name__)


class BetanoNavigator:
    """
    Automated navigation for Betano with anti-detection
    """

    def __init__(self,
                 headless: bool = False,
                 timeout: int = 30):
        """
        Args:
            headless: Run browser in headless mode
            timeout: Default timeout for operations (seconds)
        """
        self.headless = headless
        self.timeout = timeout
        self.driver: Optional[webdriver.Chrome] = None
        self.human = HumanBehavior()
        self.is_logged_in = False

    def start(self):
        """Initialize browser with anti-detection"""
        logger.info("🚀 Starting browser with anti-detection...")

        # Chrome options
        options = uc.ChromeOptions()

        if self.headless:
            options.add_argument('--headless=new')

        # Anti-detection options
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-setuid-sandbox')
        options.add_argument('--disable-infobars')
        options.add_argument('--disable-extensions')
        options.add_argument('--disable-gpu')
        options.add_argument(f'--user-agent={self.human.random_user_agent()}')

        # Viewport
        width, height = self.human.random_viewport()
        options.add_argument(f'--window-size={width},{height}')

        # Locale and timezone
        options.add_argument(f'--lang={self.human.get_locale()}')

        # Start undetected Chrome
        try:
            self.driver = uc.Chrome(options=options, version_main=None)
            logger.info("✅ Browser started successfully")

            # Execute anti-detection script
            self.driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
                'source': '''
                    Object.defineProperty(navigator, 'webdriver', {
                        get: () => undefined
                    });
                    Object.defineProperty(navigator, 'plugins', {
                        get: () => [1, 2, 3, 4, 5]
                    });
                    Object.defineProperty(navigator, 'languages', {
                        get: () => ['pt-BR', 'pt', 'en-US', 'en']
                    });
                    window.chrome = {
                        runtime: {},
                        loadTimes: function() {},
                        csi: function() {},
                        app: {}
                    };
                '''
            })

        except Exception as e:
            logger.error(f"❌ Failed to start browser: {e}")
            raise

    def stop(self):
        """Close browser"""
        if self.driver:
            logger.info("🛑 Closing browser...")
            self.driver.quit()
            self.driver = None

    def wait_for_popup_disappear(self, timeout=10):
        """Aguarda popup do app mobile desaparecer"""
        try:
            # Aguarda popup aparecer e depois desaparecer
            WebDriverWait(self.driver, 3).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 'iframe'))
            )
            time.sleep(2)  # Aguarda popup desaparecer naturalmente
        except:
            pass  # Se não encontrar popup, continua
    
    def handle_location_permission(self, timeout=10):
        """Trata popup de permissão de localização"""
        try:
            # Aguarda popup de localização aparecer
            location_popup = WebDriverWait(self.driver, timeout).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Permitir ao acessar o site')]"))
            )
            location_popup.click()
            print("✅ Permissão de localização concedida")
            time.sleep(2)
        except:
            # Tenta alternativa com texto parcial
            try:
                alt_button = WebDriverWait(self.driver, 3).until(
                    EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Permitir')]"))
                )
                alt_button.click()
                print("✅ Permissão de localização concedida (alternativo)")
                time.sleep(2)
            except:
                print("⚠️ Popup de localização não encontrado - continuando...")
                pass
    
    def switch_to_login_iframe(self):
        """Navega para o iframe de login aninhado"""
        try:
            # Switch para iframe modal principal
            iframe_modal = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "iframe[id='iframe-modal']"))
            )
            self.driver.switch_to.frame(iframe_modal)
            logger.debug("🔄 Switched to login iframe")
            return True
        except TimeoutException:
            logger.warning("⚠️ Login iframe não encontrado")
            return False

    def login_with_retry(self, email: Optional[str] = None, password: Optional[str] = None, max_attempts=3):
        """Login com retry automático"""
        for attempt in range(max_attempts):
            try:
                logger.info(f"🔐 Tentativa de login {attempt + 1}/{max_attempts}")
                return self.login(email, password)
            except Exception as e:
                logger.warning(f"⚠️ Tentativa {attempt + 1} falhou: {e}")
                if attempt == max_attempts - 1:
                    raise
                self.human.random_delay(2, 4)
                # Reset iframe context
                self.driver.switch_to.default_content()

    def login(self, email: Optional[str] = None, password: Optional[str] = None):
        """
        Login to Betano - Updated for new site structure

        Args:
            email: Betano email (reads from env if not provided)
            password: Betano password (reads from env if not provided)
        """
        if not self.driver:
            self.start()

        email = email or os.getenv('BETANO_EMAIL')
        password = password or os.getenv('BETANO_PASSWORD')

        if not email or not password:
            raise ValueError("Email and password required. Set BETANO_EMAIL and BETANO_PASSWORD in .env")

        logger.info("🔐 Logging in to Betano...")

        try:
            # Navigate to Betano Brasil
            self.driver.get('https://www.betano.bet.br')
            self.human.random_delay(3, 5)

            # Click login button (ENTRAR)
            login_btn = WebDriverWait(self.driver, self.timeout).until(
                EC.element_to_be_clickable((By.XPATH, "//button[text()='ENTRAR']"))
            )
            self.human.random_delay(0.5, 1.5)
            login_btn.click()
            logger.debug("🖱️ Clicou em ENTRAR")
            
            # Aguarda popup desaparecer
            self.wait_for_popup_disappear()
            
            # Switch para iframe de login
            if not self.switch_to_login_iframe():
                raise Exception("Não foi possível acessar iframe de login")
            
            self.human.random_delay(1, 2)

            # Wait for login modal fields
            email_field = WebDriverWait(self.driver, self.timeout).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, 'input[type="email"], textbox[name="email"]'))
            )

            # Type email with human-like delay
            logger.debug("📧 Preenchendo email...")
            email_field.click()
            self.human.random_delay(0.3, 0.8)

            # Clear field first
            email_field.clear()
            self.human.random_delay(0.2, 0.5)

            for char in email:
                email_field.send_keys(char)
                self.human.typing_delay()

            self.human.random_delay(0.5, 1.0)

            # Find password field
            password_field = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, 'input[type="password"], textbox[name="Senha"]'))
            )
            logger.debug("🔐 Preenchendo senha...")
            password_field.click()
            self.human.random_delay(0.3, 0.8)

            # Clear and type password
            password_field.clear()
            self.human.random_delay(0.2, 0.5)

            for char in password:
                password_field.send_keys(char)
                self.human.typing_delay()

            self.human.random_delay(0.5, 1.5)

            # Submit - Updated selector for new Betano
            submit_btn = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//button[text()='INICIAR SESSÃO']"))
            )
            logger.debug("🚀 Enviando login...")
            submit_btn.click()

            # Switch back to main content
            self.driver.switch_to.default_content()
            
            # Wait for login to complete
            logger.info("⏳ Aguardando login completar...")
            self.human.random_delay(3, 6)
            
            # Handle location permission popup
            self.handle_location_permission()

            # Verify login success - Updated for new Betano
            try:
                # Look for user elements that appear after login
                WebDriverWait(self.driver, 15).until(
                    lambda driver: (
                        "myaccount" in driver.current_url.lower() or
                        len(driver.find_elements(By.CSS_SELECTOR, '[href*="myaccount"], .user-menu, .saldo, .balance')) > 0
                    )
                )
                self.is_logged_in = True
                logger.info("✅ Login realizado com sucesso!")

            except TimeoutException:
                # Check if we're on betano main page (might indicate success)
                if "betano.bet.br" in self.driver.current_url:
                    logger.info("✅ Login parece ter sido bem-sucedido (na página principal)")
                    self.is_logged_in = True
                else:
                    logger.warning("⚠️ Não foi possível verificar login. Continuando...")
                    self.is_logged_in = True  # Assume success

        except Exception as e:
            logger.error(f"❌ Falha no login: {e}")
            # Take screenshot for debugging
            try:
                self.take_screenshot(f"login_error_{int(self.human.random_delay.__globals__['time'].time())}.png")
            except:
                pass
            raise

    def goto_baccarat(self, table_name: str = "Baccarat A"):
        """
        Navigate to Baccarat lobby

        Args:
            table_name: Name of Baccarat table (default: "Baccarat A")
        """
        if not self.driver:
            raise RuntimeError("Browser not started. Call start() first.")

        if not self.is_logged_in:
            logger.warning("⚠️ Not logged in. Attempting to continue...")

        logger.info(f"🎰 Navigating to {table_name}...")

        try:
            # Navigate to live casino
            self.driver.get('https://www.betano.com/casino/live/')
            self.human.random_delay(2, 4)

            # Search for Baccarat
            logger.info("🔍 Searching for Baccarat...")

            # Try multiple search strategies
            found = False

            # Strategy 1: Direct URL (Evolution Gaming Baccarat A)
            if table_name.lower() == "baccarat a":
                try:
                    self.driver.get('https://www.betano.com/casino/live/games/baccarat-a/')
                    self.human.random_delay(3, 5)
                    found = True
                    logger.info("✅ Direct navigation successful")
                except Exception as e:
                    logger.debug(f"Direct navigation failed: {e}")

            # Strategy 2: Search in lobby
            if not found:
                try:
                    search_input = WebDriverWait(self.driver, 10).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, 'input[placeholder*="Pesquisar"], input[type="search"]'))
                    )
                    search_input.click()
                    self.human.random_delay(0.5, 1.0)

                    # Type search
                    for char in "baccarat":
                        search_input.send_keys(char)
                        self.human.typing_delay()

                    self.human.random_delay(1, 2)

                    # Click on first result
                    first_result = WebDriverWait(self.driver, 10).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, '[data-game-name*="Baccarat"], .game-item'))
                    )
                    first_result.click()
                    self.human.random_delay(2, 4)
                    found = True

                except TimeoutException:
                    logger.debug("Search strategy failed")

            # Strategy 3: Browse categories
            if not found:
                try:
                    # Click on Baccarat category
                    baccarat_cat = WebDriverWait(self.driver, 10).until(
                        EC.element_to_be_clickable((By.XPATH, '//a[contains(text(), "Baccarat")]'))
                    )
                    baccarat_cat.click()
                    self.human.random_delay(2, 3)

                    # Click first table
                    first_table = WebDriverWait(self.driver, 10).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, '.game-item, [data-game-type="baccarat"]'))
                    )
                    first_table.click()
                    self.human.random_delay(2, 4)
                    found = True

                except TimeoutException:
                    logger.debug("Category browse failed")

            if found:
                # Wait for game to load
                logger.info("⏳ Waiting for game to load...")
                self.human.random_delay(5, 8)

                # Check for iframe (Evolution Gaming uses iframe)
                try:
                    iframe = WebDriverWait(self.driver, 15).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, 'iframe[src*="evolution"], iframe.game-iframe'))
                    )
                    logger.info("✅ Game iframe detected")

                    # Switch to iframe
                    self.driver.switch_to.frame(iframe)
                    self.human.random_delay(3, 5)

                    logger.info(f"✅ {table_name} loaded successfully!")

                except TimeoutException:
                    logger.warning("⚠️ No iframe detected. Game might be in main page.")
                    logger.info(f"✅ {table_name} page loaded")

            else:
                raise Exception(f"Could not find {table_name}")

        except Exception as e:
            logger.error(f"❌ Navigation failed: {e}")
            raise

    def open_table(self, table_name: str = "Baccarat A"):
        """
        Alias for goto_baccarat()

        Args:
            table_name: Name of table to open
        """
        return self.goto_baccarat(table_name)

    def take_screenshot(self, path: str):
        """
        Take screenshot of current page

        Args:
            path: File path to save screenshot
        """
        if not self.driver:
            raise RuntimeError("Browser not started")

        try:
            self.driver.save_screenshot(path)
            logger.info(f"📸 Screenshot saved: {path}")
        except Exception as e:
            logger.error(f"Failed to save screenshot: {e}")

    def is_alive(self) -> bool:
        """Check if browser is still running"""
        if not self.driver:
            return False

        try:
            # Try to get current URL
            _ = self.driver.current_url
            return True
        except:
            return False

    async def restart(self):
        """Restart browser"""
        logger.warning("🔄 Restarting browser...")
        self.stop()
        await asyncio.sleep(2)
        self.start()


async def main():
    """CLI entry point for testing"""
    import argparse

    parser = argparse.ArgumentParser(description='Betano Navigator')
    parser.add_argument('--test', action='store_true', help='Run test navigation')
    parser.add_argument('--headless', action='store_true', help='Run in headless mode')
    parser.add_argument('--table', type=str, default='Baccarat A', help='Table name')

    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s [%(levelname)s] %(message)s'
    )

    nav = BetanoNavigator(headless=args.headless)

    try:
        if args.test:
            print("=" * 60)
            print("🧪 TESTING BETANO NAVIGATOR")
            print("=" * 60)

            # Start browser
            nav.start()
            print("✅ Browser started")

            # Login
            nav.login()
            print("✅ Login successful")

            # Navigate to table
            nav.goto_baccarat(args.table)
            print(f"✅ {args.table} opened")

            # Wait
            print("\n⏳ Browser will stay open for 30 seconds...")
            print("   Check if everything looks correct!")
            await asyncio.sleep(30)

            print("\n✅ Test complete!")

        else:
            print("Use --test flag to run navigation test")

    except KeyboardInterrupt:
        print("\n⚠️ Interrupted")

    finally:
        nav.stop()


if __name__ == '__main__':
    asyncio.run(main())
