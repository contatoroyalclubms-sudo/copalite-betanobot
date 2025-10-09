"""
🤖 AUTO BETTING SYSTEM
Sistema completo de automação de apostas para Baccarat
Integra descoberta de seletores, análise de padrões e gestão Kelly
"""

import asyncio
import logging
import json
import yaml
from typing import Dict, Optional, List, Tuple
from pathlib import Path
from datetime import datetime, timedelta
import traceback
import random

from playwright.async_api import async_playwright, Browser, BrowserContext, Page
import pandas as pd

# Importar módulos do sistema
from selector_discovery import SelectorDiscovery
from pattern_analyzer import PatternAnalyzer, GameResult
from kelly_manager import KellyManager

class AutoBettingSystem:
    """Sistema principal de automação de apostas em Baccarat"""
    
    def __init__(self, config_path: str = "config/config.yaml"):
        self.config = self._load_config(config_path)
        self.logger = self._setup_logging()
        
        # Componentes do sistema
        self.selector_discovery: Optional[SelectorDiscovery] = None
        self.pattern_analyzer = PatternAnalyzer(max_history=500)
        self.kelly_manager = KellyManager(
            initial_bankroll=self.config['betting']['initial_bankroll'],
            config=self.config['risk_management']
        )
        
        # Playwright componentes
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        
        # Estado do sistema
        self.is_running = False
        self.is_logged_in = False
        self.current_platform = self.config['platform']['primary']
        self.selectors: Dict = {}
        
        # Métricas de monitoramento
        self.last_game_check = None
        self.monitoring_errors = 0
        self.max_monitoring_errors = 10
        
        # Controle de sessão
        self.session_id: Optional[str] = None
        self.start_time: Optional[datetime] = None
        
        self.logger.info("🤖 AutoBetting System inicializado")
    
    def _load_config(self, config_path: str) -> Dict:
        """Carrega configuração do sistema"""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
            return config
        except Exception as e:
            # Configuração padrão se arquivo não existir
            return {
                'platform': {'primary': 'betano'},
                'betting': {'initial_bankroll': 1000.0},
                'risk_management': {'daily_loss_limit': 200.0},
                'browser': {'headless': False}
            }
    
    def _setup_logging(self) -> logging.Logger:
        """Configura sistema de logging"""
        logger = logging.getLogger("AutoBettingSystem")
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            # Console handler
            console_handler = logging.StreamHandler()
            console_formatter = logging.Formatter(
                '%(asctime)s - %(levelname)s - %(message)s'
            )
            console_handler.setFormatter(console_formatter)
            logger.addHandler(console_handler)
            
            # File handler
            log_dir = Path("logs")
            log_dir.mkdir(exist_ok=True)
            
            file_handler = logging.FileHandler(
                log_dir / f"auto_betting_{datetime.now().strftime('%Y%m%d')}.log",
                encoding='utf-8'
            )
            file_formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            file_handler.setFormatter(file_formatter)
            logger.addHandler(file_handler)
        
        return logger
    
    async def initialize_browser(self) -> bool:
        """Inicializa conexão com Chrome Debug"""
        try:
            self.logger.info("🌐 Conectando ao Chrome Debug...")
            
            playwright = await async_playwright().start()
            
            # Conectar ao Chrome Debug na porta 9222
            try:
                self.browser = await playwright.chromium.connect_over_cdp(
                    "http://localhost:9222"
                )
                self.logger.info("✅ Conectado ao Chrome Debug existente")
                
                # Usar contexto existente (primeira aba disponível)
                contexts = self.browser.contexts
                if contexts:
                    self.context = contexts[0]
                    pages = self.context.pages
                    if pages:
                        self.page = pages[0]
                    else:
                        self.page = await self.context.new_page()
                else:
                    # Criar novo contexto se necessário
                    self.context = await self.browser.new_context()
                    self.page = await self.context.new_page()
                    
            except Exception as e:
                self.logger.warning(f"⚠️ Não foi possível conectar ao Chrome Debug: {e}")
                self.logger.info("🌐 Iniciando navegador Playwright como fallback...")
                
                browser_config = self.config.get('browser', {})
                
                self.browser = await playwright.chromium.launch(
                    headless=browser_config.get('headless', False),
                    slow_mo=browser_config.get('slow_mo', 500),
                    args=[
                        '--disable-blink-features=AutomationControlled',
                        '--disable-web-security',
                        '--disable-features=VizDisplayCompositor'
                    ]
                )
                
                # Criar contexto com configurações anti-detecção
                self.context = await self.browser.new_context(
                    viewport={'width': 1920, 'height': 1080},
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                    locale='pt-BR',
                    timezone_id='America/Sao_Paulo'
                )
                self.page = await self.context.new_page()
            
            # Adicionar scripts anti-detecção se for contexto novo
            if not hasattr(self, 'page') or self.page is None:
                if self.context:
                    await self.context.add_init_script("""
                        Object.defineProperty(navigator, 'webdriver', {
                            get: () => undefined,
                        });
                        
                        window.chrome = {
                            runtime: {},
                        };
                    """)
                
                self.page = await self.context.new_page()
            
            # Configurar timeouts
            if self.page:
                self.page.set_default_timeout(30000)
                self.page.set_default_navigation_timeout(30000)
            
            self.logger.info("✅ Navegador inicializado com sucesso")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao inicializar navegador: {e}")
            return False
    
    async def login_to_platform(self) -> bool:
        """Realiza login na plataforma configurada"""
        try:
            self.logger.info(f"🔐 Fazendo login na {self.current_platform}...")
            
            # Navegar para a plataforma
            platform_url = self.config['platform']['urls'][self.current_platform]
            await self.page.goto(platform_url)
            await self.page.wait_for_load_state('networkidle')
            
            # Descobrir seletores se necessário
            if not self.selectors:
                await self._discover_selectors()
            
            # Procurar e clicar no botão de login
            login_selectors = [
                self.selectors.get('login', {}).get('login_button'),
                'button:has-text("Entrar")',
                'a:has-text("Login")',
                '[data-testid="login-button"]',
                '.login-btn'
            ]
            
            login_button = None
            for selector in login_selectors:
                if selector:
                    try:
                        login_button = await self.page.query_selector(selector)
                        if login_button:
                            break
                    except:
                        continue
            
            if login_button:
                await login_button.click()
                await self.page.wait_for_timeout(2000)
            
            # Preencher credenciais
            credentials = self.config['platform']['credentials']
            
            # Campo de usuário/email
            username_selectors = [
                self.selectors.get('login', {}).get('username_input'),
                'input[type="email"]',
                'input[name="email"]', 
                'input[name="username"]',
                '#email', '#username'
            ]
            
            username_field = None
            for selector in username_selectors:
                if selector:
                    try:
                        username_field = await self.page.query_selector(selector)
                        if username_field:
                            break
                    except:
                        continue
            
            if username_field:
                await username_field.fill(credentials['username'])
                await self.page.wait_for_timeout(1000)
            
            # Campo de senha
            password_selectors = [
                self.selectors.get('login', {}).get('password_input'),
                'input[type="password"]',
                'input[name="password"]',
                '#password'
            ]
            
            password_field = None
            for selector in password_selectors:
                if selector:
                    try:
                        password_field = await self.page.query_selector(selector)
                        if password_field:
                            break
                    except:
                        continue
            
            if password_field:
                await password_field.fill(credentials['password'])
                await self.page.wait_for_timeout(1000)
            
            # Submeter formulário
            submit_selectors = [
                'button[type="submit"]',
                'input[type="submit"]',
                'button:has-text("Entrar")',
                'button:has-text("Login")'
            ]
            
            submit_button = None
            for selector in submit_selectors:
                try:
                    submit_button = await self.page.query_selector(selector)
                    if submit_button:
                        break
                except:
                    continue
            
            if submit_button:
                await submit_button.click()
                await self.page.wait_for_timeout(3000)
            
            # Verificar se login foi bem-sucedido
            await self._verify_login()
            
            if self.is_logged_in:
                self.logger.info("✅ Login realizado com sucesso")
                return True
            else:
                self.logger.error("❌ Falha no login")
                return False
                
        except Exception as e:
            self.logger.error(f"❌ Erro durante login: {e}")
            return False
    
    async def _verify_login(self) -> None:
        """Verifica se o login foi bem-sucedido"""
        try:
            # Procurar indicadores de login bem-sucedido
            success_indicators = [
                'text="Sair"',
                'text="Logout"',
                '[data-testid="user-menu"]',
                '.user-balance',
                '.account-info'
            ]
            
            for indicator in success_indicators:
                try:
                    element = await self.page.query_selector(indicator)
                    if element:
                        self.is_logged_in = True
                        return
                except:
                    continue
            
            # Verificar se ainda estamos na página de login
            login_indicators = [
                'input[type="password"]',
                'text="Entrar"',
                'text="Login"'
            ]
            
            for indicator in login_indicators:
                try:
                    element = await self.page.query_selector(indicator)
                    if element:
                        self.is_logged_in = False
                        return
                except:
                    continue
            
            # Se chegou aqui, assumir que está logado
            self.is_logged_in = True
            
        except Exception as e:
            self.logger.error(f"Erro ao verificar login: {e}")
            self.is_logged_in = False
    
    async def _discover_selectors(self) -> None:
        """Descobre seletores da página atual"""
        try:
            self.logger.info("🔍 Descobrindo seletores...")
            
            self.selector_discovery = SelectorDiscovery(self.page, self.current_platform)
            self.selectors = await self.selector_discovery.discover_all_selectors()
            
            self.logger.info(f"✅ {len(self.selectors)} categorias de seletores descobertas")
            
        except Exception as e:
            self.logger.error(f"Erro na descoberta de seletores: {e}")
            # Carregar seletores padrão
            await self._load_default_selectors()
    
    async def _load_default_selectors(self) -> None:
        """Carrega seletores padrão do arquivo de configuração"""
        try:
            selectors_path = Path("config/selectors.json")
            if selectors_path.exists():
                with open(selectors_path, 'r', encoding='utf-8') as f:
                    all_selectors = json.load(f)
                    self.selectors = all_selectors.get(self.current_platform, {})
                    self.logger.info("✅ Seletores padrão carregados")
            else:
                self.selectors = {}
                self.logger.warning("⚠️ Arquivo de seletores não encontrado")
        except Exception as e:
            self.logger.error(f"Erro ao carregar seletores padrão: {e}")
            self.selectors = {}
    
    async def navigate_to_baccarat(self) -> bool:
        """Navega para o jogo de Baccarat"""
        try:
            self.logger.info("🎯 Navegando para Baccarat...")
            
            # Sequência de navegação: Casino -> Live -> Baccarat
            navigation_steps = [
                {
                    'selectors': [
                        self.selectors.get('navigation', {}).get('casino_menu'),
                        'a:has-text("Casino")',
                        'button:has-text("Casino")',
                        '[href*="casino"]'
                    ],
                    'wait_text': 'casino'
                },
                {
                    'selectors': [
                        self.selectors.get('navigation', {}).get('live_menu'),
                        'a:has-text("Ao Vivo")',
                        'a:has-text("Live")',
                        'button:has-text("Live")',
                        '[href*="live"]'
                    ],
                    'wait_text': 'live'
                },
                {
                    'selectors': [
                        self.selectors.get('navigation', {}).get('baccarat_menu'),
                        'a:has-text("Baccarat")',
                        'button:has-text("Baccarat")',
                        '[data-game="baccarat"]'
                    ],
                    'wait_text': 'baccarat'
                }
            ]
            
            for step in navigation_steps:
                element = None
                for selector in step['selectors']:
                    if selector:
                        try:
                            element = await self.page.query_selector(selector)
                            if element:
                                break
                        except:
                            continue
                
                if element:
                    await element.click()
                    await self.page.wait_for_timeout(2000)
                else:
                    self.logger.warning(f"⚠️ Não foi possível encontrar elemento para: {step['wait_text']}")
            
            # Aguardar carregamento do jogo
            await self.page.wait_for_timeout(5000)
            
            # Verificar se chegamos ao Baccarat
            baccarat_indicators = [
                'text="Banker"',
                'text="Player"', 
                'text="Tie"',
                '.baccarat-table',
                '[data-game="baccarat"]'
            ]
            
            for indicator in baccarat_indicators:
                try:
                    element = await self.page.query_selector(indicator)
                    if element:
                        self.logger.info("✅ Navegação para Baccarat concluída")
                        return True
                except:
                    continue
            
            self.logger.warning("⚠️ Não foi possível confirmar chegada ao Baccarat")
            return False
            
        except Exception as e:
            self.logger.error(f"❌ Erro na navegação para Baccarat: {e}")
            return False
    
    async def monitor_game_state(self) -> Optional[Dict]:
        """Monitora o estado atual do jogo"""
        try:
            # Verificar se o jogo está em andamento
            timer_selectors = [
                self.selectors.get('game_interface', {}).get('betting_timer'),
                '.betting-timer',
                '.countdown',
                '[data-testid="timer"]'
            ]
            
            timer_element = None
            for selector in timer_selectors:
                if selector:
                    try:
                        timer_element = await self.page.query_selector(selector)
                        if timer_element:
                            break
                    except:
                        continue
            
            betting_time_left = 0
            if timer_element:
                try:
                    timer_text = await timer_element.text_content()
                    if timer_text and timer_text.isdigit():
                        betting_time_left = int(timer_text)
                except:
                    pass
            
            # Obter último resultado se disponível
            result_selectors = [
                self.selectors.get('game_interface', {}).get('game_result'),
                '.game-result',
                '.last-result',
                '[data-testid="result"]'
            ]
            
            last_result = None
            for selector in result_selectors:
                if selector:
                    try:
                        result_element = await self.page.query_selector(selector)
                        if result_element:
                            result_text = await result_element.text_content()
                            if result_text:
                                if 'banker' in result_text.lower() or 'b' == result_text.strip().lower():
                                    last_result = GameResult.BANKER
                                elif 'player' in result_text.lower() or 'p' == result_text.strip().lower():
                                    last_result = GameResult.PLAYER
                                elif 'tie' in result_text.lower() or 't' == result_text.strip().lower():
                                    last_result = GameResult.TIE
                            break
                    except:
                        continue
            
            # Obter saldo se disponível
            balance_selectors = [
                self.selectors.get('game_info', {}).get('balance'),
                '.balance .amount',
                '.wallet-balance',
                '[data-testid="balance"]'
            ]
            
            current_balance = None
            for selector in balance_selectors:
                if selector:
                    try:
                        balance_element = await self.page.query_selector(selector)
                        if balance_element:
                            balance_text = await balance_element.text_content()
                            if balance_text:
                                # Extrair número do texto
                                import re
                                balance_match = re.search(r'[\d,]+\.?\d*', balance_text.replace(',', ''))
                                if balance_match:
                                    current_balance = float(balance_match.group())
                            break
                    except:
                        continue
            
            return {
                'betting_time_left': betting_time_left,
                'last_result': last_result,
                'current_balance': current_balance,
                'timestamp': datetime.now().isoformat(),
                'can_bet': betting_time_left > 5  # Pelo menos 5 segundos para apostar
            }
            
        except Exception as e:
            self.logger.error(f"Erro ao monitorar estado do jogo: {e}")
            self.monitoring_errors += 1
            return None
    
    async def place_bet(self, bet_type: str, amount: float) -> bool:
        """Executa uma aposta na interface"""
        try:
            self.logger.info(f"🎲 Executando aposta: {bet_type} ${amount}")
            
            # Selecionar ficha primeiro
            chip_selectors = self.selectors.get('betting', {}).get('chips', {})
            
            # Encontrar ficha mais próxima do valor
            available_chips = [1, 2, 5, 10, 25, 50, 100, 250, 500]
            best_chip = min(available_chips, key=lambda x: abs(x - amount))
            
            chip_selector = chip_selectors.get(f'chip_{best_chip}')
            
            if chip_selector:
                try:
                    chip_element = await self.page.query_selector(chip_selector)
                    if chip_element:
                        await chip_element.click()
                        await self.page.wait_for_timeout(500)
                except Exception as e:
                    self.logger.warning(f"Erro ao selecionar ficha: {e}")
            
            # Clicar no botão de aposta correspondente
            bet_selectors = {
                'banker': [
                    self.selectors.get('betting', {}).get('banker_button'),
                    '.bet-banker',
                    'button:has-text("Banker")',
                    '[data-bet="banker"]'
                ],
                'player': [
                    self.selectors.get('betting', {}).get('player_button'),
                    '.bet-player', 
                    'button:has-text("Player")',
                    '[data-bet="player"]'
                ],
                'tie': [
                    self.selectors.get('betting', {}).get('tie_button'),
                    '.bet-tie',
                    'button:has-text("Tie")',
                    '[data-bet="tie"]'
                ]
            }
            
            bet_button = None
            for selector in bet_selectors.get(bet_type, []):
                if selector:
                    try:
                        bet_button = await self.page.query_selector(selector)
                        if bet_button:
                            break
                    except:
                        continue
            
            if bet_button:
                # Calcular quantos cliques necessários
                clicks_needed = max(1, int(amount / best_chip))
                
                for _ in range(min(clicks_needed, 10)):  # Máximo 10 cliques
                    await bet_button.click()
                    await self.page.wait_for_timeout(200)
                
                self.logger.info(f"✅ Aposta executada: {bet_type} ${amount}")
                return True
            else:
                self.logger.error(f"❌ Botão de aposta não encontrado para: {bet_type}")
                return False
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao executar aposta: {e}")
            return False
    
    async def wait_for_round_completion(self) -> Optional[GameResult]:
        """Aguarda o fim da rodada e retorna o resultado"""
        try:
            self.logger.info("⏳ Aguardando fim da rodada...")
            
            # Aguardar até não haver mais apostas
            while True:
                game_state = await self.monitor_game_state()
                if not game_state or game_state['betting_time_left'] == 0:
                    break
                await asyncio.sleep(1)
            
            # Aguardar resultado (máximo 30 segundos)
            for _ in range(30):
                await asyncio.sleep(1)
                
                result_selectors = [
                    '.game-result',
                    '.last-result', 
                    '[data-testid="result"]'
                ]
                
                for selector in result_selectors:
                    try:
                        result_element = await self.page.query_selector(selector)
                        if result_element:
                            result_text = await result_element.text_content()
                            if result_text:
                                text_lower = result_text.lower()
                                if 'banker' in text_lower or text_lower.strip() == 'b':
                                    return GameResult.BANKER
                                elif 'player' in text_lower or text_lower.strip() == 'p':
                                    return GameResult.PLAYER
                                elif 'tie' in text_lower or text_lower.strip() == 't':
                                    return GameResult.TIE
                    except:
                        continue
            
            self.logger.warning("⚠️ Não foi possível detectar resultado da rodada")
            return None
            
        except Exception as e:
            self.logger.error(f"Erro ao aguardar resultado: {e}")
            return None
    
    async def run_automation_cycle(self) -> None:
        """Executa um ciclo completo de automação"""
        try:
            # Monitorar estado do jogo
            game_state = await self.monitor_game_state()
            
            if not game_state:
                await asyncio.sleep(2)
                return
            
            # Verificar se podemos apostar
            if not game_state['can_bet']:
                await asyncio.sleep(1)
                return
            
            # Se há um resultado novo, adicionar ao analyzer
            if game_state['last_result'] and game_state['last_result'] != self.last_game_check:
                round_number = len(self.pattern_analyzer.game_history) + 1
                self.pattern_analyzer.add_game_result(
                    game_state['last_result'],
                    round_number,
                    game_state['timestamp']
                )
                self.last_game_check = game_state['last_result']
                
                self.logger.info(f"📊 Resultado adicionado: {game_state['last_result'].value}")
            
            # Fazer análise e decidir aposta
            if len(self.pattern_analyzer.game_history) < 5:
                # Muito poucos dados, aguardar
                await asyncio.sleep(2)
                return
            
            # Obter predição
            prediction = self.pattern_analyzer.predict_next_result()
            
            if prediction.confidence < 0.55:
                # Confiança muito baixa, não apostar
                self.logger.info(f"⏸️ Confiança baixa ({prediction.confidence:.1%}), aguardando...")
                await asyncio.sleep(2)
                return
            
            # Calcular tamanho da aposta
            bet_type = prediction.next_result.value.lower()
            bet_size, kelly_info = self.kelly_manager.calculate_bet_size(
                bet_type, prediction.confidence
            )
            
            if bet_size <= 0:
                self.logger.info(f"💤 Sem edge ou protegido: {kelly_info.get('status')}")
                await asyncio.sleep(2)
                return
            
            # Executar aposta
            bet_success = await self.place_bet(bet_type, bet_size)
            
            if bet_success:
                # Registrar aposta no Kelly Manager
                odds = self.config.get('risk_management', {}).get('odds', {}).get(bet_type, 2.0)
                bet_id = self.kelly_manager.place_bet(bet_type, bet_size, odds, prediction.confidence)
                
                self.logger.info(f"🎯 Aposta registrada: {bet_id}")
                
                # Aguardar resultado
                actual_result = await self.wait_for_round_completion()
                
                if actual_result:
                    # Resolver aposta
                    if actual_result.value.lower() == bet_type:
                        result = "win"
                    elif actual_result == GameResult.TIE:
                        result = "push"
                    else:
                        result = "loss"
                    
                    resolution = self.kelly_manager.resolve_bet(bet_id, result)
                    
                    self.logger.info(
                        f"🏁 Rodada finalizada: {actual_result.value} - {result.upper()} - "
                        f"P&L: ${resolution['profit_loss']:.2f}"
                    )
            
            # Pequena pausa entre ciclos
            await asyncio.sleep(1)
            
        except Exception as e:
            self.logger.error(f"Erro no ciclo de automação: {e}")
            await asyncio.sleep(5)
    
    async def start_automation(self) -> None:
        """Inicia o sistema de automação completo"""
        try:
            self.logger.info("🚀 Iniciando sistema de automação...")
            self.is_running = True
            self.start_time = datetime.now()
            
            # Inicializar sessão Kelly
            self.session_id = self.kelly_manager.start_session()
            
            # Loop principal
            while self.is_running:
                try:
                    await self.run_automation_cycle()
                    
                    # Verificar condições de parada
                    if self.kelly_manager.is_protected:
                        self.logger.warning(f"🛑 Sistema protegido: {self.kelly_manager.protection_reason}")
                        break
                    
                    if self.monitoring_errors >= self.max_monitoring_errors:
                        self.logger.error("🛑 Muitos erros de monitoramento, parando sistema")
                        break
                    
                    # Verificar limite de tempo da sessão
                    if self.start_time and datetime.now() - self.start_time > timedelta(hours=8):
                        self.logger.info("🕐 Limite de tempo da sessão atingido")
                        break
                        
                except KeyboardInterrupt:
                    self.logger.info("👤 Interrupção manual detectada")
                    break
                except Exception as e:
                    self.logger.error(f"Erro no loop principal: {e}")
                    await asyncio.sleep(10)
            
            # Finalizar sessão
            if self.session_id:
                session_summary = self.kelly_manager.end_session()
                self.logger.info(f"📈 Sessão finalizada: {session_summary}")
            
            self.is_running = False
            self.logger.info("🏁 Automação finalizada")
            
        except Exception as e:
            self.logger.error(f"❌ Erro crítico na automação: {e}")
            self.logger.error(traceback.format_exc())
    
    async def stop_automation(self) -> None:
        """Para o sistema de automação"""
        self.logger.info("🛑 Parando automação...")
        self.is_running = False
    
    async def cleanup(self) -> None:
        """Limpa recursos do sistema"""
        try:
            if self.page:
                await self.page.close()
            if self.context:
                await self.context.close()
            if self.browser:
                await self.browser.close()
            
            self.logger.info("🧹 Recursos limpos")
            
        except Exception as e:
            self.logger.error(f"Erro na limpeza: {e}")
    
    async def run_complete_system(self) -> None:
        """Executa o sistema completo do início ao fim"""
        try:
            # 1. Inicializar navegador
            if not await self.initialize_browser():
                return
            
            # 2. Fazer login
            if not await self.login_to_platform():
                return
            
            # 3. Navegar para Baccarat
            if not await self.navigate_to_baccarat():
                return
            
            # 4. Iniciar automação
            await self.start_automation()
            
        except Exception as e:
            self.logger.error(f"❌ Erro no sistema completo: {e}")
        finally:
            await self.cleanup()


# Função principal para executar o sistema
async def main():
    """Função principal do sistema"""
    system = AutoBettingSystem()
    
    try:
        await system.run_complete_system()
    except KeyboardInterrupt:
        print("\n👤 Sistema interrompido pelo usuário")
        await system.stop_automation()
    except Exception as e:
        print(f"❌ Erro crítico: {e}")
    finally:
        await system.cleanup()


if __name__ == "__main__":
    print("🤖 SISTEMA DE AUTOMAÇÃO BACCARAT")
    print("================================")
    print("Pressione Ctrl+C para parar")
    print()
    
    asyncio.run(main())
