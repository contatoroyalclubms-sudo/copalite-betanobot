"""
MCP Client - Comunicação com servidor MCP
"""

import asyncio
import websockets
import json
import logging
from typing import Dict, Any, Callable, Optional
from dataclasses import dataclass
from datetime import datetime


@dataclass
class GameState:
    table_id: str
    round_number: int
    game_phase: str
    last_results: list
    statistics: dict
    balance: float
    bets_open: bool
    time_remaining: str
    bet_limits: dict
    timestamp: str


class MCPClient:
    def __init__(self, server_url: str = "ws://localhost:3001", robot_name: str = "BaccaratBot"):
        self.server_url = server_url
        self.robot_name = robot_name
        self.websocket = None
        self.client_id = None
        self.is_connected = False
        self.reconnect_attempts = 0
        self.max_reconnect_attempts = 5
        
        # Callbacks
        self.callbacks = {}
        
        # Game state
        self.current_game_state = None
        self.game_history = []
        
        # Logger
        self.logger = logging.getLogger(__name__)
        
    async def connect(self) -> bool:
        """Conecta ao servidor MCP"""
        try:
            self.logger.info(f"🔌 Conectando ao MCP Server: {self.server_url}")
            
            self.websocket = await websockets.connect(
                self.server_url,
                ping_interval=20,
                ping_timeout=10,
                close_timeout=5
            )
            
            # Registrar como robô
            await self.send_message({
                "type": "robot_connected",
                "name": self.robot_name,
                "version": "1.0.0",
                "timestamp": datetime.now().isoformat()
            })
            
            self.is_connected = True
            self.reconnect_attempts = 0
            
            self.logger.info("✅ Conectado ao MCP Server com sucesso")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao conectar: {e}")
            return False
    
    async def disconnect(self):
        """Desconecta do servidor MCP"""
        if self.websocket:
            await self.websocket.close()
            self.is_connected = False
            self.logger.info("🔌 Desconectado do MCP Server")
    
    async def send_message(self, data: Dict[str, Any]):
        """Envia mensagem para o servidor"""
        if self.websocket and not self.websocket.closed:
            message = json.dumps(data)
            await self.websocket.send(message)
            self.logger.debug(f"📤 Mensagem enviada: {data.get('type', 'unknown')}")
        else:
            self.logger.warning("⚠️ WebSocket não conectado - mensagem não enviada")
    
    async def listen(self):
        """Escuta mensagens do servidor"""
        try:
            async for message in self.websocket:
                try:
                    data = json.loads(message)
                    await self.handle_message(data)
                except json.JSONDecodeError as e:
                    self.logger.error(f"❌ Erro ao decodificar mensagem: {e}")
                except Exception as e:
                    self.logger.error(f"❌ Erro ao processar mensagem: {e}")
                    
        except websockets.exceptions.ConnectionClosed:
            self.logger.warning("🔌 Conexão WebSocket fechada")
            self.is_connected = False
            
            # Tentar reconectar
            if self.reconnect_attempts < self.max_reconnect_attempts:
                self.reconnect_attempts += 1
                self.logger.info(f"🔄 Tentativa de reconexão {self.reconnect_attempts}/{self.max_reconnect_attempts}")
                await asyncio.sleep(5)
                await self.connect()
                await self.listen()
        except Exception as e:
            self.logger.error(f"❌ Erro na escuta: {e}")
            self.is_connected = False
    
    async def handle_message(self, data: Dict[str, Any]):
        """Processa mensagens recebidas"""
        message_type = data.get("type", "unknown")
        
        self.logger.debug(f"📥 Mensagem recebida: {message_type}")
        
        # Handlers específicos
        if message_type == "connection_established":
            self.client_id = data.get("clientId")
            self.current_game_state = self.parse_game_state(data.get("gameState", {}))
            self.logger.info(f"🆔 ID do cliente: {self.client_id}")
            
        elif message_type == "initial_game_state":
            self.current_game_state = self.parse_game_state(data.get("data", {}))
            self.game_history = data.get("history", [])
            self.logger.info(f"📊 Estado inicial recebido - Mesa: {self.current_game_state.table_id}")
            
        elif message_type == "game_state_updated":
            previous_state = self.current_game_state
            self.current_game_state = self.parse_game_state(data.get("data", {}))
            
            # Trigger callback se registrado
            if "game_state_updated" in self.callbacks:
                await self.callbacks["game_state_updated"](
                    self.current_game_state, 
                    previous_state
                )
                
        elif message_type == "extension_connected":
            extension_id = data.get("extensionId")
            self.logger.info(f"🔌 Nova extensão conectada: {extension_id}")
            
        elif message_type == "heartbeat_ack":
            # Heartbeat confirmado
            pass
            
        # Callback genérico
        if message_type in self.callbacks:
            await self.callbacks[message_type](data)
    
    def parse_game_state(self, data: Dict[str, Any]) -> GameState:
        """Converte dados em GameState"""
        return GameState(
            table_id=data.get("tableId", "unknown"),
            round_number=data.get("roundNumber", 0),
            game_phase=data.get("gamePhase", "unknown"),
            last_results=data.get("lastResults", []),
            statistics=data.get("statistics", {"player": 0, "banker": 0, "tie": 0}),
            balance=data.get("balance", 0.0),
            bets_open=data.get("betsOpen", False),
            time_remaining=data.get("timeRemaining", "0"),
            bet_limits=data.get("betLimits", {"min": 5, "max": 75000}),
            timestamp=data.get("timestamp", datetime.now().isoformat())
        )
    
    def register_callback(self, event_type: str, callback: Callable):
        """Registra callback para evento específico"""
        self.callbacks[event_type] = callback
        self.logger.info(f"📋 Callback registrado para: {event_type}")
    
    async def request_game_state(self) -> Optional[GameState]:
        """Solicita estado atual do jogo"""
        await self.send_message({"type": "request_game_state"})
        
        # Aguardar resposta (timeout de 5 segundos)
        try:
            await asyncio.wait_for(self._wait_for_game_state(), timeout=5.0)
            return self.current_game_state
        except asyncio.TimeoutError:
            self.logger.warning("⏱️ Timeout ao solicitar estado do jogo")
            return None
    
    async def _wait_for_game_state(self):
        """Aguarda atualização do game state"""
        while True:
            if self.current_game_state:
                break
            await asyncio.sleep(0.1)
    
    async def place_bet(self, amount: float, bet_type: str) -> bool:
        """Envia sinal de aposta (via HTTP API)"""
        try:
            import aiohttp
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"http://localhost:3000/api/place-bet",
                    json={
                        "amount": amount,
                        "type": bet_type,
                        "robotId": self.client_id
                    }
                ) as response:
                    
                    if response.status == 200:
                        result = await response.json()
                        self.logger.info(f"💰 Aposta enviada: {amount} em {bet_type}")
                        return True
                    else:
                        error_text = await response.text()
                        self.logger.error(f"❌ Erro ao enviar aposta: {error_text}")
                        return False
                        
        except Exception as e:
            self.logger.error(f"❌ Erro na requisição de aposta: {e}")
            return False
    
    async def send_heartbeat(self):
        """Envia heartbeat para manter conexão"""
        if self.is_connected:
            await self.send_message({"type": "heartbeat"})
    
    async def start_heartbeat_loop(self):
        """Inicia loop de heartbeat"""
        while self.is_connected:
            await self.send_heartbeat()
            await asyncio.sleep(30)  # A cada 30 segundos
    
    async def run(self):
        """Executa cliente MCP completo"""
        if await self.connect():
            # Iniciar tasks assíncronos
            listen_task = asyncio.create_task(self.listen())
            heartbeat_task = asyncio.create_task(self.start_heartbeat_loop())
            
            try:
                # Aguardar tasks
                await asyncio.gather(listen_task, heartbeat_task)
            except KeyboardInterrupt:
                self.logger.info("🛑 Interrompido pelo usuário")
            finally:
                await self.disconnect()


# Exemplo de uso
async def main():
    client = MCPClient(robot_name="TestBot")
    
    # Registrar callback para mudanças de estado
    async def on_game_state_change(new_state, previous_state):
        print(f"🎮 Estado mudou: Round {new_state.round_number}, Fase: {new_state.game_phase}")
        
        if new_state.last_results != previous_state.last_results if previous_state else True:
            print(f"📊 Novos resultados: {new_state.last_results[:5]}")
    
    client.register_callback("game_state_updated", on_game_state_change)
    
    # Executar cliente
    await client.run()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
