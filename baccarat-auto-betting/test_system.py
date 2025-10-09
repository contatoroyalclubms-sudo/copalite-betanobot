"""
🧪 SISTEMA DE TESTES
Script de validação completa do Sistema de Automação Baccarat
"""

import asyncio
import sys
import os
from pathlib import Path
import json
import yaml
import traceback

# Adicionar src ao path
sys.path.append(str(Path(__file__).parent / "src"))

from src.pattern_analyzer import PatternAnalyzer, GameResult
from src.kelly_manager import KellyManager
from src.selector_discovery import SelectorDiscovery
from datetime import datetime


class TestSuite:
    """Suite de testes para validação do sistema"""
    
    def __init__(self):
        self.tests_passed = 0
        self.tests_failed = 0
        self.test_results = []
    
    def run_test(self, test_name: str, test_func):
        """Executa um teste individual"""
        print(f"🧪 {test_name}...", end=" ")
        
        try:
            result = test_func()
            if result:
                print("✅ PASSOU")
                self.tests_passed += 1
                self.test_results.append((test_name, True, None))
            else:
                print("❌ FALHOU")
                self.tests_failed += 1
                self.test_results.append((test_name, False, "Teste retornou False"))
        except Exception as e:
            print(f"❌ ERRO: {e}")
            self.tests_failed += 1
            self.test_results.append((test_name, False, str(e)))
    
    async def run_async_test(self, test_name: str, test_func):
        """Executa um teste assíncrono"""
        print(f"🧪 {test_name}...", end=" ")
        
        try:
            result = await test_func()
            if result:
                print("✅ PASSOU")
                self.tests_passed += 1
                self.test_results.append((test_name, True, None))
            else:
                print("❌ FALHOU")
                self.tests_failed += 1
                self.test_results.append((test_name, False, "Teste retornou False"))
        except Exception as e:
            print(f"❌ ERRO: {e}")
            self.tests_failed += 1
            self.test_results.append((test_name, False, str(e)))


def test_imports():
    """Testa importações de módulos"""
    try:
        import playwright
        import yaml
        import numpy
        import pandas
        return True
    except ImportError:
        return False


def test_pattern_analyzer():
    """Testa analisador de padrões"""
    try:
        analyzer = PatternAnalyzer(max_history=100)
        
        # Adicionar alguns resultados simulados
        results = [
            GameResult.BANKER, GameResult.PLAYER, GameResult.BANKER,
            GameResult.BANKER, GameResult.PLAYER, GameResult.TIE,
            GameResult.BANKER, GameResult.BANKER, GameResult.PLAYER
        ]
        
        for i, result in enumerate(results):
            timestamp = datetime.now().isoformat()
            analyzer.add_game_result(result, i+1, timestamp, 1)
        
        # Testar análises
        stats = analyzer.get_statistics()
        trends = analyzer.analyze_current_trends()
        prediction = analyzer.predict_next_result()
        
        # Validações básicas
        assert stats['total_games'] == len(results)
        assert trends['status'] == 'analyzed'
        assert prediction.confidence >= 0.0 and prediction.confidence <= 1.0
        
        return True
        
    except Exception as e:
        print(f"Erro no teste Pattern Analyzer: {e}")
        return False


def test_kelly_manager():
    """Testa gerenciador Kelly"""
    try:
        kelly = KellyManager(initial_bankroll=1000.0)
        
        # Iniciar sessão
        session_id = kelly.start_session("test_session")
        assert session_id == "test_session"
        
        # Calcular aposta
        bet_size, info = kelly.calculate_bet_size("banker", 0.6, 1.95)
        assert bet_size >= 0
        assert info['status'] in ['calculated', 'no_edge', 'protected']
        
        # Fazer aposta se válida
        if bet_size > 0:
            bet_id = kelly.place_bet("banker", bet_size, 1.95, 0.6)
            assert bet_id is not None
            
            # Resolver aposta
            resolution = kelly.resolve_bet(bet_id, "win")
            assert resolution['result'] == "win"
            assert resolution['profit_loss'] > 0
        
        # Obter métricas
        metrics = kelly.get_performance_metrics()
        assert 'bankroll' in metrics
        assert 'betting' in metrics
        
        # Finalizar sessão
        summary = kelly.end_session()
        assert 'session_id' in summary
        
        return True
        
    except Exception as e:
        print(f"Erro no teste Kelly Manager: {e}")
        return False


