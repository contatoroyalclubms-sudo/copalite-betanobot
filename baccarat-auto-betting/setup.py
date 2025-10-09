"""
🛠️ SETUP SCRIPT
Script de configuração e instalação do Sistema de Automação Baccarat
"""

import os
import sys
import subprocess
import platform
from pathlib import Path
import shutil


def print_header(title: str):
    """Imprime cabeçalho estilizado"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def check_python_version():
    """Verifica versão do Python"""
    print_header("🐍 VERIFICANDO PYTHON")
    
    version = sys.version_info
    print(f"Versão do Python: {version.major}.{version.minor}.{version.micro}")
    
    if version < (3, 8):
        print("❌ Python 3.8 ou superior é necessário!")
        print("   Baixe em: https://www.python.org/downloads/")
        return False
    
    print("✅ Versão do Python adequada!")
    return True


def install_dependencies():
    """Instala dependências do Python"""
    print_header("📦 INSTALANDO DEPENDÊNCIAS")
    
    try:
        print("Instalando pacotes Python...")
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "--upgrade", "pip"
        ])
        
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
        ])
        
        print("✅ Dependências Python instaladas!")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro na instalação das dependências: {e}")
        return False


def install_playwright():
    """Instala navegadores do Playwright"""
    print_header("🌐 CONFIGURANDO PLAYWRIGHT")
    
    try:
        print("Instalando navegadores Playwright...")
        subprocess.check_call([
            sys.executable, "-m", "playwright", "install", "chromium"
        ])
        
        print("✅ Playwright configurado!")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro na configuração do Playwright: {e}")
        return False


def create_directories():
    """Cria estrutura de diretórios"""
    print_header("📁 CRIANDO ESTRUTURA")
    
    directories = [
        "logs",
        "logs/sessions", 
        "screenshots",
        "data",
        "backups"
    ]
    
    for directory in directories:
        dir_path = Path(directory)
        dir_path.mkdir(exist_ok=True, parents=True)
        print(f"✅ Criado: {directory}/")
    
    return True


def create_launch_scripts():
    """Cria scripts de inicialização convenientes"""
    print_header("🚀 CRIANDO SCRIPTS DE INICIALIZAÇÃO")
    
    # Script Windows
    batch_script = """@echo off
title Sistema de Automacao Baccarat
echo.
echo ╔══════════════════════════════════════════════════════════════════════════════╗
echo ║                     🤖 SISTEMA DE AUTOMAÇÃO BACCARAT                        ║
echo ║                              Powered by MCP                                  ║
echo ╚══════════════════════════════════════════════════════════════════════════════╝
echo.
echo Iniciando sistema...
echo.
python main.py %*
pause
"""
    
    with open("start_baccarat.bat", "w", encoding="utf-8") as f:
        f.write(batch_script)
    
    # Script Linux/Mac
    shell_script = """#!/bin/bash
clear
echo "╔══════════════════════════════════════════════════════════════════════════════╗"
echo "║                     🤖 SISTEMA DE AUTOMAÇÃO BACCARAT                        ║"
echo "║                              Powered by MCP                                  ║"
echo "╚══════════════════════════════════════════════════════════════════════════════╝"
echo
echo "Iniciando sistema..."
echo
python3 main.py "$@"
"""
    
    with open("start_baccarat.sh", "w", encoding="utf-8") as f:
        f.write(shell_script)
    
    # Tornar executável no Linux/Mac
    if platform.system() != "Windows":
        os.chmod("start_baccarat.sh", 0o755)
    
    print("✅ Scripts de inicialização criados:")
    print("   • start_baccarat.bat (Windows)")
    print("   • start_baccarat.sh (Linux/Mac)")
    
    return True


def test_installation():
    """Testa a instalação"""
    print_header("🧪 TESTANDO INSTALAÇÃO")
    
    try:
        # Testar imports principais
        print("Testando imports...")
        
        import playwright
        print("  ✅ Playwright")
        
        import yaml
        print("  ✅ PyYAML")
        
        import numpy
        print("  ✅ NumPy")
        
        import pandas  
        print("  ✅ Pandas")
        
        # Verificar arquivos principais
        print("\nVerificando arquivos...")
        
        required_files = [
            "main.py",
            "requirements.txt", 
            "config/config.yaml",
            "config/selectors.json",
            "src/auto_betting_system.py",
            "src/pattern_analyzer.py",
            "src/kelly_manager.py",
            "src/selector_discovery.py"
        ]
        
        for file_path in required_files:
            if Path(file_path).exists():
                print(f"  ✅ {file_path}")
            else:
                print(f"  ❌ {file_path}")
                return False
        
        print("\n✅ Instalação validada com sucesso!")
        return True
        
    except ImportError as e:
        print(f"❌ Erro na importação: {e}")
        return False


def show_usage_instructions():
    """Mostra instruções de uso"""
    print_header("📖 INSTRUÇÕES DE USO")
    
    instructions = """
🚀 COMO USAR O SISTEMA:

1. CONFIGURAÇÃO INICIAL:
   • Edite config/config.yaml com suas credenciais
   • Ajuste parâmetros de risco conforme necessário
   • Configure bankroll inicial

2. EXECUÇÃO BÁSICA:
   • Windows: execute start_baccarat.bat
   • Linux/Mac: execute ./start_baccarat.sh
   • Ou diretamente: python main.py

3. OPÇÕES DE LINHA DE COMANDO:
   • --platform betano|stake|blaze  (escolher plataforma)
   • --bankroll 1000               (definir bankroll)
   • --dry-run                     (modo simulação)
   • --headless                    (sem interface gráfica)
   • --debug                       (logs detalhados)

4. EXEMPLOS:
   python main.py --platform stake --bankroll 500 --dry-run
   python main.py --headless --max-time 240

5. MONITORAMENTO:
   • Logs salvos em logs/
   • Relatórios em logs/sessions/
   • Screenshots em screenshots/

6. SEGURANÇA:
   • Sistema possui proteções de stop-loss
   • Limite de drawdown automático
   • Controle de tempo de sessão

⚠️  IMPORTANTE:
   • Sempre teste em modo --dry-run primeiro
   • Configure limites de risco conservadores
   • Monitore o sistema regularmente
   • Use apenas com capital que pode perder

📧 SUPORTE:
   • Consulte logs/ para diagnósticos
   • Verifique config/config.yaml para ajustes
   • README.md contém informações detalhadas
"""
    
    print(instructions)


def main():
    """Função principal do setup"""
    print("🛠️ CONFIGURADOR DO SISTEMA BACCARAT")
    print("Versão 1.0 - Powered by MCP")
    
    if not check_python_version():
        return 1
    
    if not install_dependencies():
        return 1
    
    if not install_playwright():
        return 1
    
    if not create_directories():
        return 1
    
    if not create_launch_scripts():
        return 1
    
    if not test_installation():
        return 1
    
    print_header("✅ CONFIGURAÇÃO CONCLUÍDA")
    print("Sistema instalado e configurado com sucesso!")
    
    show_usage_instructions()
    
    return 0


if __name__ == "__main__":
    exit_code = main()
    
    if exit_code == 0:
        print("\n🎉 Setup concluído! O sistema está pronto para uso.")
        print("Execute 'python main.py --help' para ver todas as opções.")
    else:
        print("\n❌ Setup falhou. Verifique os erros acima.")
    
    input("\nPressione Enter para continuar...")
    sys.exit(exit_code)
