/**
 * Popup Script - Interface da Extensão
 */

class MCPPopup {
    constructor() {
        this.isConnected = false;
        this.isMonitoring = false;
        this.gameData = {};
        
        this.init();
    }
    
    init() {
        // Elementos DOM
        this.elements = {
            connectBtn: document.getElementById('connectBtn'),
            monitorBtn: document.getElementById('monitorBtn'),
            mcpStatus: document.getElementById('mcpStatus'),
            gameStatus: document.getElementById('gameStatus'),
            tableId: document.getElementById('tableId'),
            balance: document.getElementById('balance'),
            playerCount: document.getElementById('playerCount'),
            bankerCount: document.getElementById('bankerCount'),
            tieCount: document.getElementById('tieCount'),
            connectionIndicator: document.getElementById('connectionIndicator'),
            gameIndicator: document.getElementById('gameIndicator'),
            logs: document.getElementById('logs')
        };
        
        // Event listeners
        this.elements.connectBtn.addEventListener('click', () => this.toggleConnection());
        this.elements.monitorBtn.addEventListener('click', () => this.toggleMonitoring());
        
        // Verificar status inicial
        this.checkStatus();
        
        // Atualizar periodicamente
        setInterval(() => this.updateStatus(), 2000);
        
        this.addLog('📱 Interface carregada');
    }
    
    async checkStatus() {
        try {
            // Verificar conexão MCP
            const response = await chrome.runtime.sendMessage({
                type: 'get_connection_status'
            });
            
            this.updateConnectionStatus(response.connected);
            
            // Verificar tab ativa
            const [activeTab] = await chrome.tabs.query({ active: true, currentWindow: true });
            this.updateGameStatus(activeTab);
            
        } catch (error) {
            this.addLog(`❌ Erro ao verificar status: ${error.message}`);
        }
    }
    
    async toggleConnection() {
        if (this.isConnected) {
            // Desconectar
            this.isConnected = false;
            this.updateConnectionStatus(false);
            this.addLog('🔌 Desconectado do MCP Server');
        } else {
            // Conectar
            try {
                this.elements.connectBtn.disabled = true;
                this.elements.connectBtn.textContent = '🔄 Conectando...';
                
                const result = await chrome.runtime.sendMessage({
                    type: 'connect_mcp',
                    url: 'ws://localhost:3001'
                });
                
                if (result.success) {
                    this.isConnected = true;
                    this.updateConnectionStatus(true);
                    this.addLog('✅ Conectado ao MCP Server');
                } else {
                    throw new Error(result.error);
                }
                
            } catch (error) {
                this.addLog(`❌ Falha na conexão: ${error.message}`);
                this.updateConnectionStatus(false);
            } finally {
                this.elements.connectBtn.disabled = false;
                this.updateConnectButton();
            }
        }
    }
    
    async toggleMonitoring() {
        if (this.isMonitoring) {
            // Parar monitoramento
            this.isMonitoring = false;
            this.elements.monitorBtn.textContent = '▶️ Iniciar Monitoramento';
            this.addLog('⏹️ Monitoramento pausado');
        } else {
            // Iniciar monitoramento
            this.isMonitoring = true;
            this.elements.monitorBtn.textContent = '⏸️ Pausar Monitoramento';
            this.addLog('▶️ Monitoramento ativo');
        }
        
        // Enviar comando para content script
        try {
            const [activeTab] = await chrome.tabs.query({ active: true, currentWindow: true });
            await chrome.tabs.sendMessage(activeTab.id, {
                type: this.isMonitoring ? 'start_monitoring' : 'stop_monitoring'
            });
        } catch (error) {
            this.addLog(`⚠️ Erro ao comunicar com content script: ${error.message}`);
        }
    }
    