async def test_selector_discovery():
    """Testa descoberta de seletores"""
    try:
        from playwright.async_api import async_playwright
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context()
            page = await context.new_page()
            
            # Criar HTML de teste
            test_html = """
            <html>
            <body>
                <form id="login-form">
                    <input type="email" name="email" placeholder="Email">
                    <input type="password" name="password" placeholder="Password">
                    <button type="submit">Login</button>
                </form>
                <div class="game-area">
                    <button class="bet-banker">Banker</button>
                    <button class="bet-player">Player</button>
                    <div class="balance">$1000</div>
                </div>
            </body>
            </html>
            """
            
            await page.set_content(test_html)
            
            # Testar descoberta
            discovery = SelectorDiscovery(page, "test")
            selectors = await discovery.discover_login_selectors()
            
            # Verificar se encontrou seletores
            assert len(selectors) > 0
            
            await browser.close()
            return True
            
    except Exception as e:
        print(f"Erro no teste Selector Discovery: {e}")
        return False


def test_configuration_files():
    """Testa arquivos de configuração"""
    try:
        # Testar config.yaml
        config_path = Path("config/config.yaml")
        if config_path.exists():
            with open(config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
            
            # Validar estrutura básica
            required_sections = ['platform', 'betting', 'risk_management', 'browser']
            for section in required_sections:
                assert section in config, f"Seção {section} não encontrada"
        
        # Testar selectors.json
        selectors_path = Path("config/selectors.json")
        if selectors_path.exists():
            with open(selectors_path, 'r', encoding='utf-8') as f:
                selectors = json.load(f)
            
            # Verificar se tem pelo menos uma plataforma
            assert len(selectors) > 0, "Nenhum seletor encontrado"
        
        return True
        
    except Exception as e:
        print(f"Erro no teste de configuração: {e}")
        return False


def test_file_structure():
    """Testa estrutura de arquivos"""
    try:
        required_files = [
            "main.py",
            "setup.py", 
            "requirements.txt",
            "README.md",
            "src/__init__.py",
            "src/auto_betting_system.py",
            "src/pattern_analyzer.py", 
            "src/kelly_manager.py",
            "src/selector_discovery.py",
            "config/config.yaml",
            "config/selectors.json"
        ]
        
        for file_path in required_files:
            path = Path(file_path)
            assert path.exists(), f"Arquivo {file_path} não encontrado"
        
        required_dirs = [
            "src", "config", "logs"
        ]
        
        for dir_path in required_dirs:
            path = Path(dir_path)
            assert path.exists() and path.is_dir(), f"Diretório {dir_path} não encontrado"
        
        return True
        
    except Exception as e:
        print(f"Erro no teste de estrutura: {e}")
        return False


async def main():
    """Executa suite completa de testes"""
    print("🧪 SUITE DE TESTES - Sistema de Automação Baccarat")
    print("=" * 60)
    
    test_suite = TestSuite()
    
    # Testes síncronos
    print("\n📦 Testando Imports e Dependências...")
    test_suite.run_test("Imports de bibliotecas", test_imports)
    
    print("\n📁 Testando Estrutura de Arquivos...")
    test_suite.run_test("Estrutura de arquivos", test_file_structure)
    test_suite.run_test("Arquivos de configuração", test_configuration_files)
    
    print("\n🧠 Testando Componentes do Sistema...")
    test_suite.run_test("Pattern Analyzer", test_pattern_analyzer)
    test_suite.run_test("Kelly Manager", test_kelly_manager)
    
    # Testes assíncronos
    print("\n🌐 Testando Componentes Web...")
    await test_suite.run_async_test("Selector Discovery", test_selector_discovery)
    
    # Relatório final
    print("\n" + "=" * 60)
    print("📊 RELATÓRIO FINAL DE TESTES")
    print("=" * 60)
    
    total_tests = test_suite.tests_passed + test_suite.tests_failed
    success_rate = (test_suite.tests_passed / total_tests * 100) if total_tests > 0 else 0
    
    print(f"Total de testes: {total_tests}")
    print(f"✅ Passou: {test_suite.tests_passed}")
    print(f"❌ Falhou: {test_suite.tests_failed}")
    print(f"📈 Taxa de sucesso: {success_rate:.1f}%")
    
    if test_suite.tests_failed > 0:
        print("\n❌ TESTES QUE FALHARAM:")
        for name, passed, error in test_suite.test_results:
            if not passed:
                print(f"   • {name}: {error}")
    
    print("\n" + "=" * 60)
    
    if test_suite.tests_failed == 0:
        print("🎉 TODOS OS TESTES PASSARAM! Sistema validado com sucesso.")
        print("✅ O sistema está pronto para uso.")
        return 0
    else:
        print("⚠️ ALGUNS TESTES FALHARAM! Corrija os problemas antes de usar.")
        print("❌ Consulte os erros acima para mais detalhes.")
        return 1


if __name__ == "__main__":
    print("Executando testes do sistema...")
    print("Pressione Ctrl+C para interromper")
    print()
    
    try:
        exit_code = asyncio.run(main())
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n👤 Testes interrompidos pelo usuário")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Erro crítico nos testes: {e}")
        traceback.print_exc()
        sys.exit(1)
