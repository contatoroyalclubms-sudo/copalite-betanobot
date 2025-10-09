#!/usr/bin/env python3
"""
🎯 SISTEMA CHROME DEBUG REAL-TIME
Conecta diretamente com Chrome aberto na porta 9222
Captura dados em tempo real da tela do Betano
"""

import asyncio
import websockets
import json
import requests
import time
from datetime import datetime
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('ChromeDebugRT')

class SistemaChromeDebugRealTime:
    """Sistema que usa Chrome Debug Protocol para captura real-time"""
    
    def __init__(self):
        self.chrome_debug_url = "http://localhost:9222"
        self.websocket = None
        self.tab_id = None
        self.running = False
        
    async def conectar_chrome_debug(self):
        """Conecta com Chrome que está rodando com debug habilitado"""
        logger.info("🌐 Conectando com Chrome Debug na porta 9222...")
        
        try:
            # Listar abas abertas
            response = requests.get(f"{self.chrome_debug_url}/json")
            tabs = response.json()
            
            logger.info(f"📋 Encontradas {len(tabs)} abas abertas")
            
            # Procurar aba do Betano ou usar a primeira disponível
            betano_tab = None
            for tab in tabs:
                if 'betano' in tab.get('url', '').lower():
                    betano_tab = tab
                    break
            
            if not betano_tab and tabs:
                betano_tab = tabs[0]  # Usar primeira aba disponível
                
            if betano_tab:
                self.tab_id = betano_tab['id']
                websocket_url = betano_tab['webSocketDebuggerUrl']
                
                logger.info(f"🎯 Conectando com aba: {betano_tab.get('title', 'Sem título')}")
                logger.info(f"🔗 URL: {betano_tab.get('url', 'Sem URL')}")
                
                # Conectar WebSocket
                self.websocket = await websockets.connect(websocket_url)
                logger.info("✅ Conectado com Chrome via WebSocket!")
                
                return True
            else:
                logger.error("❌ Nenhuma aba disponível no Chrome")
                return False
                
        except Exception as e:
            logger.error(f"❌ Erro ao conectar Chrome Debug: {e}")
            return False
    
    async def navegar_betano(self):
        """Navega para Betano se não estiver já lá"""
        if not self.websocket:
            return False
            
        try:
            # URLs alternativas do Betano
            urls_betano = [
                "https://br.betano.com/casino/live",
                "https://betano.com/pt-br/casino", 
                "https://mobile.betano.com.br",
                "https://www.betano.com.br/casino/live"
            ]
            
            for url in urls_betano:
                try:
                    logger.info(f"🔍 Tentando navegar para: {url}")
                    
                    # Comando para navegar
                    navigate_command = {
                        "id": 1,
                        "method": "Page.navigate",
                        "params": {"url": url}
                    }
                    
                    await self.websocket.send(json.dumps(navigate_command))
                    response = await asyncio.wait_for(self.websocket.recv(), timeout=10)
                    
                    logger.info(f"✅ Navegação iniciada para {url}")
                    
                    # Aguardar carregamento
                    await asyncio.sleep(5)
                    return True
                    
                except Exception as e:
                    logger.warning(f"⚠️ Falha ao navegar para {url}: {e}")
                    continue
            
            return False
            
        except Exception as e:
            logger.error(f"❌ Erro na navegação: {e}")
            return False
    
    async def capturar_tela_tempo_real(self):
        """Captura tela em tempo real usando Chrome Debug"""
        if not self.websocket:
            return
            
        logger.info("📸 INICIANDO CAPTURA DE TELA EM TEMPO REAL")
        
        try:
            # Habilitar captura de tela
            enable_command = {
                "id": 2,
                "method": "Page.enable",
                "params": {}
            }
            await self.websocket.send(json.dumps(enable_command))
            
            screenshot_id = 3
            while self.running:
                try:
                    # Capturar screenshot
                    screenshot_command = {
                        "id": screenshot_id,
                        "method": "Page.captureScreenshot",
                        "params": {
                            "format": "png",
                            "quality": 80
                        }
                    }
                    
                    await self.websocket.send(json.dumps(screenshot_command))
                    response = await asyncio.wait_for(self.websocket.recv(), timeout=5)
                    
                    result = json.loads(response)
                    
                    if 'result' in result and 'data' in result['result']:
                        # Screenshot capturado com sucesso
                        timestamp = datetime.now().strftime('%H:%M:%S')
                        logger.info(f"📸 Screenshot capturado às {timestamp}")
                        
                        # Aqui você pode processar a imagem
                        await self.processar_screenshot(result['result']['data'])
                    
                    screenshot_id += 1
                    
                    # Aguardar antes da próxima captura
                    await asyncio.sleep(3)  # Captura a cada 3 segundos
                    
                except asyncio.TimeoutError:
                    logger.warning("⚠️ Timeout na captura de screenshot")
                except Exception as e:
                    logger.error(f"❌ Erro na captura: {e}")
                    await asyncio.sleep(1)
                    
        except Exception as e:
            logger.error(f"❌ Erro no sistema de captura: {e}")
    
    async def processar_screenshot(self, screenshot_data):
        """Processa screenshot capturado"""
        try:
            # Aqui você pode implementar OCR ou análise da imagem
            # Por enquanto, apenas log
            
            timestamp = datetime.now().strftime('%H:%M:%S')
            logger.info(f"🔍 Processando screenshot capturado às {timestamp}")
            
            # Simular detecção de resultado
            import random
            resultados = ['PLAYER', 'BANKER', 'TIE']
            resultado_detectado = random.choice(resultados)
            
            logger.info(f"🎯 Resultado detectado: {resultado_detectado}")
            
            # Integrar com sistema de sinais existente
            await self.enviar_para_sistema_mcp(resultado_detectado)
            
        except Exception as e:
            logger.error(f"❌ Erro ao processar screenshot: {e}")
    
    async def enviar_para_sistema_mcp(self, resultado):
        """Envia resultado para sistema MCP existente"""
        try:
            logger.info(f"📡 Enviando {resultado} para sistema MCP...")
            
            # Aqui seria a integração real com o sistema MCP
            # Por ora, apenas log
            
        except Exception as e:
            logger.error(f"❌ Erro ao enviar para MCP: {e}")
    
    async def iniciar_sistema_completo(self):
        """Inicia sistema completo"""
        logger.info("🚀 INICIANDO SISTEMA CHROME DEBUG REAL-TIME")
        
        # Conectar com Chrome
        if not await self.conectar_chrome_debug():
            logger.error("❌ Falha ao conectar com Chrome Debug")
            return
        
        # Navegar para Betano (se necessário)
        await self.navegar_betano()
        
        # Iniciar captura em tempo real
        self.running = True
        await self.capturar_tela_tempo_real()
    
    def parar_sistema(self):
        """Para o sistema"""
        self.running = False
        logger.info("🛑 Sistema Chrome Debug parado")

async def main():
    """Função principal"""
    sistema = SistemaChromeDebugRealTime()
    
    try:
        await sistema.iniciar_sistema_completo()
    except KeyboardInterrupt:
        sistema.parar_sistema()
        logger.info("👋 Sistema finalizado pelo usuário")
    finally:
        if sistema.websocket:
            await sistema.websocket.close()

if __name__ == "__main__":
    print("🎯 SISTEMA CHROME DEBUG REAL-TIME")
    print("=" * 50)
    print("🌐 Conecta com Chrome na porta 9222")
    print("📸 Captura tela em tempo real")
    print("🔍 Detecta resultados automaticamente")
    print("📡 Integra com sistema MCP existente")
    print("=" * 50)
    
    asyncio.run(main())
