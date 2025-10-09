#!/usr/bin/env python3
"""
🚀 SISTEMA AUTOMATIZADO COMPLETO 24/7
Integração total: Chrome Debug + IA Agent + Sistemas Existentes
Automação 100% tempo real sem simulador

Autor: Sistema MCP Ultra-Precision
Data: 09/10/2025 16:25
Missão: Sistema totalmente automatizado 24 horas
"""

import asyncio
import sys
import os
from pathlib import Path

# Adiciona paths
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))
sys.path.insert(0, str(current_dir / "betano_analyzer"))

# Importa sistemas criados
from ia_monitoring_agent_24_7 import IAMonitoringAgent24_7
from chrome_debug_connector import ChromeDebugConnector
from chrome_mcp_bridge import ChromeToMCPBridge

async def start_complete_automated_system():
    """
    🚀 INICIA SISTEMA COMPLETAMENTE AUTOMATIZADO
    
    Componentes ativos:
    1. Chrome Debug Bridge - Captura real-time integrada
    2. IA Monitoring Agent - Supervisão 24/7
    3. Sistema MCP - Análise e Telegram (MANTIDO)
    4. Auto-correção e monitoramento
    """
    
    print("🚀 INICIANDO SISTEMA AUTOMATIZADO COMPLETO 24/7")
    print("=" * 70)
    print("🔗 Chrome Bridge: Captura real + integração MCP")
    print("🤖 IA Agent: Monitoramento e supervisão 24/7") 
    print("📱 Telegram: Sistema existente MANTIDO")
    print("🧠 MCP Systems: Análise inteligente ativa")
    print("🔧 Auto-Fix: Correção automática de erros")
    print("⚡ Automação: 100% automatizado tempo real")
    print("=" * 70)
    
    # Inicia Chrome → MCP Bridge (sistema integrado)
    print("\n🔗 Iniciando Chrome → MCP Bridge...")
    chrome_bridge = ChromeToMCPBridge()
    
    # Inicia IA Monitoring Agent
    print("🤖 Iniciando IA Monitoring Agent 24/7...")
    ia_agent = IAMonitoringAgent24_7()
    
    try:
        # Task 1: Chrome Bridge para captura + integração
        bridge_task = asyncio.create_task(
            chrome_bridge.start_bridge(),
            name="ChromeMCPBridge"
        )
        
        # Task 2: IA Agent para supervisão 24/7
        ia_task = asyncio.create_task(
            ia_agent.start_monitoring(),
            name="IAMonitoringAgent"
        )
        
        print("✅ Todos os sistemas iniciados!")
        print("\n🎯 SISTEMA TOTALMENTE OPERACIONAL")
        print("📊 Chrome capturando dados reais em tempo real")
        print("🔗 Bridge alimentando sistema MCP automaticamente")
        print("📱 Telegram continuará enviando sinais normalmente")
        print("🤖 IA supervisionando tudo 24/7")
        print("🔄 Pressione Ctrl+C para parar")
        
        # Aguarda ambos os sistemas rodarem
        await asyncio.gather(bridge_task, ia_task)
        
    except KeyboardInterrupt:
        print("\n⏹️ Recebido sinal de parada...")
        
    except Exception as e:
        print(f"\n❌ Erro no sistema: {e}")
        
    finally:
        print("🛑 Desligando sistema...")
        await chrome_bridge.shutdown()
        await ia_agent.shutdown()
        print("✅ Sistema desligado com segurança")

if __name__ == "__main__":
    # Roda o sistema completo
    asyncio.run(start_complete_automated_system())
