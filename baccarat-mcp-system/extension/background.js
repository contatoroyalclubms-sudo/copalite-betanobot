/**
 * Background Script - Service Worker
 */

class MCPBackground {
    constructor() {
        this.connections = new Map();
        this.init();
    }
    
    init() {
        console.log('🚀 MCP Background Service iniciado');
        
        // Listener para instalação
        chrome.runtime.onInstalled.addListener(() => {
            console.log('✅ Extensão MCP instalada');
        });
        
        // Listener para mensagens
        chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
            this.handleMessage(message, sender, sendResponse);
            return true; // Async response
        });
        
        // Listener para mudanças de tab
        chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
            if (changeInfo.status === 'complete' && this.isEvolutionGaming(tab.url)) {
                this.notifyTabChange(tabId, tab);
            }
        });
    }
    
    handleMessage(message, sender, sendResponse) {
        switch (message.type) {
            case 'connect_mcp':
                this.connectToMCPServer(message.url)
                    .then(result => sendResponse({ success: true, data: result }))
                    .catch(error => sendResponse({ success: false, error: error.message }));
                break;
                
            case 'get_connection_status':
                sendResponse({ 
                    connected: this.connections.size > 0,
                    connections: Array.from(this.connections.keys())
                });
                break;
        }
    }
    
    isEvolutionGaming(url) {
        if (!url) return false;
        return url.includes('evolution.com') || url.includes('evo-games.com');
    }
    
    async connectToMCPServer(serverUrl) {
        try {
            // Simular conexão (implementar WebSocket se necessário no background)
            const connectionId = `mcp-${Date.now()}`;
            this.connections.set(connectionId, {
                url: serverUrl,
                connected: true,
                timestamp: new Date().toISOString()
            });
            
            return { connectionId, status: 'connected' };
        } catch (error) {
            throw new Error(`Falha ao conectar MCP: ${error.message}`);
        }
    }
    
    notifyTabChange(tabId, tab) {
        // Notificar sobre mudança de tab relevante
        chrome.tabs.sendMessage(tabId, {
            type: 'tab_updated',
            url: tab.url,
            title: tab.title
        }).catch(() => {
            // Ignorar erros se content script não estiver carregado
        });
    }
}

// Inicializar background service
new MCPBackground();