    updateConnectionStatus(connected) {
        this.isConnected = connected;
        
        if (connected) {
            this.elements.mcpStatus.textContent = 'Conectado';
            this.elements.mcpStatus.className = 'status-value status-connected';
            this.elements.connectionIndicator.className = 'indicator green';
            this.elements.monitorBtn.disabled = false;
        } else {
            this.elements.mcpStatus.textContent = 'Desconectado';
            this.elements.mcpStatus.className = 'status-value status-disconnected';
            this.elements.connectionIndicator.className = 'indicator red';
            this.elements.monitorBtn.disabled = true;
        }
        
        this.updateConnectButton();
    }
    
    updateConnectButton() {
        if (this.isConnected) {
            this.elements.connectBtn.textContent = '🔌 Desconectar';
        } else {
            this.elements.connectBtn.textContent = '🔌 Conectar MCP Server';
        }
    }
    
    updateGameStatus(tab) {
        if (tab && (tab.url.includes('evolution.com') || tab.url.includes('evo-games.com'))) {
            this.elements.gameStatus.textContent = 'Ativo';
            this.elements.gameStatus.className = 'status-value status-connected';
            this.elements.gameIndicator.className = 'indicator green';
            
            // Extrair table ID da URL se possível
            const tableMatch = tab.url.match(/tableId=([^&]+)/);
            if (tableMatch) {
                this.elements.tableId.textContent = tableMatch[1];
            }
            
        } else {
            this.elements.gameStatus.textContent = 'Inativo';
            this.elements.gameStatus.className = 'status-value status-disconnected';
            this.elements.gameIndicator.className = 'indicator red';
            this.elements.tableId.textContent = '-';
        }
    }
    
    async updateStatus() {
        // Atualizar dados do jogo se conectado
        if (this.isConnected && this.isMonitoring) {
            try {
                const [activeTab] = await chrome.tabs.query({ active: true, currentWindow: true });
                
                if (activeTab && (activeTab.url.includes('evolution.com') || activeTab.url.includes('evo-games.com'))) {
                    // Solicitar dados atuais do content script
                    await chrome.tabs.sendMessage(activeTab.id, {
                        type: 'request_state'
                    });
                }
                
            } catch (error) {
                // Ignorar erros de comunicação
            }
        }
        
        // Verificar tab ativa
        const [activeTab] = await chrome.tabs.query({ active: true, currentWindow: true });
        this.updateGameStatus(activeTab);
    }
    
    updateGameData(data) {
        if (data.balance !== undefined) {
            this.elements.balance.textContent = `R$ ${data.balance.toFixed(2)}`;
        }
        
        if (data.statistics) {
            this.elements.playerCount.textContent = data.statistics.player || 0;
            this.elements.bankerCount.textContent = data.statistics.banker || 0;
            this.elements.tieCount.textContent = data.statistics.tie || 0;
        }
        
        if (data.tableId) {
            this.elements.tableId.textContent = data.tableId;
        }
    }
    
    addLog(message) {
        const timestamp = new Date().toLocaleTimeString();
        const logItem = document.createElement('div');
        logItem.className = 'log-item';
        logItem.textContent = `${timestamp} ${message}`;
        
        this.elements.logs.appendChild(logItem);
        this.elements.logs.scrollTop = this.elements.logs.scrollHeight;
        
        // Manter apenas últimos 50 logs
        const logItems = this.elements.logs.querySelectorAll('.log-item');
        if (logItems.length > 50) {
            logItems[0].remove();
        }
    }
}

// Listener para mensagens do background/content script
chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
    if (window.mcpPopup) {
        switch (message.type) {
            case 'game_data_update':
                window.mcpPopup.updateGameData(message.data);
                window.mcpPopup.addLog('📊 Dados atualizados');
                break;
                
            case 'connection_status':
                window.mcpPopup.updateConnectionStatus(message.connected);
                break;
        }
    }
});

// Inicializar popup quando DOM estiver pronto
document.addEventListener('DOMContentLoaded', () => {
    window.mcpPopup = new MCPPopup();
});
