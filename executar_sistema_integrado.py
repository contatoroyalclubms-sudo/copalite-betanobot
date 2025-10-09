#!/usr/bin/env python3
"""
🎯 SISTEMA INTEGRADO MCP ULTRA PRECISION + EVOLUTION GAMING
Sistema completo que integra captura de dados reais com análise ultra-precisa
Desenvolvido para resolver o problema de sincronização temporal

Autor: Sistema MCP Ultra-Precision
Data: 09/10/2025 18:30
Mesa: Baccarat A - Evolution Gaming - tableId=oytmvb9m1zysmc44
"""

import asyncio
import logging
import threading
import time
from datetime import datetime
import sys
import os

# Adicionar o diretório atual ao path para imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from evolution_realtime_capture import EvolutionRealtimeCapture
    from betano_analyzer.sistema_mcp_ultra_precision_cores import MCPUltraPrecisionComCores
    MODULES_AVAILABLE = True
except ImportError as e:
    MODULES_AVAILABLE = False
    print(f"❌ Erro ao importar módulos: {e}")

class SistemaIntegradoMCPEvolution:
    """Sistema integrado que combina captura real-time com análise MCP"""
    
    def __init__(self):
        self.logger = self.setup_logging()
        self.capture_thread = None
        self.mcp_thread = None
        self.running = False
        
        if MODULES_AVAILABLE:
            self.evolution_capture = EvolutionRealtimeCapture()
            self.mcp_system = MCPUltraPrecisionComCores()
            self.logger.info("✅ Todos os módulos carregados com sucesso")
        else:
            self.logger.error("❌ Módulos não disponíveis")
            
    def setup_logging(self):
        """Configura logging do sistema integrado"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - MCP Evolution - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('mcp_evolution_integrado.log', encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        return logging.getLogger(__name__)
    
    def run_evolution_capture(self):
        """Executa captura Evolution Gaming em thread separada"""
        try:
            self.logger.info("🚀 Iniciando captura Evolution Gaming...")
            asyncio.new_event_loop().run_until_complete(self.evolution_capture.start_capture())
        except Exception as e:
            self.logger.error(f"❌ Erro na captura Evolution: {e}")
    
    def run_mcp_analysis(self):
        """Executa análise MCP em thread separada"""
        try:
            self.logger.info("🧠 Iniciando sistema MCP Ultra Precision...")
            asyncio.new_event_loop().run_until_complete(self.mcp_system.iniciar_sistema_completo())
        except Exception as e:
            self.logger.error(f"❌ Erro no sistema MCP: {e}")
    
    def start_integrated_system(self):
        """Inicia o sistema integrado completo"""
        if not MODULES_AVAILABLE:
            self.logger.error("❌ Não é possível iniciar - módulos não disponíveis")
            return False
            
        self.running = True
        
        print("🎯" + "="*60)
        print("🎯 SISTEMA INTEGRADO MCP + EVOLUTION GAMING")  
        print("🎯" + "="*60)
        print(f"📅 Data/Hora: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
        print(f"🎮 Mesa: Baccarat A Evolution Gaming")
        print(f"🆔 Table ID: oytmvb9m1zysmc44")
        print(f"💰 Saldo Real: R$61,73")
        print(f"📊 Limites: R$5,00 - R$75.000,00")
        print(f"🔗 URL: https://betano-br.evo-games.com")
        print("🎯" + "="*60)
        print()
        
        try:
            # Iniciar captura Evolution Gaming
            self.capture_thread = threading.Thread(
                target=self.run_evolution_capture, 
                daemon=True, 
                name="EvolutionCapture"
            )
            self.capture_thread.start()
            self.logger.info("✅ Thread de captura Evolution iniciada")
            
            # Aguardar 10 segundos para estabilizar captura
            self.logger.info("⏳ Aguardando estabilização da captura...")
            time.sleep(10)
            
            # Iniciar sistema MCP
            self.mcp_thread = threading.Thread(
                target=self.run_mcp_analysis,
                daemon=True,
                name="MCPAnalysis" 
            )
            self.mcp_thread.start()
            self.logger.info("✅ Thread de análise MCP iniciada")
            
            # Monitorar sistema
            self.monitor_system()
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao iniciar sistema integrado: {e}")
            return False
            
        return True
    
    def monitor_system(self):
        """Monitora o sistema integrado"""
        self.logger.info("👁️ Monitoramento do sistema iniciado")
        
        try:
            while self.running:
                # Verificar status das threads
                capture_alive = self.capture_thread and self.capture_thread.is_alive()
                mcp_alive = self.mcp_thread and self.mcp_thread.is_alive()
                
                if not capture_alive:
                    self.logger.warning("⚠️ Thread de captura não está ativa")
                    
                if not mcp_alive:
                    self.logger.warning("⚠️ Thread MCP não está ativa")
                
                # Status geral
                if capture_alive and mcp_alive:
                    status = "🟢 ATIVO"
                elif capture_alive or mcp_alive:
                    status = "🟡 PARCIAL"
                else:
                    status = "🔴 INATIVO"
                
                # Log de status a cada 2 minutos
                self.logger.info(f"📊 Status Sistema: {status}")
                self.logger.info(f"📡 Captura: {'✅' if capture_alive else '❌'}")
                self.logger.info(f"🧠 MCP: {'✅' if mcp_alive else '❌'}")
                
                # Verificar se existe arquivo de dados reais
                if os.path.exists("evolution_realtime_data.json"):
                    self.logger.info("📄 Dados Evolution Gaming disponíveis")
                else:
                    self.logger.warning("⚠️ Arquivo de dados Evolution não encontrado")
                
                # Aguardar próxima verificação
                time.sleep(120)  # 2 minutos
                
        except KeyboardInterrupt:
            self.logger.info("⏹️ Interrompido pelo usuário")
            self.stop_system()
        except Exception as e:
            self.logger.error(f"❌ Erro no monitoramento: {e}")
    
    def stop_system(self):
        """Para o sistema integrado"""
        self.logger.info("🛑 Parando sistema integrado...")
        self.running = False
        
        # Aguardar threads terminarem
        if self.capture_thread and self.capture_thread.is_alive():
            self.capture_thread.join(timeout=5)
            
        if self.mcp_thread and self.mcp_thread.is_alive():
            self.mcp_thread.join(timeout=5)
            
        self.logger.info("✅ Sistema parado com sucesso")
    
    def status_report(self):
        """Gera relatório de status do sistema"""
        report = []
        report.append("📊 RELATÓRIO DO SISTEMA INTEGRADO")
        report.append("=" * 50)
        report.append(f"⏰ Hora: {datetime.now().strftime('%H:%M:%S')}")
        report.append(f"📅 Data: {datetime.now().strftime('%d/%m/%Y')}")
        
        # Status das threads
        if self.capture_thread:
            cap_status = "🟢 ATIVO" if self.capture_thread.is_alive() else "🔴 PARADO"
            report.append(f"📡 Captura Evolution: {cap_status}")
        
        if self.mcp_thread:
            mcp_status = "🟢 ATIVO" if self.mcp_thread.is_alive() else "🔴 PARADO"  
            report.append(f"🧠 Sistema MCP: {mcp_status}")
        
        # Verificar arquivos
        files_status = []
        if os.path.exists("evolution_realtime_data.json"):
            files_status.append("✅ Dados Evolution")
        else:
            files_status.append("❌ Dados Evolution")
            
        if os.path.exists("evolution_status.txt"):
            files_status.append("✅ Status Evolution")
        else:
            files_status.append("❌ Status Evolution")
            
        report.append(f"📄 Arquivos: {', '.join(files_status)}")
        
        return "\n".join(report)

def main():
    """Função principal"""
    print("🎯 SISTEMA MCP + EVOLUTION GAMING")
    print("Resolvendo problema de sincronização temporal...")
    print()
    
    if not MODULES_AVAILABLE:
        print("❌ Módulos necessários não estão disponíveis")
        print("Verifique se os arquivos estão no local correto:")
        print("- evolution_realtime_capture.py")
        print("- betano_analyzer/sistema_mcp_ultra_precision_cores.py")
        return
    
    sistema = SistemaIntegradoMCPEvolution()
    
    try:
        sucesso = sistema.start_integrated_system()
        if not sucesso:
            print("❌ Falha ao iniciar o sistema")
            return
            
    except KeyboardInterrupt:
        print("\n⏹️ Sistema interrompido pelo usuário")
        sistema.stop_system()
    except Exception as e:
        print(f"\n❌ Erro crítico: {e}")
        sistema.stop_system()
    
    print("\n✅ Execução finalizada")

if __name__ == "__main__":
    main()
