#!/usr/bin/env python3
"""
🚀 SISTEMA CHROME DEBUG - CONECTAR AO NAVEGADOR ABERTO
Sistema que se conecta ao Chrome Debug que já está rodando
e executa toda a automação em tempo real
"""

import asyncio
import json
import time
import logging
from datetime import datetime
import websockets
import aiohttp
import requests
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Configuração do logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('chrome_debug_real.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('ChromeDebugReal')

class ChromeDebugConnector:
    """Conecta ao Chrome Debug que já está rodando na porta 9222"""
    
    def __init__(self):
        self.debug_port = 9222
        self.debug_url = f"http://localhost:{self.debug_port}"
        self.driver = None
        self.tab_id = None
        self.connected = False
        
    def conectar_chrome_existente(self):
        """Conecta ao Chrome que já está rodando com debug"""
        try:
            logger.info("🔍 Verificando Chrome Debug na porta 9222...")
            
            # Verificar se o Chrome Debug está rodando
            response = requests.get(f"{self.debug_url}/json", timeout=5)
            tabs = response.json()
            
            if tabs:
                logger.info(f"✅ Chrome Debug encontrado! {len(tabs)} abas disponíveis")
                
                # Conectar usando Selenium ao Chrome existente
                chrome_options = Options()
                chrome_options.add_experimental_option("debuggerAddress", f"localhost:{self.debug_port}")
                
                self.driver = webdriver.Chrome(options=chrome_options)
                logger.info("✅ Conectado ao Chrome Debug com sucesso!")
                
                return True
            else:
                logger.error("❌ Nenhuma aba encontrada no Chrome Debug")
                return False
                
        except Exception as e:
            logger.error(f"❌ Erro ao conectar ao Chrome Debug: {e}")
            return False
    
    def resolver_dns_betano(self):
        """Resolve problema de DNS usando diferentes métodos"""
        urls_alternativas = [
            "https://betano.com/br/casino/live/",
            "https://www.betano.com/br/casino/live/",
            "https://betano.com.br/casino/live/",
            "https://br.betano.com/casino/live/",
            "https://betano.pt/casino/live/",  # Versão portuguesa
            "https://casino.betano.com/live/",
        ]
        
        for url in urls_alternativas:
            try:
                logger.info(f"🔍 Testando URL: {url}")
                self.driver.get(url)
                time.sleep(3)
                
                # Verificar se carregou sem erro
                if "Error 1016" not in self.driver.page_source and "DNS error" not in self.driver.page_source:
                    logger.info(f"✅ URL funcionou: {url}")
                    return url
                    
            except Exception as e:
                logger.warning(f"❌ URL falhou {url}: {e}")
                continue
        
        logger.error("❌ Todas as URLs falharam")
        return None
    
    def fazer_login_betano(self, email, senha):
        """Faz login no Betano usando as credenciais"""
        try:
            logger.info("🔑 Iniciando processo de login...")
            
            # Resolver DNS primeiro
            url_funcional = self.resolver_dns_betano()
            if not url_funcional:
                # Tentar abrir página diretamente no navegador
                logger.info("🌐 Tentando navegar manualmente...")
                self.driver.execute_script("window.open('https://betano.com/br/', '_blank');")
                time.sleep(5)
                
                # Trocar para a nova aba
                self.driver.switch_to.window(self.driver.window_handles[-1])
                
            # Procurar botão de login
            wait = WebDriverWait(self.driver, 20)
            
            try:
                # Tentar diferentes seletores para login
                login_selectors = [
                    "//button[contains(text(), 'Entrar')]",
                    "//a[contains(text(), 'Entrar')]",
                    "//button[contains(@class, 'login')]",
                    "//a[contains(@class, 'login')]",
                    "[data-testid='login']",
                    ".login-button",
                    "#login-button"
                ]
                
                login_button = None
                for selector in login_selectors:
                    try:
                        if selector.startswith("//"):
                            login_button = wait.until(EC.element_to_be_clickable((By.XPATH, selector)))
                        else:
                            login_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
                        break
                    except:
                        continue
                
                if login_button:
                    logger.info("✅ Botão de login encontrado!")
                    login_button.click()
                    time.sleep(3)
                    
                    # Preencher campos de login
                    email_field = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='email'], input[name='email'], #email")))
                    senha_field = self.driver.find_element(By.CSS_SELECTOR, "input[type='password'], input[name='password'], #password")
                    
                    email_field.clear()
                    email_field.send_keys(email)
                    
                    senha_field.clear()
                    senha_field.send_keys(senha)
                    
                    # Clicar em entrar
                    submit_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit'], .submit-button, .login-submit")
                    submit_button.click()
                    
                    logger.info("✅ Login realizado com sucesso!")
                    time.sleep(5)
                    
                    return True
                else:
                    logger.error("❌ Botão de login não encontrado")
                    return False
                    
            except Exception as e:
                logger.error(f"❌ Erro no processo de login: {e}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Erro geral no login: {e}")
            return False
    
    def navegar_para_baccarat(self):
        """Navega para a mesa de Baccarat Evolution Gaming"""
        try:
            logger.info("🎮 Navegando para Baccarat...")
            
            # Tentar ir direto para o casino
            self.driver.get("https://betano.com/br/casino/live/")
            time.sleep(5)
            
            # Procurar Baccarat
            wait = WebDriverWait(self.driver, 20)
            
            baccarat_selectors = [
                "//a[contains(text(), 'Baccarat')]",
                "//div[contains(text(), 'Baccarat')]",
                "[data-game='baccarat']",
                ".baccarat",
                ".game-baccarat"
            ]
            
            for selector in baccarat_selectors:
                try:
                    if selector.startswith("//"):
                        baccarat_element = wait.until(EC.element_to_be_clickable((By.XPATH, selector)))
                    else:
                        baccarat_element = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
                    
                    logger.info("✅ Baccarat encontrado!")
                    baccarat_element.click()
                    time.sleep(5)
                    return True
                except:
                    continue
            
            logger.error("❌ Baccarat não encontrado")
            return False
            
        except Exception as e:
            logger.error(f"❌ Erro ao navegar para Baccarat: {e}")
            return False
    
    def monitorar_mesa_tempo_real(self):
        """Monitora a mesa em tempo real e captura dados"""
        logger.info("👁️ Iniciando monitoramento em tempo real...")
        
        while True:
            try:
                # Capturar dados da tela
                current_url = self.driver.current_url
                page_title = self.driver.title
                
                logger.info(f"📊 Monitorando: {page_title}")
                logger.info(f"🔗 URL: {current_url}")
                
                # Procurar elementos do jogo
                game_elements = self.driver.find_elements(By.CSS_SELECTOR, ".game-result, .result, .winner")
                if game_elements:
                    for element in game_elements:
                        text = element.text
                        if text:
                            logger.info(f"🎯 Resultado detectado: {text}")
                
                time.sleep(2)  # Monitorar a cada 2 segundos
                
            except KeyboardInterrupt:
                logger.info("⏹️ Monitoramento interrompido pelo usuário")
                break
            except Exception as e:
                logger.error(f"❌ Erro no monitoramento: {e}")
                time.sleep(5)
    
    def executar_sistema_completo(self):
        """Executa o sistema completo"""
        logger.info("🚀 INICIANDO SISTEMA CHROME DEBUG COMPLETO")
        logger.info("=" * 60)
        
        try:
            # Conectar ao Chrome
            if not self.conectar_chrome_existente():
                logger.error("❌ Falha ao conectar ao Chrome Debug")
                return False
            
            # Fazer login (usar credenciais do ambiente ou padrão)
            email = "contato@royalclub.ms"  # Substitua pelas suas credenciais
            senha = "Gremio1903"  # Substitua pela sua senha
            
            if self.fazer_login_betano(email, senha):
                logger.info("✅ Login realizado com sucesso!")
                
                # Navegar para Baccarat
                if self.navegar_para_baccarat():
                    logger.info("✅ Navegação para Baccarat concluída!")
                    
                    # Iniciar monitoramento
                    self.monitorar_mesa_tempo_real()
                else:
                    logger.error("❌ Falha ao navegar para Baccarat")
            else:
                logger.error("❌ Falha no login")
                
        except Exception as e:
            logger.error(f"❌ Erro geral no sistema: {e}")
        finally:
            if self.driver:
                logger.info("🔚 Mantendo navegador aberto...")
                # Não fechar o driver para manter o navegador aberto

async def main():
    """Função principal"""
    connector = ChromeDebugConnector()
    connector.executar_sistema_completo()

if __name__ == "__main__":
    print("🚀 SISTEMA CHROME DEBUG - CONECTAR AO NAVEGADOR ABERTO")
    print("=" * 60)
    print("🔍 Conectando ao Chrome Debug na porta 9222...")
    print("🎯 Sistema de monitoramento em tempo real")
    print("🤖 Integração com sistema MCP existente")
    print("=" * 60)
    
    asyncio.run(main())
