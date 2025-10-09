/**
 * 🎯 BACKGROUND SERVICE WORKER
 * Gerencia conexões persistentes e comunicação entre componentes
 */

class BaccaratBackgroundService {
    constructor() {
        this.connections = new Map();
        this.mcpConnection = null;
        this.gameData = null;
        
        this.init();
    }
    
    init() {
        console.log('🚀 Baccarat Background Service iniciado');
        
        // Listeners para eventos da extensão
        this.setupEventListeners();
        
        // Conectar ao MCP Server
        this.connectToMCP();
        
        // Verificar status periodicamente
        this.startHealthCheck();
    }
    
    setupEventListeners() {
        // Instalação da extensão
        chrome.runtime.onInstalled.addListener((details) => {
            console.log('✅ Extensão instalada:', details.reason);
            this.updateBadge('🎯', 'Baccarat Monitor Elite');
        });
        
        // Mensagens dos content scripts
        chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
            this.handleMessage(message, sender, sendResponse);
            return true; // Manter canal aberto para resposta assíncrona
        });
        
        // Mudanças de tabs
        chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
            if (changeInfo.status === 'complete' && this.isBaccaratSite(tab.url)) {
                console.log('🎰 Tab Baccarat detectada:', tab.url);
                this.notifyTabUpdate(tabId, tab);
            }
        });
        
        // Tab ativa mudou
        chrome.tabs.onActivated.addListener(async (activeInfo) => {
            const tab = await chrome.tabs.get(activeInfo.tabId);
            if (this.isBaccaratSite(tab.url)) {
                this.updateBadge('🟢', 'Monitorando Baccarat');
            } else {
                this.updateBadge('⚪', 'Aguardando Baccarat');
            }
        });
    }
    
    async handleMessage(message, sender, sendResponse) {
        try {
            switch (message.type) {
                case 'update_badge':
                    this.updateBadge(message.badge, message.title);
                    sendResponse({ success: true });
                    break;
                    
                case 'capture_screenshot':
                    const screenshot = await this.captureScreenshot(sender.tab.id);
                    sendResponse({ success: true, screenshot });
                    break;
                    
                case 'get_mcp_status':
                    sendResponse({ 
                        connected: this.mcpConnection !== null,
                        gameData: this.gameData 
                    });
                    break;
                    
                case 'send_to_mcp':
                    this.forwardToMCP(message.data);
                    sendResponse({ success: true });
                    break;
                    
                case 'game_state_update':
                    this.gameData = message.data;
                    await this.saveGameData(message.data);
                    sendResponse({ success: true });
                    break;
                    
                default:
                    console.log('📨 Mensagem desconhecida:', message.type);
                    sendResponse({ success: false, error: 'Tipo desconhecido' });
            }
        } catch (error) {
            console.error('❌ Erro ao processar mensagem:', error);
            sendResponse({ success: false, error: error.message });
        }
    }
    
    isBaccaratSite(url) {
        if (!url) return false;
        
        const baccaratSites = [
            'betano.com', 'betano.com.br',
            'stake.com', 'blaze.com',
            'evolution.com', 'evo-games.com'
        ];
        
        return baccaratSites.some(site => url.includes(site)) ||
               url.toLowerCase().includes('baccarat');
    }
    
    async connectToMCP() {
        // Note: Service Workers não suportam WebSocket diretamente
        // Implementaremos via fetch para comunicação HTTP
        console.log('🔌 Tentando comunicação com MCP Server...');
        
        try {
            const response = await fetch('http://localhost:8766/api/status');
            if (response.ok) {
                console.log('✅ MCP Server detectado via HTTP');
                this.mcpConnection = 'http';
                this.updateBadge('🟢', 'MCP Conectado');
            }
        } catch (error) {
            console.log('❌ MCP Server não disponível:', error.message);
            this.updateBadge('🔴', 'MCP Desconectado');
        }
    }
    
    async forwardToMCP(data) {
        if (!this.mcpConnection) {
            console.log('⚠️ MCP não conectado');
            return;
        }
        
        try {
            await fetch('http://localhost:8766/api/game-update', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(data)
            });
        } catch (error) {
            console.error('❌ Erro ao enviar para MCP:', error);
        }
    }
    
    async captureScreenshot(tabId) {
        try {
            const dataUrl = await chrome.tabs.captureVisibleTab(null, {
                format: 'png',
                quality: 90
            });
            
            // Salvar screenshot para debug
            await chrome.storage.local.set({
                [`screenshot_${Date.now()}`]: dataUrl
            });
            
            return dataUrl;
        } catch (error) {
            console.error('❌ Erro ao capturar screenshot:', error);
            return null;
        }
    }
    
    async saveGameData(data) {
        try {
            // Salvar no storage local
            await chrome.storage.local.set({
                gameData: data,
                lastUpdate: Date.now()
            });
            
            // Manter histórico limitado
            const history = await chrome.storage.local.get(['gameHistory']);
            const gameHistory = history.gameHistory || [];
            
            gameHistory.push({
                timestamp: Date.now(),
                data: data
            });
            
            // Manter apenas últimas 100 entradas
            if (gameHistory.length > 100) {
                gameHistory.splice(0, gameHistory.length - 100);
            }
            
            await chrome.storage.local.set({ gameHistory });
            
        } catch (error) {
            console.error('❌ Erro ao salvar dados:', error);
        }
    }
    
    notifyTabUpdate(tabId, tab) {
        // Enviar notificação para content script se necessário
        chrome.tabs.sendMessage(tabId, {
            type: 'tab_updated',
            url: tab.url
        }).catch(() => {
            // Ignorar se content script não estiver carregado
        });
    }
    
    updateBadge(text, title) {
        chrome.action.setBadgeText({ text: text });
        chrome.action.setTitle({ title: title });
        
        // Definir cor do badge baseado no status
        let color = '#808080'; // Cinza padrão
        
        if (text.includes('🟢')) color = '#4CAF50'; // Verde
        else if (text.includes('🔴')) color = '#F44336'; // Vermelho
        else if (text.includes('🟡')) color = '#FF9800'; // Amarelo
        
        chrome.action.setBadgeBackgroundColor({ color: color });
    }
    
    startHealthCheck() {
        // Verificar status do MCP a cada 30 segundos
        setInterval(async () => {
            await this.connectToMCP();
        }, 30000);
        
        // Limpeza de dados antigos a cada hora
        setInterval(async () => {
            await this.cleanupOldData();
        }, 3600000);
    }
    
    async cleanupOldData() {
        try {
            const storage = await chrome.storage.local.get();
            const keysToRemove = [];
            const now = Date.now();
            const maxAge = 24 * 60 * 60 * 1000; // 24 horas
            
            Object.keys(storage).forEach(key => {
                if (key.startsWith('screenshot_')) {
                    const timestamp = parseInt(key.split('_')[1]);
                    if (now - timestamp > maxAge) {
                        keysToRemove.push(key);
                    }
                }
            });
            
            if (keysToRemove.length > 0) {
                await chrome.storage.local.remove(keysToRemove);
                console.log(`🧹 Removidos ${keysToRemove.length} dados antigos`);
            }
            
        } catch (error) {
            console.error('❌ Erro na limpeza:', error);
        }
    }
}

// Inicializar service
new BaccaratBackgroundService();
