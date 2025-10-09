/**
 * MCP Server - Servidor Central de Comunicação
 * Coordena comunicação entre Extension Chrome e Robô Python
 */

const WebSocket = require('ws');
const express = require('express');
const cors = require('cors');
const { v4: uuidv4 } = require('uuid');
const cron = require('node-cron');

class MCPServer {
    constructor() {
        this.port = 3001;
        this.httpPort = 3000;
        
        // Conexões ativas
        this.extensions = new Map();  // Chrome Extensions
        this.robots = new Map();      // Python Robots
        
        // Dados do jogo
        this.gameState = {
            tableId: null,
            roundNumber: 0,
            gamePhase: 'unknown',
            lastResults: [],
            statistics: { player: 0, banker: 0, tie: 0 },
            balance: 0,
            betsOpen: false,
            timeRemaining: '0',
            betLimits: { min: 5, max: 75000 },
            timestamp: new Date().toISOString()
        };
        
        // Histórico de jogos
        this.gameHistory = [];
        this.maxHistorySize = 1000;
        
        this.init();
    }
    
    init() {
        this.startHTTPServer();
        this.startWebSocketServer();
        this.startPeriodicTasks();
        
        console.log('🚀 MCP Server iniciado');
        console.log(`📡 WebSocket: ws://localhost:${this.port}`);
        console.log(`🌐 HTTP API: http://localhost:${this.httpPort}`);
    }
    
    startHTTPServer() {
        const app = express();
        
        app.use(cors());
        app.use(express.json());
        
        // API Routes
        app.get('/api/status', (req, res) => {
            res.json({
                status: 'running',
                connections: {
                    extensions: this.extensions.size,
                    robots: this.robots.size
                },
                gameState: this.gameState,
                uptime: process.uptime()
            });
        });
        
        app.get('/api/game-state', (req, res) => {
            res.json(this.gameState);
        });
        
        app.get('/api/game-history', (req, res) => {
            const limit = parseInt(req.query.limit) || 100;
            res.json(this.gameHistory.slice(-limit));
        });
        
        app.post('/api/place-bet', (req, res) => {
            const { amount, type, robotId } = req.body;
            
            // Validar aposta
            if (!amount || !type || !robotId) {
                return res.status(400).json({ error: 'Dados incompletos' });
            }
            
            if (!this.gameState.betsOpen) {
                return res.status(400).json({ error: 'Apostas fechadas' });
            }
            
            // Broadcast aposta para extensões
            this.broadcastToExtensions({
                type: 'place_bet',
                data: { amount, type, robotId },
                timestamp: new Date().toISOString()
            });
            
            res.json({ success: true, betId: uuidv4() });
        });
        
        app.listen(this.httpPort, () => {
            console.log(`✅ HTTP Server rodando na porta ${this.httpPort}`);
        });
    }
    
    startWebSocketServer() {
        this.wss = new WebSocket.Server({ 
            port: this.port,
            perMessageDeflate: false
        });
        
        this.wss.on('connection', (ws, req) => {
            const clientId = uuidv4();
            const clientIP = req.socket.remoteAddress;
            
            console.log(`🔌 Nova conexão: ${clientId} de ${clientIP}`);
            
            // Configurar cliente
            ws.clientId = clientId;
            ws.clientType = 'unknown';
            ws.isAlive = true;
            ws.connectedAt = new Date();
            
            // Pong handler para keepalive
            ws.on('pong', () => {
                ws.isAlive = true;
            });
            
            // Message handler
            ws.on('message', (message) => {
                try {
                    const data = JSON.parse(message.toString());
                    this.handleMessage(ws, data);
                } catch (error) {
                    console.error('❌ Erro ao processar mensagem:', error);
                    this.sendToClient(ws, {
                        type: 'error',
                        message: 'Formato de mensagem inválido'
                    });
                }
            });
            
            // Close handler
            ws.on('close', () => {
                this.handleDisconnection(ws);
            });
            
            // Error handler
            ws.on('error', (error) => {
                console.error(`❌ Erro WebSocket ${clientId}:`, error);
            });
            
            // Enviar dados iniciais
            this.sendToClient(ws, {
                type: 'connection_established',
                clientId: clientId,
                gameState: this.gameState
            });
        });
        
        console.log(`✅ WebSocket Server rodando na porta ${this.port}`);
    }
    
    handleMessage(ws, data) {
        const { type, ...payload } = data;
        
        switch (type) {
            case 'extension_connected':
                this.registerExtension(ws, payload);
                break;
                
            case 'robot_connected':
                this.registerRobot(ws, payload);
                break;
                
            case 'game_state_update':
                this.updateGameState(data.data);
                break;
                
            case 'request_game_state':
                this.sendToClient(ws, {
                    type: 'game_state_response',
                    data: this.gameState
                });
                break;
                
            case 'heartbeat':
                ws.isAlive = true;
                this.sendToClient(ws, { type: 'heartbeat_ack' });
                break;
                
            default:
                console.log(`📨 Mensagem desconhecida: ${type}`);
        }
    }
    
