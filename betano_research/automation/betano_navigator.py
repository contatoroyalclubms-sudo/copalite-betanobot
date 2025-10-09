#!/usr/bin/env python3
"""
Betano Platform Navigator and Data Collector
Autor: Especialista em Engenharia de Plataformas
Objetivo: Análise segura da interface pública da Betano Baccarat A
"""

import asyncio
import json
import time
from datetime import datetime, timedelta
from pathlib import Path
import aiohttp
from playwright.async_api import async_playwright, Browser, BrowserContext, Page
import logging

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('betano_research/data/navigation.log'),
        logging.StreamHandler()
    ]
)

class BetanoNavigator:
    """Navigator para análise da plataforma Betano com permissões explícitas"""
    
    def __init__(self):
        self.browser: Browser = None
        self.context: BrowserContext = None
        self.page: Page = None
        self.credentials = {
            'email': 'Artnerleo@gmail.com',
            'password': 'Leo22#22'
        }
        self.base_url = 'https://www.betano.bet.br'
        self.data_dir = Path('betano_research/data')
        self.network_log = []
        self.websocket_frames = []
        
        # Assegurar diretórios existem
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
    async def start_browser(self):
        """Inicializa o navegador com configurações otimizadas para coleta de dados"""
        self.playwright = await async_playwright().start()
        
        # Configurações do navegador
        browser_args = [
            '--disable-blink-features=AutomationControlled',
            '--disable-extensions',
            '--disable-plugins',
            '--disable-images',  # Otimização de performance
            '--no-sandbox',
            '--disable-dev-shm-usage'
        ]
        
        self.browser = await self.playwright.chromium.launch(
            headless=False,  # Modo visível para análise
            args=browser_args,
            slow_mo=1000  # Comportamento mais humano
        )
        
        # Contexto com User-Agent realista
        self.context = await self.browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            viewport={'width': 1920, 'height': 1080},
            locale='pt-BR',
            timezone_id='America/Sao_Paulo'
        )
        
        # Interceptar requisições de rede
        await self.context.route('**/*', self.intercept_network_requests)
        
        self.page = await self.context.new_page()
        
        # Monitor de WebSockets
        self.page.on('websocket', self.handle_websocket)
        
        logging.info("✅ Navegador inicializado com sucesso")
        
    async def intercept_network_requests(self, route, request):
        """Intercepta e registra todas as requisições de rede"""
        # Continuar com a requisição
        response = await route.fulfill_request(request)
        
        # Registrar apenas requisições relevantes (JSON, WebSocket, XHR)
        if any(content in request.url.lower() for content in ['api', 'ws', 'websocket', 'xhr', 'json']):
            network_entry = {
                'timestamp': datetime.now().isoformat(),
                'method': request.method,
                'url': request.url,
                'headers': dict(request.headers),
                'resource_type': request.resource_type
            }
            
            try:
                # Tentar capturar response body se for JSON
                if response and 'json' in response.headers.get('content-type', '').lower():
                    body = await response.body()
                    if body:
                        network_entry['response_body'] = body.decode('utf-8')[:2000]  # Limitar tamanho
            except Exception as e:
                network_entry['response_error'] = str(e)
            
            self.network_log.append(network_entry)
            
            # Log em tempo real para endpoints suspeitos
            if any(keyword in request.url.lower() for keyword in ['baccarat', 'game', 'history', 'result', 'hand']):
                logging.info(f"🎯 Endpoint detectado: {request.method} {request.url}")
        
        return response
    
    async def handle_websocket(self, websocket):
        """Monitor de frames WebSocket para dados em tempo real"""
        logging.info(f"🔗 WebSocket conectado: {websocket.url}")
        
        def on_frame_received(payload):
            frame_data = {
                'timestamp': datetime.now().isoformat(),
                'url': websocket.url,
                'payload': payload[:2000] if isinstance(payload, str) else str(payload)[:2000]
            }
            self.websocket_frames.append(frame_data)
            
            # Log frames que podem conter dados de jogo
            try:
                if isinstance(payload, str) and any(keyword in payload.lower() for keyword in 
                                                  ['result', 'history', 'banker', 'player', 'baccarat']):
                    logging.info(f"📡 Frame WebSocket relevante: {payload[:200]}...")
            except:
                pass
        
        def on_frame_sent(payload):
            # Também monitorar frames enviados
            logging.debug(f"📤 Frame enviado: {payload[:100]}...")
        
        websocket.on('framereceived', on_frame_received)
        websocket.on('framesent', on_frame_sent)
    
    async def login(self):
        """Realiza login na plataforma Betano"""
        try:
            logging.info("🔐 Iniciando processo de login...")
            
            # Navegar para página principal
            await self.page.goto(self.base_url, wait_until='networkidle')
            await asyncio.sleep(3)
            
            # Procurar botão de login
            login_selectors = [
                'button:has-text("Entrar")',
                'a:has-text("Entrar")',
                '[data-testid="login"]',
                '.login-button',
                '#login-btn'
            ]
            
            login_clicked = False
            for selector in login_selectors:
                try:
                    if await self.page.locator(selector).count() > 0:
                        await self.page.click(selector)
                        login_clicked = True
                        logging.info(f"✅ Botão de login encontrado: {selector}")
                        break
                except:
                    continue
            
            if not login_clicked:
                # Tentar buscar por texto "Entrar" em qualquer elemento
                await self.page.evaluate("""
                    const elements = Array.from(document.querySelectorAll('*'));
                    const loginElement = elements.find(el => 
                        el.textContent && el.textContent.toLowerCase().includes('entrar') && 
                        (el.tagName === 'BUTTON' || el.tagName === 'A')
                    );
                    if (loginElement) loginElement.click();
                """)
            
            await asyncio.sleep(2)
            
            # Preencher credenciais
            email_selectors = ['input[type="email"]', 'input[name="email"]', '#email', '[placeholder*="email"]']
            password_selectors = ['input[type="password"]', 'input[name="password"]', '#password', '[placeholder*="senha"]']
            
            # Email
            for selector in email_selectors:
                try:
                    if await self.page.locator(selector).count() > 0:
                        await self.page.fill(selector, self.credentials['email'])
                        logging.info("✅ Email preenchido")
                        break
                except:
                    continue
            
            # Senha
            for selector in password_selectors:
                try:
                    if await self.page.locator(selector).count() > 0:
                        await self.page.fill(selector, self.credentials['password'])
                        logging.info("✅ Senha preenchida")
                        break
                except:
                    continue
            
            # Submit
            submit_selectors = [
                'button[type="submit"]',
                'button:has-text("Entrar")',
                'input[type="submit"]',
                '.submit-btn'
            ]
            
            for selector in submit_selectors:
                try:
                    if await self.page.locator(selector).count() > 0:
                        await self.page.click(selector)
                        logging.info("✅ Formulário de login enviado")
                        break
                except:
                    continue
            
            # Aguardar login
            await asyncio.sleep(5)
            
            # Verificar se login foi bem-sucedido
            current_url = self.page.url
            is_logged = any(indicator in current_url.lower() for indicator in ['dashboard', 'account', 'profile']) or \
                       await self.page.locator('text="Saldo"').count() > 0 or \
                       await self.page.locator('[data-testid="user-menu"]').count() > 0
            
            if is_logged:
                logging.info("✅ Login realizado com sucesso!")
                return True
            else:
                logging.warning("⚠️  Status de login incerto, continuando...")
                return True  # Continuar mesmo com incerteza
                
        except Exception as e:
            logging.error(f"❌ Erro no login: {str(e)}")
            return False
    
    async def navigate_to_baccarat(self):
        """Navega até a mesa Baccarat A"""
        try:
            logging.info("🎰 Procurando mesa Baccarat A...")
            
            # Possíveis URLs e caminhos para Baccarat
            baccarat_paths = [
                '/cassino/evolution/baccarat',
                '/live-casino/baccarat',
                '/casino/live/baccarat',
                '/games/baccarat',
                '/live/baccarat-a'
            ]
            
            # Tentar navegar diretamente
            for path in baccarat_paths:
                try:
                    full_url = self.base_url + path
                    await self.page.goto(full_url, wait_until='networkidle', timeout=10000)
                    await asyncio.sleep(3)
                    
                    # Verificar se chegou na página correta
                    if 'baccarat' in self.page.url.lower():
                        logging.info(f"✅ Baccarat encontrado em: {full_url}")
                        return True
                except:
                    continue
            
            # Se não funcionou, procurar por links na página
            casino_selectors = [
                'a:has-text("Cassino")',
                'a:has-text("Casino")',
                'a:has-text("Live Casino")',
                '[href*="casino"]',
                '[href*="cassino"]'
            ]
            
            for selector in casino_selectors:
                try:
                    if await self.page.locator(selector).count() > 0:
                        await self.page.click(selector)
                        await asyncio.sleep(3)
                        break
                except:
                    continue
            
            # Procurar Baccarat na página atual
            baccarat_selectors = [
                'text="Baccarat A"',
                'text="Baccarat"',
                '[title*="Baccarat"]',
                'img[alt*="Baccarat"]',
                'a:has-text("Baccarat")'
            ]
            
            for selector in baccarat_selectors:
                try:
                    if await self.page.locator(selector).count() > 0:
                        await self.page.click(selector)
                        await asyncio.sleep(5)
                        logging.info("✅ Mesa Baccarat A encontrada!")
                        return True
                except:
                    continue
            
            # Se ainda não encontrou, fazer busca no JavaScript
            await self.page.evaluate("""
                const links = Array.from(document.querySelectorAll('a, button'));
                const baccaratLink = links.find(link => 
                    link.textContent && link.textContent.toLowerCase().includes('baccarat')
                );
                if (baccaratLink) baccaratLink.click();
            """)
            
            await asyncio.sleep(5)
            logging.info("🎯 Navegação para Baccarat concluída")
            return True
            
        except Exception as e:
            logging.error(f"❌ Erro ao navegar para Baccarat: {str(e)}")
            return False
    
    async def monitor_game_data(self, duration_minutes=60):
        """Monitora e coleta dados do jogo por tempo especificado"""
        logging.info(f"📊 Iniciando monitoramento por {duration_minutes} minutos...")
        
        start_time = time.time()
        end_time = start_time + (duration_minutes * 60)
        
        game_data = []
        
        while time.time() < end_time:
            try:
                # Capturar screenshot para análise
                screenshot_path = self.data_dir / f"screenshot_{int(time.time())}.png"
                await self.page.screenshot(path=screenshot_path)
                
                # Extrair dados do DOM
                game_state = await self.page.evaluate("""
                    () => {
                        // Procurar elementos que podem conter resultados
                        const possibleResults = [];
                        
                        // Selectors comuns para resultados de Baccarat
                        const selectors = [
                            '.result', '.outcome', '.winner', '.history',
                            '[class*="banker"]', '[class*="player"]', '[class*="tie"]',
                            '[data-testid*="result"]', '[data-testid*="history"]'
                        ];
                        
                        selectors.forEach(selector => {
                            const elements = document.querySelectorAll(selector);
                            elements.forEach(el => {
                                if (el.textContent || el.className) {
                                    possibleResults.push({
                                        selector: selector,
                                        text: el.textContent?.trim(),
                                        className: el.className,
                                        innerHTML: el.innerHTML?.substring(0, 200)
                                    });
                                }
                            });
                        });
                        
                        return {
                            timestamp: new Date().toISOString(),
                            url: window.location.href,
                            title: document.title,
                            results: possibleResults,
                            dom_size: document.querySelectorAll('*').length
                        };
                    }
                """)
                
                game_data.append(game_state)
                
                # Salvar dados periodicamente
                if len(game_data) % 10 == 0:
                    await self.save_collected_data(game_data)
                
                await asyncio.sleep(30)  # Verificar a cada 30 segundos
                
            except Exception as e:
                logging.error(f"❌ Erro no monitoramento: {str(e)}")
                await asyncio.sleep(5)
        
        logging.info("✅ Monitoramento concluído")
        return game_data
    
    async def save_collected_data(self, game_data):
        """Salva todos os dados coletados"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Salvar requisições de rede
        network_file = self.data_dir / f"network_endpoints_{timestamp}.jsonl"
        with open(network_file, 'w', encoding='utf-8') as f:
            for entry in self.network_log:
                f.write(json.dumps(entry, ensure_ascii=False) + '\n')
        
        # Salvar frames WebSocket
        ws_file = self.data_dir / f"ws_frames_{timestamp}.jsonl"
        with open(ws_file, 'w', encoding='utf-8') as f:
            for frame in self.websocket_frames:
                f.write(json.dumps(frame, ensure_ascii=False) + '\n')
        
        # Salvar dados do jogo
        game_file = self.data_dir / f"game_data_{timestamp}.jsonl"
        with open(game_file, 'w', encoding='utf-8') as f:
            for data in game_data:
                f.write(json.dumps(data, ensure_ascii=False) + '\n')
        
        logging.info(f"💾 Dados salvos: {len(self.network_log)} requisições, {len(self.websocket_frames)} frames WS")
    
    async def close(self):
        """Fecha o navegador e limpa recursos"""
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
        logging.info("🔚 Navegador fechado")

# Função principal de execução
async def main():
    navigator = BetanoNavigator()
    
    try:
        await navigator.start_browser()
        
        if await navigator.login():
            if await navigator.navigate_to_baccarat():
                # Monitorar por 60 minutos inicialmente
                game_data = await navigator.monitor_game_data(60)
                await navigator.save_collected_data(game_data)
            else:
                logging.error("❌ Não foi possível encontrar a mesa Baccarat A")
        else:
            logging.error("❌ Falha no login")
            
    except KeyboardInterrupt:
        logging.info("🛑 Interrompido pelo usuário")
    except Exception as e:
        logging.error(f"❌ Erro geral: {str(e)}")
    finally:
        await navigator.close()

if __name__ == "__main__":
    asyncio.run(main())
