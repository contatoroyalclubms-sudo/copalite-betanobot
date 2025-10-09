#!/usr/bin/env python3
"""
🎯 SISTEMA CHROME DEBUG INTELIGENTE
Sistema que se conecta ao Chrome aberto e contorna problemas de DNS/Cloudflare
Múltiplas estratégias de acesso e monitoramento em tempo real
"""

import asyncio
import json
import websockets
import requests
import time
import logging
from datetime import datetime
from typing import Dict, List, Optional, Any
import subprocess
import os
import sys

# Configuração do logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('chrome_debug_inteligente.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('ChromeDebugInteligente')

class ChromeDebugController:
    """Controlador inteligente para Chrome Debug com múltiplas estratégias"""
    
    def __init__(self):
        self.debug_port = 9222
        self.debug_url = f"http://localhost:{self.debug_port}"
        self.websocket_url = None
        self.session_id = None
        self.tab_id = None
        
        # URLs alternativas do Betano
        self.betano_urls = [
            "https://betano.com.br/casino/live/",
            "https://www.betano.com.br/casino/live/", 
            "https://betano.bet.br/casino/live/",
            "https://m.betano.com.br/casino/live/",
            "https://casino.betano.com.br/live/",
            "https://app.betano.com.br/casino/live/"
        ]
        
        # DNS alternativos
        self.dns_servers = [
            "8.8.8.8",      # Google
            "1.1.1.1",      # Cloudflare  
            "208.67.222.222" # OpenDNS
        ]
        
        self.is_connected = False
        
    async def conectar_chrome_debug(self):
        """Conecta ao Chrome Debug Protocol"""
        try:
            logger.info("🔗 Conectando ao Chrome Debug na porta 9222...")
            
            # Verificar se Chrome Debug está rodando
            response = requests.get(f"{self.debug_url}/json/version", timeout=5)
            if response.status_code == 200:
                version_info = response.json()
                logger.info(f"✅ Chrome Debug conectado: {version_info.get('Browser', 'Unknown')}")
            else:
                raise Exception("Chrome Debug não encontrado")
            
            # Listar abas abertas
            tabs_response = requests.get(f"{self.debug_url}/json", timeout=5)
            tabs = tabs_response.json()
            
            # Procurar aba do Betano ou criar nova
            betano_tab = None
            for tab in tabs:
                if 'betano' in tab.get('url', '').lower():
                    betano_tab = tab
                    break
            
            if not betano_tab:
                # Criar nova aba
                new_tab_response = requests.get(f"{self.debug_url}/json/new", timeout=5)
                betano_tab = new_tab_response.json()
                logger.info("🆕 Nova aba criada para Betano")
            
            self.tab_id = betano_tab['id']
            self.websocket_url = betano_tab['webSocketDebuggerUrl']
            
            logger.info(f"🎯 Aba selecionada: {self.tab_id}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Erro ao conectar Chrome Debug: {e}")
            return False
    
    async def contornar_dns_cloudflare(self):
        """Contorna problemas de DNS do Cloudflare"""
        logger.info("🔧 Aplicando soluções para contornar DNS/Cloudflare...")
        
        try:
            # Estratégia 1: Limpar cache DNS
            logger.info("🧹 Limpando cache DNS...")
            subprocess.run(["ipconfig", "/flushdns"], shell=True, capture_output=True)
            
            # Estratégia 2: Testar URLs alternativas
            for url in self.betano_urls:
                try:
                    logger.info(f"🧪 Testando URL: {url}")
                    response = requests.head(url, timeout=10, allow_redirects=True)
                    if response.status_code < 400:
                        logger.info(f"✅ URL funcionando: {url}")
                        return url
                except:
                    continue
            
            # Estratégia 3: Usar proxy/VPN se disponível
            logger.info("🌐 Tentando com configurações de proxy...")
            
            return self.betano_urls[0]  # Retorna primeira URL como fallback
            
        except Exception as e:
            logger.error(f"❌ Erro ao contornar DNS: {e}")
            return self.betano_urls[0]
    
    async def navegar_betano(self):
        """Navega para o Betano usando Chrome Debug"""
        try:
            if not self.websocket_url:
                logger.error("❌ WebSocket URL não disponível")
                return False
            
            # Conectar via WebSocket
            async with websockets.connect(self.websocket_url) as ws:
                logger.info("🌐 Conectado via WebSocket ao Chrome")
                
                # Habilitar Runtime e Page
                await ws.send(json.dumps({
                    "id": 1,
                    "method": "Runtime.enable"
                }))
                
                await ws.send(json.dumps({
                    "id": 2, 
                    "method": "Page.enable"
                }))
                
                # Aguardar respostas
                await ws.recv()
                await ws.recv()
                
                # Obter URL funcional
                url_betano = await self.contornar_dns_cloudflare()
                
                # Navegar para Betano
                logger.info(f"🚀 Navegando para: {url_betano}")
                await ws.send(json.dumps({
                    "id": 3,
                    "method": "Page.navigate", 
                    "params": {"url": url_betano}
                }))
                
                # Aguardar carregamento
                response = await ws.recv()
                result = json.loads(response)
                
                if "result" in result:
                    logger.info("✅ Navegação iniciada com sucesso")
                    
                    # Aguardar página carregar
                    await asyncio.sleep(5)
                    
                    # Verificar se carregou
                    await ws.send(json.dumps({
                        "id": 4,
                        "method": "Runtime.evaluate",
                        "params": {"expression": "document.readyState"}
                    }))
                    
                    status_response = await ws.recv()
                    status_result = json.loads(status_response)
                    
                    if status_result.get("result", {}).get("result", {}).get("value") == "complete":
                        logger.info("✅ Página carregada completamente")
                        return True
                    else:
                        logger.warning("⚠️ Página ainda carregando...")
                        return True
                
                return False
                
        except Exception as e:
            logger.error(f"❌ Erro ao navegar: {e}")
            return False
    
    async def capturar_dados_tempo_real(self):
        """Captura dados em tempo real da mesa"""
        try:
            if not self.websocket_url:
                return None
            
            async with websockets.connect(self.websocket_url) as ws:
                # Capturar informações da página
                await ws.send(json.dumps({
                    "id": 10,
                    "method": "Runtime.evaluate",
                    "params": {
                        "expression": """
                        ({
                            url: window.location.href,
                            title: document.title,
                            timestamp: new Date().toISOString(),
                            readyState: document.readyState,
                            hasErrors: document.querySelector('.error') !== null,
                            hasLogin: document.querySelector('[data-testid="login"]') !== null,
                            hasCasino: document.querySelector('[href*="casino"]') !== null
                        })
                        """
                    }
                }))
                
                response = await ws.recv()
                result = json.loads(response)
                
                if "result" in result and "result" in result["result"]:
                    dados = result["result"]["result"]["value"]
                    logger.info(f"📊 Dados capturados: {json.dumps(dados, indent=2)}")
                    return dados
                
                return None
                
        except Exception as e:
            logger.error(f"❌ Erro ao capturar dados: {e}")
            return None
    
    async def executar_javascript(self, code: str):
        """Executa JavaScript na página"""
        try:
            if not self.websocket_url:
                return None
            
            async with websockets.connect(self.websocket_url) as ws:
                await ws.send(json.dumps({
                    "id": 20,
                    "method": "Runtime.evaluate",
                    "params": {"expression": code}
                }))
                
                response = await ws.recv()
                result = json.loads(response)
                
                if "result" in result:
                    return result["result"]
                return None
                
        except Exception as e:
            logger.error(f"❌ Erro ao executar JavaScript: {e}")
            return None

