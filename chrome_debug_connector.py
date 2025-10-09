#!/usr/bin/env python3
"""
🌐 CHROME DEBUG REAL-TIME CONNECTOR
Sistema especializado para integração Chrome Debug com captura tempo real
Conecta diretamente à plataforma Betano via Chrome DevTools Protocol

Autor: Sistema MCP Ultra-Precision
Data: 09/10/2025 16:20
Missão: Captura 100% real-time sem simulador
"""

import asyncio
import websockets
import json
import time
import logging
import subprocess
import aiohttp
from datetime import datetime
from typing import Dict, List, Optional, Any
import psutil
import os

class ChromeDebugConnector:
    """
    🌐 CONNECTOR CHROME DEBUG REAL-TIME
    
    Funcionalidades:
    - Inicia Chrome em modo debug automático
    - Conecta via Chrome DevTools Protocol  
    - Captura dados real-time da Betano
    - Injeta scripts para monitoramento
    - Mantém conexão 24/7 estável
    """
    
    def __init__(self, debug_port: int = 9222):
        self.debug_port = debug_port
        self.debug_url = f"http://localhost:{debug_port}"
        self.process = None
        self.active_tab = None
        self.websocket = None
        self.message_id = 1
        
        self.setup_logging()
        
        # URLs alvo
        self.target_urls = [
            "https://www.betano.com.br/casino/live/",
            "https://casino.betano.com/",
            "betano-br.evo-games.com"
        ]
        
    def setup_logging(self):
        """Configura logging do Chrome Debug"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - ChromeDebug - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger('ChromeDebugConnector')
        
    def kill_existing_chrome(self):
        """Mata processos Chrome existentes"""
        try:
            for proc in psutil.process_iter(['pid', 'name']):
                if 'chrome' in proc.info['name'].lower():
                    proc.kill()
            time.sleep(2)
            self.logger.info("✅ Processos Chrome anteriores finalizados")
        except Exception as e:
            self.logger.warning(f"⚠️ Erro ao finalizar Chrome: {e}")
    
    async def start_chrome_debug(self) -> bool:
        """Inicia Chrome em modo debug"""
        self.logger.info("🌐 Iniciando Chrome Debug Mode...")
        
        # Mata Chrome existentes
        self.kill_existing_chrome()
        
        # Diretório temporário único
        temp_dir = f"C:\\temp\\chrome_debug_{self.debug_port}_{int(time.time())}"
        os.makedirs(temp_dir, exist_ok=True)
        
        # URL inicial - Betano Live Casino
        initial_url = "https://www.betano.com.br/casino/live/"
        
        # Parâmetros Chrome Debug otimizados
        chrome_args = [
            "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
            f"--remote-debugging-port={self.debug_port}",
            "--disable-blink-features=AutomationControlled",
            "--disable-infobars", 
            "--disable-extensions",
            "--no-sandbox",
            "--disable-application-cache",
            "--disable-gpu",
            "--disable-dev-shm-usage",
            "--disable-background-timer-throttling",
            "--disable-backgrounding-occluded-windows",
            "--disable-renderer-backgrounding",
            f"--user-data-dir={temp_dir}",
            "--disable-web-security",
            "--disable-features=TranslateUI,BlinkGenPropertyTrees",
            "--disable-ipc-flooding-protection",
            initial_url
        ]
        
        try:
            self.process = subprocess.Popen(
                chrome_args,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            
            # Aguarda inicialização
            await asyncio.sleep(5)
            
            # Verifica se Chrome está rodando
            if self.process.poll() is None:
                self.logger.info(f"✅ Chrome Debug ativo na porta {self.debug_port}")
                return True
            else:
                self.logger.error("❌ Chrome falhou ao iniciar")
                return False
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao iniciar Chrome: {e}")
            return False
    
    async def connect_to_tab(self) -> bool:
        """Conecta ao tab do Betano"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.debug_url}/json") as response:
                    if response.status != 200:
                        self.logger.error(f"❌ Chrome Debug não responde: {response.status}")
                        return False
                    
                    tabs = await response.json()
                    
                    # Procura tab do Betano
                    target_tab = None
                    for tab in tabs:
                        url = tab.get('url', '').lower()
                        if any(target in url for target in ['betano', 'evo-games']):
                            target_tab = tab
                            break
                    
                    if not target_tab:
                        self.logger.warning("⚠️ Tab Betano não encontrado - criando novo")
                        # Cria novo tab para Betano
                        async with session.get(f"{self.debug_url}/json/new?https://www.betano.com.br/casino/live/") as new_response:
                            if new_response.status == 200:
                                target_tab = await new_response.json()
                            else:
                                return False
                    
                    self.active_tab = target_tab
                    self.logger.info(f"✅ Conectado ao tab: {target_tab['title'][:50]}")
                    return True
                    
        except Exception as e:
            self.logger.error(f"❌ Erro ao conectar tab: {e}")
            return False
    
    async def connect_websocket(self) -> bool:
        """Conecta WebSocket para DevTools Protocol"""
        if not self.active_tab:
            return False
        
        try:
            ws_url = self.active_tab['webSocketDebuggerUrl']
            self.websocket = await websockets.connect(ws_url)
            
            # Habilita Runtime domain
            await self.send_command("Runtime.enable")
            await self.send_command("Page.enable")
            await self.send_command("DOM.enable")
            
            self.logger.info("✅ WebSocket Chrome Debug conectado")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Erro WebSocket: {e}")
            return False
    
    async def send_command(self, method: str, params: Dict = None) -> Dict:
        """Envia comando via DevTools Protocol"""
        if not self.websocket:
            return {"error": "WebSocket não conectado"}
        
        message = {
            "id": self.message_id,
            "method": method,
            "params": params or {}
        }
        
        try:
            await self.websocket.send(json.dumps(message))
            self.message_id += 1
            
            # Aguarda resposta
            response = await self.websocket.recv()
            return json.loads(response)
            
        except Exception as e:
            self.logger.error(f"❌ Erro comando DevTools: {e}")
            return {"error": str(e)}
    
    async def inject_monitoring_script(self) -> bool:
        """Injeta script de monitoramento na página"""
        script = """
        (function() {
            // Script de monitoramento Baccarat em tempo real
            window.BetanoMonitor = {
                data: {
                    gameNumber: 0,
                    tableId: '',
                    results: [],
                    playerWins: 0,
                    bankerWins: 0,
                    ties: 0,
                    bettingTimeLeft: 0,
                    dealerName: '',
                    tableLimits: {min: 0, max: 0},
                    lastUpdate: Date.now()
                },
                
                // Extrai dados do Evolution Gaming
                extractData: function() {
                    try {
                        // Game number
                        const gameNumSelectors = [
                            '[data-role="game-number"]',
                            '.game-number',
                            '.round-number',
                            '.game-id'
                        ];
                        
                        for (let selector of gameNumSelectors) {
                            const element = document.querySelector(selector);
                            if (element) {
                                this.data.gameNumber = parseInt(element.textContent) || 0;
                                break;
                            }
                        }
                        
                        // Table ID
                        const tableElement = document.querySelector('[data-table-id]');
                        if (tableElement) {
                            this.data.tableId = tableElement.getAttribute('data-table-id');
                        }
                        
                        // Results do Big Road
                        const resultElements = document.querySelectorAll(
                            '.result-history .result-item, .big-road .road-item, .bead-plate .bead'
                        );
                        
                        let playerCount = 0, bankerCount = 0, tieCount = 0;
                        const results = [];
                        
                        resultElements.forEach((el, index) => {
                            const classes = el.className.toLowerCase();
                            const text = el.textContent.toLowerCase().trim();
                            
                            let result = '';
                            if (classes.includes('player') || text === 'p' || el.style.backgroundColor.includes('blue')) {
                                result = 'P';
                                playerCount++;
                            } else if (classes.includes('banker') || text === 'b' || el.style.backgroundColor.includes('red')) {
                                result = 'B';
                                bankerCount++;
                            } else if (classes.includes('tie') || text === 't' || el.style.backgroundColor.includes('green')) {
                                result = 'T';
                                tieCount++;
                            }
                            
                            if (result && index < 50) { // Últimos 50 jogos
                                results.push(result);
                            }
                        });
                        
                        this.data.results = results;
                        this.data.playerWins = playerCount;
                        this.data.bankerWins = bankerCount;
                        this.data.ties = tieCount;
                        
                        // Betting timer
                        const timerSelectors = [
                            '.timer',
                            '.countdown',
                            '[data-role="timer"]',
                            '.betting-timer'
                        ];
                        
                        for (let selector of timerSelectors) {
                            const element = document.querySelector(selector);
                            if (element) {
                                this.data.bettingTimeLeft = parseInt(element.textContent) || 0;
                                break;
                            }
                        }
                        
                        // Dealer name
                        const dealerSelectors = [
                            '.dealer-name',
                            '[data-role="dealer"]',
                            '.dealer-info'
                        ];
                        
                        for (let selector of dealerSelectors) {
                            const element = document.querySelector(selector);
                            if (element) {
                                this.data.dealerName = element.textContent.trim();
                                break;
                            }
                        }
                        
                        // Table limits
                        const limitsElement = document.querySelector('.table-limits, .betting-limits');
                        if (limitsElement) {
                            const limitsText = limitsElement.textContent;
                            const numbers = limitsText.match(/\\d+[\\.,]\\d+/g);
                            if (numbers && numbers.length >= 2) {
                                this.data.tableLimits.min = parseFloat(numbers[0].replace(',', '.'));
                                this.data.tableLimits.max = parseFloat(numbers[1].replace(',', '.'));
                            }
                        }
                        
                        this.data.lastUpdate = Date.now();
                        
                    } catch (error) {
                        console.error('Erro extração dados:', error);
                    }
                    
                    return this.data;
                },
                
                // Inicia monitoramento automático
                startMonitoring: function() {
                    this.extractData();
                    setInterval(() => {
                        this.extractData();
                    }, 1000); // Atualiza a cada segundo
                }
            };
            
            // Inicia monitoramento
            window.BetanoMonitor.startMonitoring();
            
            console.log('🤖 Betano Monitor ativado!');
            
        })();
        """
        
        try:
            result = await self.send_command("Runtime.evaluate", {
                "expression": script,
                "returnByValue": True
            })
            
            if "error" not in result:
                self.logger.info("✅ Script de monitoramento injetado")
                return True
            else:
                self.logger.error(f"❌ Erro ao injetar script: {result}")
                return False
                
        except Exception as e:
            self.logger.error(f"❌ Erro injeção script: {e}")
            return False
    
    async def get_real_time_data(self) -> Optional[Dict]:
        """Obtém dados em tempo real da página"""
        try:
            script = "window.BetanoMonitor ? window.BetanoMonitor.extractData() : null"
            
            result = await self.send_command("Runtime.evaluate", {
                "expression": script,
                "returnByValue": True
            })
            
            if result.get("result", {}).get("value"):
                data = result["result"]["value"]
                if data and isinstance(data, dict):
                    return data
            
            return None
            
        except Exception as e:
            self.logger.error(f"❌ Erro obter dados real-time: {e}")
            return None
    
    async def navigate_to_baccarat_table(self, table_name: str = "Baccarat A") -> bool:
        """Navega para mesa específica de Baccarat"""
        try:
            # Script para navegar até mesa específica
            navigation_script = f"""
            (function() {{
                // Busca mesa específica
                const tableLinks = document.querySelectorAll('a[href*="baccarat"], .game-link, .table-link');
                
                for (let link of tableLinks) {{
                    const text = link.textContent.toLowerCase();
                    const href = link.href ? link.href.toLowerCase() : '';
                    
                    if (text.includes('{table_name.lower()}') || href.includes('{table_name.lower()}')) {{
                        link.click();
                        return true;
                    }}
                }}
                
                // Se não encontrar mesa específica, clica na primeira disponível
                if (tableLinks.length > 0) {{
                    tableLinks[0].click();
                    return true;
                }}
                
                return false;
            }})();
            """
            
            result = await self.send_command("Runtime.evaluate", {
                "expression": navigation_script,
                "returnByValue": True
            })
            
            if result.get("result", {}).get("value"):
                self.logger.info(f"✅ Navegando para mesa: {table_name}")
                await asyncio.sleep(5)  # Aguarda carregar
                return True
            
            return False
            
        except Exception as e:
            self.logger.error(f"❌ Erro navegação mesa: {e}")
            return False
    
    async def start_full_monitoring(self) -> bool:
        """Inicia monitoramento completo"""
        try:
            # 1. Inicia Chrome Debug
            if not await self.start_chrome_debug():
                return False
            
            # 2. Conecta ao tab
            if not await self.connect_to_tab():
                return False
            
            # 3. Conecta WebSocket
            if not await self.connect_websocket():
                return False
            
            # 4. Aguarda página carregar
            await asyncio.sleep(10)
            
            # 5. Navega para Baccarat
            await self.navigate_to_baccarat_table("Baccarat A")
            
            # 6. Injeta script de monitoramento
            if not await self.inject_monitoring_script():
                return False
            
            self.logger.info("🚀 CHROME DEBUG MONITORING TOTALMENTE ATIVO")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Erro iniciar monitoramento: {e}")
            return False
    
    async def continuous_monitoring(self):
        """Loop de monitoramento contínuo"""
        while True:
            try:
                data = await self.get_real_time_data()
                
                if data:
                    # Log dados capturados
                    self.logger.info(f"📊 Dados Real-Time: Jogo #{data.get('gameNumber', 0)}, "
                                   f"P:{data.get('playerWins', 0)}, B:{data.get('bankerWins', 0)}, "
                                   f"T:{data.get('ties', 0)}, Timer:{data.get('bettingTimeLeft', 0)}s")
                
                await asyncio.sleep(2)  # Monitora a cada 2 segundos
                
            except Exception as e:
                self.logger.error(f"❌ Erro monitoramento contínuo: {e}")
                await asyncio.sleep(5)
    
    def cleanup(self):
        """Limpa recursos"""
        try:
            if self.websocket:
                asyncio.create_task(self.websocket.close())
            
            if self.process and self.process.poll() is None:
                self.process.terminate()
                
            self.logger.info("✅ Chrome Debug desconectado")
            
        except Exception as e:
            self.logger.error(f"❌ Erro cleanup: {e}")

async def test_chrome_debug():
    """Teste do Chrome Debug Connector"""
    print("🧪 TESTANDO CHROME DEBUG CONNECTOR")
    print("=" * 50)
    
    connector = ChromeDebugConnector()
    
    try:
        if await connector.start_full_monitoring():
            print("✅ Chrome Debug iniciado com sucesso!")
            print("🔄 Iniciando monitoramento contínuo...")
            await connector.continuous_monitoring()
        else:
            print("❌ Falha ao iniciar Chrome Debug")
            
    except KeyboardInterrupt:
        print("\n⏹️ Parando monitoramento...")
    finally:
        connector.cleanup()

if __name__ == "__main__":
    asyncio.run(test_chrome_debug())
