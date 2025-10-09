"""
Teste de navegação na plataforma Betano usando Playwright
Verifica o processo de login e navegação até as mesas de Baccarat
"""

import asyncio
from playwright.async_api import async_playwright
import logging
import os
from dotenv import load_dotenv
import time

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s'
)
logger = logging.getLogger(__name__)

# Carregar variáveis de ambiente
load_dotenv()

class BetanoNavigationTester:
    """Testa navegação na Betano"""
    
    def __init__(self):
        self.email = os.getenv("BETANO_EMAIL") or "Artnerleo@gmail.com"
        self.password = os.getenv("BETANO_PASSWORD") or "Leo22#22"
        self.url = "https://www.betano.bet.br/"
        self.playwright = None
        self.browser = None
        self.page = None
        
    async def setup(self):
        """Configura o navegador"""
        logger.info("🚀 Iniciando navegador de teste...")
        
        self.playwright = await async_playwright().start()
        
        # Configurações anti-detecção
        browser_args = [
            '--disable-blink-features=AutomationControlled',
            '--exclude-switches=enable-automation',
            '--disable-dev-shm-usage',
            '--no-sandbox',
        ]
        
        self.browser = await self.playwright.chromium.launch(
            headless=False,  # Mostrar navegador para debug
            args=browser_args
        )
        
        context = await self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            locale='pt-BR',
            timezone_id='America/Sao_Paulo',
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        
        # Anti-detecção
        await context.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
            window.chrome = {runtime: {}};
        """)
        
        self.page = await context.new_page()
        logger.info("✅ Navegador configurado")
        
    async def human_delay(self, min_sec=1, max_sec=3):
        """Simula delay humano"""
        import random
        delay = random.uniform(min_sec, max_sec)
        await asyncio.sleep(delay)
        return delay
    
    async def test_login(self):
        """Testa o processo de login"""
        logger.info("🔐 Testando login...")
        
        try:
            # Navegar para a página principal
            await self.page.goto(self.url)
            await self.human_delay()
            
            # Salvar screenshot inicial
            await self.page.screenshot(path="logs/betano_home.png")
            logger.info("📸 Screenshot: betano_home.png")
            
            # Procurar botão de login (ENTRAR)
            logger.info("🔍 Procurando botão de login...")
            
            # Tentar diversos seletores para o botão de login
            login_selectors = [
                "//button[text()='ENTRAR']",
                "//button[contains(text(), 'Entrar')]",
                "text=Entrar",
                "[data-testid='header-login-button']",
                ".login-button"
            ]
            
            login_button = None
            for selector in login_selectors:
                try:
                    if selector.startswith("//"):
                        login_button = await self.page.wait_for_selector(selector, timeout=3000)
                    else:
                        login_button = await self.page.query_selector(selector)
                    if login_button:
                        logger.info(f"✅ Botão de login encontrado com seletor: {selector}")
                        break
                except Exception:
                    continue
            
            if not login_button:
                logger.error("❌ Botão de login não encontrado")
                await self.page.screenshot(path="logs/login_button_not_found.png")
                return False
            
            # Clicar no botão de login
            await login_button.click()
            await self.human_delay()
            
            # Verificar se há iframe
            iframe_selector = "iframe[id='iframe-modal']"
            try:
                iframe = await self.page.wait_for_selector(iframe_selector, timeout=5000)
                if iframe:
                    logger.info("✅ Iframe de login encontrado, alternando para ele")
                    frame = await iframe.content_frame()
                    if frame:
                        # Continuar com o frame
                        self.page = frame
                        await self.human_delay(1, 2)
            except Exception as e:
                logger.warning(f"⚠️ Nenhum iframe encontrado: {e}")
                # Continuar sem mudar para iframe
            
            # Salvar screenshot do formulário de login
            await self.page.screenshot(path="logs/login_form.png")
            logger.info("📸 Screenshot: login_form.png")
            
            # Procurar campo de email
            email_selectors = [
                'input[type="email"]',
                'input[name="email"]',
                'input[name="username"]',
                'textbox[name="email"]'
            ]
            
            email_field = None
            for selector in email_selectors:
                try:
                    email_field = await self.page.wait_for_selector(selector, timeout=3000)
                    if email_field:
                        logger.info(f"✅ Campo de email encontrado com seletor: {selector}")
                        break
                except Exception:
                    continue
            
            if not email_field:
                logger.error("❌ Campo de email não encontrado")
                await self.page.screenshot(path="logs/email_field_not_found.png")
                return False
            
            # Preencher email
            await email_field.fill(self.email)
            await self.human_delay()
            
            # Procurar campo de senha
            password_selectors = [
                'input[type="password"]',
                'input[name="password"]',
                'input[name="Senha"]',
                'textbox[name="Senha"]'
            ]
            
            password_field = None
            for selector in password_selectors:
                try:
                    password_field = await self.page.wait_for_selector(selector, timeout=3000)
                    if password_field:
                        logger.info(f"✅ Campo de senha encontrado com seletor: {selector}")
                        break
                except Exception:
                    continue
            
            if not password_field:
                logger.error("❌ Campo de senha não encontrado")
                await self.page.screenshot(path="logs/password_field_not_found.png")
                return False
            
            # Preencher senha
            await password_field.fill(self.password)
            await self.human_delay()
            
            # Procurar botão de submit
            submit_selectors = [
                "button[type='submit']",
                "button.submit",
                "//button[text()='INICIAR SESSÃO']",
                "//button[contains(text(), 'Entrar')]"
            ]
            
            submit_button = None
            for selector in submit_selectors:
                try:
                    if selector.startswith("//"):
                        submit_button = await self.page.wait_for_selector(selector, timeout=3000)
                    else:
                        submit_button = await self.page.query_selector(selector)
                    if submit_button:
                        logger.info(f"✅ Botão de submit encontrado com seletor: {selector}")
                        break
                except Exception:
                    continue
            
            if not submit_button:
                logger.error("❌ Botão de submit não encontrado")
                await self.page.screenshot(path="logs/submit_button_not_found.png")
                return False
            
            # Clicar no botão de submit
            await submit_button.click()
            await self.human_delay(5, 8)
            
            # Verificar se login foi bem sucedido
            await self.page.screenshot(path="logs/after_login.png")
            logger.info("📸 Screenshot: after_login.png")
            
            # Tentar verificar se estamos logados
            success_indicators = [
                ".user-menu", 
                ".account-balance", 
                "[data-testid='user-menu']",
                ".logged-in",
                ".saldo",
                ".balance"
            ]
            
            logged_in = False
            for indicator in success_indicators:
                try:
                    element = await self.page.query_selector(indicator)
                    if element:
                        logger.info(f"✅ Login bem-sucedido! Indicador encontrado: {indicator}")
                        logged_in = True
                        break
                except Exception:
                    continue
            
            if not logged_in:
                if "login" not in self.page.url:
                    logger.info("🤔 Não encontramos indicadores de login, mas parece que avançamos da página de login")
                    logged_in = True
                else:
                    logger.error("❌ Login falhou")
                    return False
            
            return logged_in
            
        except Exception as e:
            logger.error(f"❌ Erro no teste de login: {e}")
            await self.page.screenshot(path="logs/login_error.png")
            return False
    
    async def test_navigate_to_baccarat(self):
        """Testa navegação até mesas de Baccarat"""
        logger.info("🎮 Navegando para Baccarat...")
        
        try:
            # Tentar navegação direta para Baccarat
            logger.info("🔍 Tentando URL direta para Baccarat...")
            await self.page.goto("https://www.betano.bet.br/casino/live/games/baccarat-a/")
            await self.human_delay(3, 5)
            
            await self.page.screenshot(path="logs/baccarat_direct.png")
            logger.info("📸 Screenshot: baccarat_direct.png")
            
            # Verificar se carregou mesa de Baccarat
            game_indicators = [
                "iframe[src*='evolution']",
                ".game-iframe",
                "[data-game-name*='Baccarat']"
            ]
            
            game_found = False
            for indicator in game_indicators:
                try:
                    element = await self.page.query_selector(indicator)
                    if element:
                        logger.info(f"✅ Mesa de Baccarat encontrada! Indicador: {indicator}")
                        game_found = True
                        break
                except Exception:
                    continue
            
            if not game_found:
                logger.warning("⚠️ Não conseguimos confirmar que estamos na mesa de Baccarat")
                
                # Tentar método alternativo - ir para casino ao vivo
                logger.info("🔄 Tentando método alternativo: Casino ao vivo...")
                await self.page.goto("https://www.betano.bet.br/casino/live/")
                await self.human_delay(3, 5)
                
                # Tentar encontrar Baccarat na lista de jogos
                baccarat_selectors = [
                    "[data-game-name*='Baccarat']",
                    "text=Baccarat",
                    "a:has-text('Baccarat')"
                ]
                
                baccarat_link = None
                for selector in baccarat_selectors:
                    try:
                        baccarat_link = await self.page.query_selector(selector)
                        if baccarat_link:
                            logger.info(f"✅ Link para Baccarat encontrado com seletor: {selector}")
                            break
                    except Exception:
                        continue
                
                if not baccarat_link:
                    logger.error("❌ Não conseguimos encontrar Baccarat no casino ao vivo")
                    await self.page.screenshot(path="logs/baccarat_not_found.png")
                    return False
                
                # Clicar no link para Baccarat
                await baccarat_link.click()
                await self.human_delay(3, 5)
                
                await self.page.screenshot(path="logs/baccarat_alternative.png")
                logger.info("📸 Screenshot: baccarat_alternative.png")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Erro ao navegar para Baccarat: {e}")
            await self.page.screenshot(path="logs/baccarat_error.png")
            return False
    
    async def cleanup(self):
        """Encerra navegador"""
        if self.browser:
            await self.browser.close()
        
        if self.playwright:
            await self.playwright.stop()
        
        logger.info("✅ Teste finalizado")

async def main():
    """Função principal"""
    logger.info("=" * 60)
    logger.info("🧪 TESTE DE NAVEGAÇÃO BETANO")
    logger.info("=" * 60)
    
    tester = BetanoNavigationTester()
    
    try:
        await tester.setup()
        
        # Testar login
        login_success = await tester.test_login()
        
        if login_success:
            logger.info("✅ Teste de login: SUCESSO")
            
            # Testar navegação para Baccarat
            baccarat_success = await tester.test_navigate_to_baccarat()
            
            if baccarat_success:
                logger.info("✅ Teste de navegação para Baccarat: SUCESSO")
            else:
                logger.error("❌ Teste de navegação para Baccarat: FALHA")
        else:
            logger.error("❌ Teste de login: FALHA")
        
    except Exception as e:
        logger.error(f"❌ Erro nos testes: {e}")
    finally:
        await tester.cleanup()

if __name__ == "__main__":
    # Criar diretório de logs se não existir
    if not os.path.exists("logs"):
        os.makedirs("logs")
    
    asyncio.run(main())
