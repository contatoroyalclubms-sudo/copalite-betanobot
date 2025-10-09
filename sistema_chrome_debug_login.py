#!/usr/bin/env python3
"""
🎯 SISTEMA CHROME DEBUG - LOGIN AUTOMÁTICO BETANO
Sistema que faz login no Betano e executa testes em tempo real
Navegador visível para monitoramento e debug
"""

import asyncio
import os
import time
import logging
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import undetected_chromedriver as uc
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()

class SistemaChromeDebugLogin:
    """Sistema de login automático com Chrome Debug visível"""
    
    def __init__(self):
        self.username = os.getenv('BETANO_USERNAME')
        self.password = os.getenv('BETANO_PASSWORD')
        self.driver = None
        self.setup_logging()
        
    def setup_logging(self):
        """Configura logging para debug"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('chrome_debug_login.log', encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
    def iniciar_chrome_debug(self):
        """Inicia Chrome com debug port e modo visível"""
        self.logger.info("🚀 Iniciando Chrome Debug Mode...")
        
        # Configurações do Chrome para debug (versão corrigida)
        chrome_options = uc.ChromeOptions()
        chrome_options.add_argument("--remote-debugging-port=9222")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_argument("--start-maximized")
        
        # Iniciar driver com undetected-chromedriver
        self.driver = uc.Chrome(options=chrome_options, version_main=None)
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        self.logger.info("✅ Chrome Debug iniciado com sucesso!")
        return True
        
    def fazer_login_betano(self):
        """Faz login automático no Betano"""
        try:
            self.logger.info("🌐 Navegando para Betano...")
            self.driver.get("https://www.betano.com.br")
            
            # Aguardar página carregar
            time.sleep(3)
            
            # Procurar botão de login
            self.logger.info("🔍 Procurando botão de login...")
            login_button = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Entrar')] | //a[contains(text(), 'Entrar')] | //div[contains(@class, 'login')] | //button[contains(@class, 'login')]"))
            )
            login_button.click()
            self.logger.info("✅ Botão de login clicado!")
            
            time.sleep(2)
            
            # Preencher email
            self.logger.info("📧 Preenchendo email...")
            email_field = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.XPATH, "//input[@type='email'] | //input[contains(@name, 'email')] | //input[contains(@placeholder, 'email')] | //input[contains(@id, 'email')]"))
            )
            email_field.clear()
            email_field.send_keys(self.username)
            self.logger.info(f"✅ Email preenchido: {self.username}")
            
            # Preencher senha
            self.logger.info("🔒 Preenchendo senha...")
            password_field = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.XPATH, "//input[@type='password'] | //input[contains(@name, 'password')] | //input[contains(@placeholder, 'senha')]"))
            )
            password_field.clear()
            password_field.send_keys(self.password)
            self.logger.info("✅ Senha preenchida!")
            
            # Clicar em entrar
            self.logger.info("🚪 Fazendo login...")
            submit_button = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//button[@type='submit'] | //button[contains(text(), 'Entrar')] | //input[@type='submit']"))
            )
            submit_button.click()
            
            # Aguardar login
            time.sleep(5)
            
            # Verificar se login foi bem-sucedido
            current_url = self.driver.current_url
            if "login" not in current_url.lower():
                self.logger.info("🎉 LOGIN REALIZADO COM SUCESSO!")
                return True
            else:
                self.logger.error("❌ Erro no login - ainda na página de login")
                return False
                
        except Exception as e:
            self.logger.error(f"❌ Erro no login: {e}")
            return False
            
    def navegar_para_baccarat(self):
        """Navega para a seção de Baccarat"""
        try:
            self.logger.info("🎮 Navegando para Cassino...")
            
            # Procurar link do cassino
            casino_link = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//a[contains(text(), 'Cassino')] | //div[contains(text(), 'Cassino')] | //span[contains(text(), 'Cassino')]"))
            )
            casino_link.click()
            
            time.sleep(3)
            
            # Procurar cassino ao vivo
            self.logger.info("🎰 Procurando Cassino ao Vivo...")
            live_casino = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//a[contains(text(), 'Ao Vivo')] | //div[contains(text(), 'Live')] | //span[contains(text(), 'Ao Vivo')]"))
            )
            live_casino.click()
            
            time.sleep(3)
            
            # Procurar Baccarat
            self.logger.info("🃏 Procurando Baccarat...")
            try:
                baccarat_link = WebDriverWait(self.driver, 10).until(
                    EC.element_to_be_clickable((By.XPATH, "//div[contains(text(), 'Baccarat')] | //a[contains(text(), 'Baccarat')] | //span[contains(text(), 'Baccarat')]"))
                )
                baccarat_link.click()
                self.logger.info("✅ Navegação para Baccarat concluída!")
                return True
            except:
                self.logger.info("🔍 Tentando encontrar mesa específica...")
                # Se não encontrar, tentar acessar diretamente
                self.driver.get("https://www.betano.com.br/casino/live/games/")
                time.sleep(3)
                return True
                
        except Exception as e:
            self.logger.error(f"❌ Erro na navegação: {e}")
            return False
            
    def capturar_dados_mesa(self):
        """Captura dados da mesa em tempo real"""
        try:
            self.logger.info("📊 Capturando dados da mesa...")
            
            # Aguardar elementos da mesa carregarem
            time.sleep(5)
            
            # Capturar elementos visuais da mesa
            page_source = self.driver.page_source
            
            # Procurar por indicadores de resultados
            resultados_encontrados = []
            
            # Padrões comuns de resultados em sites de cassino
            padroes_player = ["player", "jogador", "P"]
            padroes_banker = ["banker", "banca", "B"] 
            padroes_tie = ["tie", "empate", "T"]
            
            for padrao in padroes_player:
                if padrao.lower() in page_source.lower():
                    resultados_encontrados.append(f"Player detectado: {padrao}")
                    
            for padrao in padroes_banker:
                if padrao.lower() in page_source.lower():
                    resultados_encontrados.append(f"Banker detectado: {padrao}")
                    
            for padrao in padroes_tie:
                if padrao.lower() in page_source.lower():
                    resultados_encontrados.append(f"Tie detectado: {padrao}")
            
            if resultados_encontrados:
                self.logger.info("✅ Dados capturados:")
                for resultado in resultados_encontrados[:5]:  # Mostrar apenas 5 primeiros
                    self.logger.info(f"  📈 {resultado}")
            else:
                self.logger.info("⚠️ Nenhum padrão específico detectado ainda")
                
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Erro na captura de dados: {e}")
            return False
            
    def monitorar_tempo_real(self):
        """Monitora a mesa em tempo real"""
        self.logger.info("🔄 Iniciando monitoramento em tempo real...")
        
        contador = 0
        while True:
            try:
                contador += 1
                self.logger.info(f"📊 Ciclo de monitoramento #{contador}")
                
                # Capturar dados da mesa
                self.capturar_dados_mesa()
                
                # Aguardar próximo ciclo (30 segundos)
                time.sleep(30)
                
                # A cada 10 ciclos (5 minutos), fazer um print de status
                if contador % 10 == 0:
                    self.logger.info(f"🕐 Sistema rodando há {contador * 0.5:.1f} minutos")
                    
            except KeyboardInterrupt:
                self.logger.info("⏹️ Monitoramento interrompido pelo usuário")
                break
            except Exception as e:
                self.logger.error(f"❌ Erro no monitoramento: {e}")
                time.sleep(10)  # Aguardar antes de tentar novamente
                
    def executar_sistema_completo(self):
        """Executa o sistema completo de login e monitoramento"""
        try:
            self.logger.info("🎯 INICIANDO SISTEMA CHROME DEBUG LOGIN")
            self.logger.info("=" * 60)
            
            # 1. Iniciar Chrome Debug
            if not self.iniciar_chrome_debug():
                return False
                
            # 2. Fazer login
            if not self.fazer_login_betano():
                return False
                
            # 3. Navegar para Baccarat
            if not self.navegar_para_baccarat():
                return False
                
            # 4. Monitorar em tempo real
            self.monitorar_tempo_real()
            
        except Exception as e:
            self.logger.error(f"❌ Erro no sistema: {e}")
        finally:
            if self.driver:
                self.logger.info("🔚 Fechando navegador...")
                # Não fechar automaticamente para deixar debug ativo
                # self.driver.quit()
                
    def __del__(self):
        """Destructor para limpar recursos"""
        if hasattr(self, 'driver') and self.driver:
            try:
                self.driver.quit()
            except:
                pass

def main():
    """Função principal"""
    sistema = SistemaChromeDebugLogin()
    sistema.executar_sistema_completo()

if __name__ == "__main__":
    main()
