#!/usr/bin/env python3
"""
🔗 INTEGRADOR CHROME DEBUG → SISTEMA MCP
Ponte entre captura real-time e sistema de análise existente
Mantém Telegram intocado, apenas alimenta com dados reais

Autor: Sistema MCP Ultra-Precision
Data: 09/10/2025 16:30
Missão: Integração transparente Chrome → MCP → Telegram
"""

import asyncio
import json
import logging
from datetime import datetime
from typing import Dict, List, Optional, Any
import sys
import os

# Importar sistemas
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'betano_analyzer'))

from chrome_debug_connector import ChromeDebugConnector

class ChromeToMCPBridge:
    """
    🔗 PONTE CHROME DEBUG → SISTEMA MCP
    
    Função: Capturar dados reais via Chrome Debug e alimentar
    o sistema MCP/Telegram existente SEM ALTERAR NADA
    """
    
    def __init__(self):
        self.setup_logging()
        self.logger.info("🔗 Iniciando Bridge Chrome → MCP")
        
        # Chrome Debug
        self.chrome_connector = ChromeDebugConnector(debug_port=9224)
        
        # Dados coletados
        self.current_game_data = {}
        self.last_game_number = 0
        
        # Estatísticas integradas
        self.integrated_stats = {
            "total_games_captured": 0,
            "data_points_sent": 0,
            "errors_handled": 0,
            "bridge_uptime_start": datetime.now()
        }
        
    def setup_logging(self):
        """Configura logging da Bridge"""
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger('ChromeMCPBridge')
        
        # Handler para arquivo específico
        handler = logging.FileHandler('chrome_mcp_bridge.log', encoding='utf-8')
        handler.setFormatter(logging.Formatter(
            '%(asctime)s - Bridge - %(levelname)s - %(message)s'
        ))
        self.logger.addHandler(handler)
    
    async def start_bridge(self):
        """Inicia a ponte Chrome → MCP"""
        self.logger.info("🚀 Iniciando Chrome → MCP Bridge")
        
        try:
            # Inicia Chrome Debug
            if await self.chrome_connector.start_full_monitoring():
                self.logger.info("✅ Chrome Debug conectado")
                
                # Inicia loop de integração
                await self.integration_loop()
            else:
                self.logger.error("❌ Falha ao conectar Chrome Debug")
                
        except Exception as e:
            self.logger.error(f"❌ Erro Bridge: {e}")
    
    async def integration_loop(self):
        """Loop principal de integração"""
        self.logger.info("🔄 Iniciando loop de integração contínua")
        
        while True:
            try:
                # Captura dados real-time do Chrome
                chrome_data = await self.chrome_connector.get_real_time_data()
                
                if chrome_data and self.is_new_game_data(chrome_data):
                    # Processa novos dados
                    processed_data = self.process_chrome_data(chrome_data)
                    
                    # Alimenta sistema MCP (mantém funcionamento existente)
                    await self.feed_to_mcp_system(processed_data)
                    
                    # Atualiza estatísticas
                    self.update_stats(processed_data)
                    
                # Monitora saúde da bridge
                await self.health_check()
                
                await asyncio.sleep(2)  # Check a cada 2 segundos
                
            except Exception as e:
                self.logger.error(f"❌ Erro loop integração: {e}")
                self.integrated_stats["errors_handled"] += 1
                await asyncio.sleep(5)
    
    def is_new_game_data(self, data: Dict) -> bool:
        """Verifica se são dados de novo jogo"""
        current_game = data.get('gameNumber', 0)
        
        if current_game > self.last_game_number:
            self.last_game_number = current_game
            return True
        
        # Ou se houve mudança significativa nos dados
        if data != self.current_game_data:
            return True
            
        return False
    
    def process_chrome_data(self, chrome_data: Dict) -> Dict:
        """Processa dados do Chrome para formato MCP"""
        try:
            # Converte dados Chrome para formato esperado pelo MCP
            processed = {
                "timestamp": datetime.now().isoformat(),
                "source": "chrome_debug_real_time",
                "game_number": chrome_data.get('gameNumber', 0),
                "table_id": chrome_data.get('tableId', ''),
                "statistics": {
                    "player_wins": chrome_data.get('playerWins', 0),
                    "banker_wins": chrome_data.get('bankerWins', 0),
                    "tie_wins": chrome_data.get('ties', 0),
                    "total_games": chrome_data.get('playerWins', 0) + chrome_data.get('bankerWins', 0) + chrome_data.get('ties', 0)
                },
                "betting_info": {
                    "time_left": chrome_data.get('bettingTimeLeft', 0),
                    "dealer_name": chrome_data.get('dealerName', ''),
                    "table_limits": chrome_data.get('tableLimits', {})
                },
                "results_sequence": chrome_data.get('results', []),
                "confidence_level": 0.95,  # Dados reais = alta confiança
                "data_quality": "REAL_TIME_CHROME_CAPTURE"
            }
            
            # Atualiza dados atuais
            self.current_game_data = chrome_data.copy()
            
            self.logger.info(f"📊 Dados processados - Jogo #{processed['game_number']}: "
                           f"P:{processed['statistics']['player_wins']} "
                           f"B:{processed['statistics']['banker_wins']} "
                           f"T:{processed['statistics']['tie_wins']}")
            
            return processed
            
        except Exception as e:
            self.logger.error(f"❌ Erro processamento dados: {e}")
            return {}
    
    async def feed_to_mcp_system(self, processed_data: Dict):
        """Alimenta sistema MCP com dados reais (sem alterar Telegram)"""
        try:
            # Salva dados para o sistema existente usar
            data_file = "real_time_chrome_data.json"
            
            with open(data_file, 'w', encoding='utf-8') as f:
                json.dump(processed_data, f, indent=2, ensure_ascii=False)
            
            # Atualiza arquivo de status
            status = {
                "last_update": datetime.now().isoformat(),
                "source": "chrome_debug_real_time",
                "data_available": True,
                "game_number": processed_data.get('game_number', 0),
                "total_games": processed_data['statistics']['total_games'],
                "confidence": processed_data.get('confidence_level', 0.95)
            }
            
            with open("chrome_data_status.json", 'w', encoding='utf-8') as f:
                json.dump(status, f, indent=2, ensure_ascii=False)
            
            self.logger.info("✅ Dados alimentados para sistema MCP")
            self.integrated_stats["data_points_sent"] += 1
            
        except Exception as e:
            self.logger.error(f"❌ Erro alimentar MCP: {e}")
    
    def update_stats(self, data: Dict):
        """Atualiza estatísticas da bridge"""
        self.integrated_stats["total_games_captured"] += 1
        
        # Log estatísticas a cada 10 jogos
        if self.integrated_stats["total_games_captured"] % 10 == 0:
            uptime = datetime.now() - self.integrated_stats["bridge_uptime_start"]
            
            stats_log = {
                "uptime": str(uptime).split('.')[0],
                "games_captured": self.integrated_stats["total_games_captured"],
                "data_points_sent": self.integrated_stats["data_points_sent"],
                "errors_handled": self.integrated_stats["errors_handled"],
                "success_rate": f"{(self.integrated_stats['data_points_sent'] / max(1, self.integrated_stats['total_games_captured'])) * 100:.1f}%"
            }
            
            self.logger.info(f"📈 Stats Bridge: {json.dumps(stats_log)}")
    
    async def health_check(self):
        """Verifica saúde da bridge"""
        try:
            # Verifica se Chrome ainda está rodando
            if not self.chrome_connector.process or self.chrome_connector.process.poll() is not None:
                self.logger.warning("⚠️ Chrome Debug desconectado - tentando reconectar...")
                await self.chrome_connector.start_full_monitoring()
            
            # Verifica se WebSocket está ativo
            if not self.chrome_connector.websocket or self.chrome_connector.websocket.closed:
                self.logger.warning("⚠️ WebSocket desconectado - reconectando...")
                await self.chrome_connector.connect_websocket()
                
        except Exception as e:
            self.logger.error(f"❌ Erro health check: {e}")
    
    async def shutdown(self):
        """Desliga bridge de forma segura"""
        self.logger.info("🛑 Desligando Chrome → MCP Bridge")
        
        try:
            self.chrome_connector.cleanup()
            
            # Salva estatísticas finais
            final_stats = {
                "shutdown_time": datetime.now().isoformat(),
                "total_runtime": str(datetime.now() - self.integrated_stats["bridge_uptime_start"]).split('.')[0],
                **self.integrated_stats
            }
            
            with open("bridge_final_stats.json", 'w', encoding='utf-8') as f:
                json.dump(final_stats, f, indent=2, ensure_ascii=False)
            
            self.logger.info("✅ Bridge desligada com segurança")
            
        except Exception as e:
            self.logger.error(f"❌ Erro shutdown: {e}")

async def main():
    """Função principal da Bridge"""
    print("🔗 INICIANDO CHROME → MCP BRIDGE")
    print("=" * 50)
    print("📥 Chrome Debug: Captura dados reais")
    print("📤 Sistema MCP: Recebe dados processados")
    print("📱 Telegram: Mantido 100% intocado")
    print("=" * 50)
    
    bridge = ChromeToMCPBridge()
    
    try:
        await bridge.start_bridge()
    except KeyboardInterrupt:
        print("\n⏹️ Parando Bridge...")
    finally:
        await bridge.shutdown()

if __name__ == "__main__":
    asyncio.run(main())
