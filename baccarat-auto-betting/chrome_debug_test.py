"""
🔗 CHROME DEBUG CONNECTOR
Script para conectar e testar o Chrome Debug
"""

import asyncio
import subprocess
import time
import requests
from playwright.async_api import async_playwright
import sys
from pathlib import Path

# Adicionar src ao path
sys.path.append(str(Path(__file__).parent / "src"))

from src.pattern_analyzer import PatternAnalyzer, GameResult
from src.kelly_manager import KellyManager

class ChromeDebugConnector:
    """Conector para Chrome Debug"""
    
    def __init__(self):
        self.browser = None
        self.context = None
        self.page = None
        self.debug_port = 9222
        
    def check_chrome_debug_running(self) -> bool:
        """Verifica se Chrome Debug está rodando"""
        try:
            response = requests.get(f"http://localhost:{self.debug_port}/json", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def start_chrome_debug(self) -> bool:
        """Inicia Chrome Debug se não estiver rodando"""
        if self.check_chrome_debug_running():
            print("✅ Chrome Debug já está rodando!")
            return True
        
        print("🚀 Iniciando Chrome Debug...")
        
        # Comando para Windows
        chrome_cmd = [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            "--remote-debugging-port=9222",
            "--user-data-dir=C:\\chrome-debug",
            "--disable-features=VizDisplayCompositor",
            "--disable-blink-features=AutomationControlled"
        ]
        
        try:
            subprocess.Popen(chrome_cmd, shell=False)
            print("⏳ Aguardando Chrome Debug inicializar...")
            
            # Aguardar até 10 segundos para Chrome inicializar
            for i in range(10):
                time.sleep(1)
                if self.check_chrome_debug_running():
                    print("✅ Chrome Debug iniciado com sucesso!")
                    return True
                print(f"   Tentativa {i+1}/10...")
            
            print("❌ Timeout: Chrome Debug não inicializou")
            return False
            
        except Exception as e:
            print(f"❌ Erro ao iniciar Chrome Debug: {e}")
            return False
    
    async def connect_to_chrome(self) -> bool:
        """Conecta ao Chrome Debug usando Playwright"""
        try:
            print("🔗 Conectando ao Chrome Debug...")
            
            playwright = await async_playwright().start()
            
            # Conectar ao Chrome Debug
            self.browser = await playwright.chromium.connect_over_cdp(
                f"http://localhost:{self.debug_port}"
            )
            
            print("✅ Conectado ao Chrome Debug!")
            
            # Listar contextos disponíveis
            contexts = self.browser.contexts
            print(f"📋 Contextos disponíveis: {len(contexts)}")
            
            if contexts:
                self.context = contexts[0]
                pages = self.context.pages
                print(f"📄 Páginas disponíveis: {len(pages)}")
                
                if pages:
                    # Usar primeira página disponível
                    self.page = pages[0]
                    current_url = self.page.url
                    print(f"🌐 Página atual: {current_url}")
                else:
                    # Criar nova página se necessário
                    self.page = await self.context.new_page()
                    print("🆕 Nova página criada")
            else:
                # Criar novo contexto se necessário
                self.context = await self.browser.new_context()
                self.page = await self.context.new_page()
                print("🆕 Novo contexto e página criados")
            
            return True
            
        except Exception as e:
            print(f"❌ Erro ao conectar: {e}")
            return False
    
    async def test_betano_access(self) -> bool:
        """Testa acesso ao Betano"""
        try:
            print("\n🎯 Testando acesso ao Betano...")
            
            # Ir para Betano
            await self.page.goto("https://www.betano.bet.br")
            await self.page.wait_for_load_state('networkidle', timeout=15000)
            
            title = await self.page.title()
            print(f"📄 Título da página: {title}")
            
            # Verificar se está na página correta
            if "betano" in title.lower():
                print("✅ Acesso ao Betano confirmado!")
                
                # Verificar se está logado
                login_indicators = [
                    'text="Entrar"',
                    'text="Login"', 
                    'button:has-text("Entrar")'
                ]
                
                logged_out = False
                for indicator in login_indicators:
                    try:
                        element = await self.page.query_selector(indicator)
                        if element:
                            logged_out = True
                            break
                    except:
                        continue
                
                if logged_out:
                    print("🔐 Usuário não está logado")
                else:
                    print("✅ Usuário parece estar logado!")
                
                # Verificar saldo se logado
                balance_selectors = [
                    '.balance', 
                    '.wallet', 
                    '[data-testid="balance"]',
                    '.user-balance'
                ]
                
                for selector in balance_selectors:
                    try:
                        balance_element = await self.page.query_selector(selector)
                        if balance_element:
                            balance_text = await balance_element.text_content()
                            if balance_text and any(char.isdigit() for char in balance_text):
                                print(f"💰 Saldo detectado: {balance_text}")
                                break
                    except:
                        continue
                
                return True
            else:
                print("❌ Página não é do Betano")
                return False
                
        except Exception as e:
            print(f"❌ Erro ao testar Betano: {e}")
            return False
    
    async def run_automation_demo(self):
        """Executa uma demonstração da automação"""
        print("\n🤖 INICIANDO DEMONSTRAÇÃO DE AUTOMAÇÃO")
        print("=" * 50)
        
        # Inicializar componentes
        pattern_analyzer = PatternAnalyzer(max_history=50)
        kelly_manager = KellyManager(initial_bankroll=1000.0)
        
        session_id = kelly_manager.start_session("chrome_debug_demo")
        print(f"🎯 Sessão iniciada: {session_id}")
        
        # Simular alguns resultados para demonstrar análise
        import random
        from datetime import datetime
        
        results = [GameResult.BANKER, GameResult.PLAYER, GameResult.TIE]
        weights = [0.46, 0.44, 0.10]
        
        print("\n📊 Simulando análise de padrões...")
        for i in range(15):
            result = random.choices(results, weights=weights)[0]
            timestamp = datetime.now().isoformat()
            
            pattern_analyzer.add_game_result(result, i+1, timestamp, 1)
            print(f"Round {i+1:2d}: {result.value}")
            
            if i >= 5:  # Começar análise após 5 rounds
                prediction = pattern_analyzer.predict_next_result()
                print(f"   Predição: {prediction.next_result.value} (confiança: {prediction.confidence:.0%})")
                
                if prediction.confidence >= 0.60:
                    bet_type = prediction.next_result.value.lower()
                    bet_size, kelly_info = kelly_manager.calculate_bet_size(
                        bet_type, prediction.confidence
                    )
                    
                    if bet_size > 0:
                        print(f"   💡 Recomendação: Apostar ${bet_size:.0f} em {bet_type.upper()}")
        
        # Estatísticas finais
        stats = pattern_analyzer.get_statistics()
        print(f"\n📈 ESTATÍSTICAS:")
        print(f"   Banker: {stats['banker_percentage']:.1f}%")
        print(f"   Player: {stats['player_percentage']:.1f}%") 
        print(f"   Tie: {stats['tie_percentage']:.1f}%")
        print(f"   Padrões detectados: {stats['patterns_detected']}")
        
        kelly_manager.end_session()
        print("✅ Demonstração concluída!")
    
    async def cleanup(self):
        """Limpa recursos"""
        try:
            if self.page:
                await self.page.close()
            if self.browser:
                await self.browser.close()
            print("🧹 Recursos limpos")
        except Exception as e:
            print(f"⚠️ Erro na limpeza: {e}")


async def main():
    """Função principal"""
    print("🔗 CHROME DEBUG CONNECTOR")
    print("=" * 40)
    
    connector = ChromeDebugConnector()
    
    try:
        # Verificar/iniciar Chrome Debug
        if not connector.start_chrome_debug():
            print("❌ Não foi possível iniciar Chrome Debug")
            return 1
        
        # Conectar ao Chrome
        if not await connector.connect_to_chrome():
            print("❌ Não foi possível conectar ao Chrome")
            return 1
        
        # Testar acesso ao Betano
        if not await connector.test_betano_access():
            print("⚠️ Problemas no acesso ao Betano, mas continuando...")
        
        # Executar demonstração
        await connector.run_automation_demo()
        
        print("\n🎉 TESTE COMPLETO CONCLUÍDO!")
        print("\nO Chrome Debug está pronto para uso com o sistema de automação.")
        print("Execute: python main.py --platform betano --bankroll 1000")
        
        return 0
        
    except KeyboardInterrupt:
        print("\n👤 Teste interrompido pelo usuário")
        return 0
    except Exception as e:
        print(f"\n❌ Erro no teste: {e}")
        return 1
    finally:
        await connector.cleanup()


if __name__ == "__main__":
    print("🧪 Teste do Chrome Debug Connector")
    print("Pressione Ctrl+C para interromper")
    print()
    
    exit_code = asyncio.run(main())
    input("\nPressione Enter para continuar...")
    sys.exit(exit_code)