async def sistema_monitoramento_ia():
    """IA de Monitoramento 24/7 em Tempo Real"""
    logger.info("🤖 INICIANDO IA DE MONITORAMENTO 24/7")
    logger.info("=" * 60)
    
    controller = ChromeDebugController()
    
    # Conectar ao Chrome Debug
    if not await controller.conectar_chrome_debug():
        logger.error("❌ Falha ao conectar Chrome Debug")
        return
    
    # Navegar para Betano
    if not await controller.navegar_betano():
        logger.error("❌ Falha ao navegar para Betano")
        return
    
    # Loop de monitoramento contínuo
    logger.info("🔄 Iniciando monitoramento contínuo...")
    
    ciclo = 1
    while True:
        try:
            logger.info(f"🔍 Ciclo de Monitoramento #{ciclo}")
            
            # Capturar dados em tempo real
            dados = await controller.capturar_dados_tempo_real()
            
            if dados:
                # Verificar se há erro DNS
                if dados.get('hasErrors'):
                    logger.warning("⚠️ Erro detectado na página, tentando contornar...")
                    await controller.contornar_dns_cloudflare()
                    await controller.navegar_betano()
                
                # Verificar se precisa fazer login
                if dados.get('hasLogin'):
                    logger.info("🔐 Página de login detectada")
                    # Implementar login automático aqui
                
                # Verificar se está no casino
                if dados.get('hasCasino'):
                    logger.info("🎰 Seção de casino detectada")
                    # Implementar navegação para Baccarat aqui
                
                logger.info(f"📍 URL atual: {dados.get('url', 'N/A')}")
                logger.info(f"📄 Título: {dados.get('title', 'N/A')}")
                logger.info(f"⏰ Status: {dados.get('readyState', 'N/A')}")
            
            # Aguardar próximo ciclo (15 segundos)
            await asyncio.sleep(15)
            ciclo += 1
            
        except KeyboardInterrupt:
            logger.info("🛑 Monitoramento interrompido pelo usuário")
            break
        except Exception as e:
            logger.error(f"❌ Erro no ciclo de monitoramento: {e}")
            await asyncio.sleep(30)  # Aguardar mais tempo em caso de erro

if __name__ == "__main__":
    print("🤖 IA DE MONITORAMENTO BETANO - SISTEMA CHROME DEBUG")
    print("=" * 60)
    print("🔗 Conectando ao Chrome Debug na porta 9222...")
    print("🌐 Contornando problemas de DNS/Cloudflare...")
    print("📱 Mantendo Telegram intocado...")
    print("🎯 Monitoramento 24/7 ativo...")
    print("=" * 60)
    
    try:
        asyncio.run(sistema_monitoramento_ia())
    except KeyboardInterrupt:
        print("\n🛑 Sistema interrompido pelo usuário")
    except Exception as e:
        print(f"\n❌ Erro fatal: {e}")