    registerExtension(ws, payload) {
        ws.clientType = 'extension';
        ws.url = payload.url;
        
        this.extensions.set(ws.clientId, ws);
        
        console.log(`🔌 Extension registrada: ${ws.clientId}`);
        console.log(`   URL: ${payload.url}`);
        
        // Notificar robôs sobre nova extensão
        this.broadcastToRobots({
            type: 'extension_connected',
            extensionId: ws.clientId,
            url: payload.url
        });
    }
    
    registerRobot(ws, payload) {
        ws.clientType = 'robot';
        ws.robotName = payload.name || 'Unknown Robot';
        ws.version = payload.version || '1.0.0';
        
        this.robots.set(ws.clientId, ws);
        
        console.log(`🤖 Robô registrado: ${ws.clientId}`);
        console.log(`   Nome: ${ws.robotName}`);
        console.log(`   Versão: ${ws.version}`);
        
        // Enviar estado atual do jogo para robô
        this.sendToClient(ws, {
            type: 'initial_game_state',
            data: this.gameState,
            history: this.gameHistory.slice(-50) // Últimos 50 rounds
        });
    }
    
    updateGameState(newData) {
        const previousState = { ...this.gameState };
        
        // Atualizar estado
        Object.assign(this.gameState, newData, {
            timestamp: new Date().toISOString()
        });
        
        // Verificar se houve resultado novo
        if (newData.lastResults && newData.lastResults.length > 0) {
            const newResult = newData.lastResults[0];
            const previousResult = previousState.lastResults?.[0];
            
            if (newResult !== previousResult) {
                this.addToHistory(newResult);
            }
        }
        
        // Broadcast para todos os clientes
        this.broadcast({
            type: 'game_state_updated',
            data: this.gameState,
            previousState: previousState
        });
        
        console.log(`📊 Estado atualizado - Mesa: ${this.gameState.tableId} | Round: ${this.gameState.roundNumber}`);
    }
    
    addToHistory(result) {
        const historyEntry = {
            result: result,
            roundNumber: this.gameState.roundNumber,
            timestamp: new Date().toISOString(),
            gamePhase: this.gameState.gamePhase
        };
        
        this.gameHistory.push(historyEntry);
        
        // Manter tamanho do histórico
        if (this.gameHistory.length > this.maxHistorySize) {
            this.gameHistory = this.gameHistory.slice(-this.maxHistorySize);
        }
        
        console.log(`📈 Novo resultado adicionado: ${result} (Round ${this.gameState.roundNumber})`);
    }
    
    handleDisconnection(ws) {
        const { clientId, clientType } = ws;
        
        if (clientType === 'extension') {
            this.extensions.delete(clientId);
            console.log(`🔌 Extension desconectada: ${clientId}`);
            
            // Notificar robôs
            this.broadcastToRobots({
                type: 'extension_disconnected',
                extensionId: clientId
            });
            
        } else if (clientType === 'robot') {
            this.robots.delete(clientId);
            console.log(`🤖 Robô desconectado: ${clientId}`);
        }
    }
    
    sendToClient(ws, data) {
        if (ws.readyState === WebSocket.OPEN) {
            ws.send(JSON.stringify(data));
        }
    }
    
    broadcast(data) {
        this.broadcastToExtensions(data);
        this.broadcastToRobots(data);
    }
    
    broadcastToExtensions(data) {
        this.extensions.forEach((ws) => {
            this.sendToClient(ws, data);
        });
    }
    
    broadcastToRobots(data) {
        this.robots.forEach((ws) => {
            this.sendToClient(ws, data);
        });
    }
    
    startPeriodicTasks() {
        // Keepalive ping a cada 30 segundos
        const keepaliveInterval = setInterval(() => {
            this.wss.clients.forEach((ws) => {
                if (!ws.isAlive) {
                    console.log(`💀 Cliente inativo removido: ${ws.clientId}`);
                    return ws.terminate();
                }
                
                ws.isAlive = false;
                ws.ping();
            });
        }, 30000);
        
        // Limpeza de dados antigos (diário às 3:00)
        cron.schedule('0 3 * * *', () => {
            console.log('🧹 Limpeza automática de dados...');
            
            // Manter apenas últimos 7 dias de histórico
            const sevenDaysAgo = new Date();
            sevenDaysAgo.setDate(sevenDaysAgo.getDate() - 7);
            
            this.gameHistory = this.gameHistory.filter(entry => 
                new Date(entry.timestamp) > sevenDaysAgo
            );
            
            console.log(`✅ Histórico limpo - ${this.gameHistory.length} entradas mantidas`);
        });
        
        // Status report a cada hora
        cron.schedule('0 * * * *', () => {
            console.log('📊 Status Report:');
            console.log(`   Extensions: ${this.extensions.size}`);
            console.log(`   Robôs: ${this.robots.size}`);
            console.log(`   Histórico: ${this.gameHistory.length} rounds`);
            console.log(`   Uptime: ${Math.round(process.uptime() / 3600 * 100) / 100}h`);
        });
        
        // Cleanup no shutdown
        process.on('SIGINT', () => {
            console.log('🛑 Encerrando MCP Server...');
            
            clearInterval(keepaliveInterval);
            
            this.broadcast({
                type: 'server_shutdown',
                message: 'Servidor sendo encerrado'
            });
            
            setTimeout(() => {
                process.exit(0);
            }, 1000);
        });
    }
}

// Inicializar servidor
const mcpServer = new MCPServer();
