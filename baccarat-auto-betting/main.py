"""
🚀 MAIN LAUNCHER 
Launcher principal do Sistema de Automação Baccarat
"""

import asyncio
import sys
import os
from pathlib import Path
import argparse
import logging

# Adicionar src ao path
sys.path.append(str(Path(__file__).parent / "src"))

from src.auto_betting_system import AutoBettingSystem


def setup_cli_args():
    """Configura argumentos da linha de comando"""
    parser = argparse.ArgumentParser(
        description="Sistema de Automação Baccarat - MCP",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos de uso:
  python main.py                          # Execução padrão
  python main.py --config custom.yaml    # Usar configuração customizada
  python main.py --dry-run               # Modo simulação (sem apostas reais)
  python main.py --headless              # Executar sem interface gráfica
  python main.py --platform stake        # Usar plataforma específica
        """
    )
    
    parser.add_argument(
        '--config', '-c',
        type=str,
        default='config/config.yaml',
        help='Caminho para arquivo de configuração (padrão: config/config.yaml)'
    )
    
    parser.add_argument(
        '--platform', '-p',
        type=str,
        choices=['betano', 'stake', 'blaze'],
        default='betano',
        help='Plataforma de apostas (padrão: betano)'
    )
    
    parser.add_argument(
        '--dry-run', '-d',
        action='store_true',
        help='Modo simulação - não executa apostas reais'
    )
    
    parser.add_argument(
        '--headless',
        action='store_true',
        help='Executar navegador sem interface gráfica'
    )
    
    parser.add_argument(
        '--debug',
        action='store_true',
        help='Habilitar modo debug com logs detalhados'
    )
    
    parser.add_argument(
        '--bankroll', '-b',
        type=float,
        help='Bankroll inicial (sobrescreve configuração)'
    )
    
    parser.add_argument(
        '--max-time',
        type=int,
        default=480,
        help='Tempo máximo de execução em minutos (padrão: 8 horas)'
    )
    
    return parser.parse_args()


def validate_environment():
    """Valida se o ambiente está configurado corretamente"""
    errors = []
    
    # Verificar estrutura de diretórios
    required_dirs = ['src', 'config', 'logs']
    for dir_name in required_dirs:
        if not Path(dir_name).exists():
            errors.append(f"Diretório '{dir_name}' não encontrado")
    
    # Verificar arquivo de configuração
    config_file = Path('config/config.yaml')
    if not config_file.exists():
        errors.append("Arquivo config/config.yaml não encontrado")
    
    # Verificar requirements
    try:
        import playwright
        import yaml
        import numpy
        import pandas
    except ImportError as e:
        errors.append(f"Dependência não instalada: {e.name}")
    
    return errors


def print_banner():
    """Exibe banner do sistema"""
    banner = """
╔══════════════════════════════════════════════════════════════════════════════╗
║                     🤖 SISTEMA DE AUTOMAÇÃO BACCARAT                        ║
║                              Powered by MCP                                  ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  🎯 Análise Avançada de Padrões   │  💰 Gestão Kelly Criterion             ║
║  🎲 Automação Playwright          │  🛡️ Proteções de Risco                ║
║  🔍 Descoberta de Seletores       │  📊 Monitoramento em Tempo Real        ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""
    print(banner)


def print_system_info(args):
    """Exibe informações do sistema"""
    print("🔧 CONFIGURAÇÃO DO SISTEMA")
    print("=" * 50)
    print(f"📁 Configuração: {args.config}")
    print(f"🌐 Plataforma: {args.platform}")
    print(f"🖥️ Modo Headless: {'Sim' if args.headless else 'Não'}")
    print(f"🧪 Modo Simulação: {'Sim' if args.dry_run else 'Não'}")
    print(f"🐛 Debug: {'Habilitado' if args.debug else 'Desabilitado'}")
    if args.bankroll:
        print(f"💰 Bankroll: ${args.bankroll}")
    print(f"⏱️ Tempo Máximo: {args.max_time} minutos")
    print()


async def main():
    """Função principal"""
    try:
        # Parse argumentos
        args = setup_cli_args()
        
        # Exibir banner
        print_banner()
        
        # Validar ambiente
        print("🔍 VALIDANDO AMBIENTE...")
        errors = validate_environment()
        
        if errors:
            print("❌ ERROS ENCONTRADOS:")
            for error in errors:
                print(f"   • {error}")
            print("\n💡 Execute 'python setup.py' para configurar o ambiente")
            return 1
        
        print("✅ Ambiente validado com sucesso!")
        print()
        
        # Exibir informações do sistema
        print_system_info(args)
        
        # Configurar logging se debug habilitado
        if args.debug:
            logging.basicConfig(level=logging.DEBUG)
        
        # Inicializar sistema
        print("🚀 INICIALIZANDO SISTEMA...")
        system = AutoBettingSystem(config_path=args.config)
        
        # Aplicar configurações de linha de comando
        if args.headless:
            system.config['browser']['headless'] = True
        
        if args.bankroll:
            system.config['betting']['initial_bankroll'] = args.bankroll
        
        system.config['platform']['primary'] = args.platform
        
        # Modo dry-run
        if args.dry_run:
            print("🧪 MODO SIMULAÇÃO ATIVADO")
            system.config['simulation_mode'] = True
        
        print("✅ Sistema inicializado!")
        print()
        
        print("🎮 INICIANDO AUTOMAÇÃO...")
        print("Pressione Ctrl+C para parar a qualquer momento")
        print("=" * 50)
        
        # Executar sistema
        await system.run_complete_system()
        
        return 0
        
    except KeyboardInterrupt:
        print("\n\n👤 SISTEMA INTERROMPIDO PELO USUÁRIO")
        return 0
        
    except Exception as e:
        print(f"\n❌ ERRO CRÍTICO: {e}")
        import traceback
        # Sempre mostrar traceback em caso de erro crítico
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    # Verificar versão do Python
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ é necessário")
        sys.exit(1)
    
    # Executar sistema
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
