/**
 * 🎯 POPUP INTERFACE SCRIPT
 * Interface de controle da extensão Baccarat Elite
 */

class BaccaratPopupInterface {
    constructor() {
        this.currentTab = 'status';
        this.isConnected = false;
        this.gameData = null;
        this.logs = [];
        
        this.init();
    }
    
    async init() {
        console.log('🎮 Popup Interface iniciada');
        
        // Configurar elementos DOM
        this.setupElements();
        
        // Configurar event listeners
        this.setupEventListeners();
        
        // Carregar dados iniciais
        await this.loadInitialData();
        
        // Iniciar atualizações automáticas
        this.startAutoUpdate();
        
        this.addLog('Interface carregada com sucesso');
    }
    
    setupElements() {
        // Elementos principais
        this.elements = {
            // Status indicators
            mcpStatus: document.getElementById('mcpStatus'),
            mcpIndicator: document.getElementById('mcpIndicator'),
            gameStatus: document.getElementById('gameStatus'),
            gameIndicator: document.getElementById('gameIndicator'),
            
            // Game data
            tableId: document.getElementById('tableId'),
            roundNumber: document.getElementById('roundNumber'),
            bankerCount: document.getElementById('bankerCount'),
            playerCount: document.getElementById('playerCount'),
            tieCount: document.getElementById('tieCount'),
            bettingStatus: document.getElementById('bettingStatus'),
            timeLeft: document.getElementById('timeLeft'),
            recentResults: document.getElementById('recentResults'),
            
            // Buttons
            connectBtn: document.getElementById('connectBtn'),
            captureBtn: document.getElementById('captureBtn'),
            testBtn: document.getElementById('testBtn'),
            saveConfigBtn: document.getElementById('saveConfigBtn'),
            resetConfigBtn: document.getElementById('resetConfigBtn'),
            clearLogsBtn: document.getElementById('clearLogsBtn'),
            
            // Config inputs
            mcpUrlInput: document.getElementById('mcpUrlInput'),
            reconnectTimeout: document.getElementById('reconnectTimeout'),
            roadmapSelector: document.getElementById('roadmapSelector'),
            beadSelector: document.getElementById('beadSelector'),
            timerSelector: document.getElementById('timerSelector'),
            
            // Other
            logsContainer: document.getElementById('logsContainer'),
            lastUpdate: document.getElementById('lastUpdate')
        };
    }
    
    setupEventListeners() {
        // Tab switching
        document.querySelectorAll('.tab').forEach(tab => {
            tab.addEventListener('click', (e) => {
                this.switchTab(e.target.dataset.tab);
            });
        });
        
        // Button events
        this.elements.connectBtn.addEventListener('click', () => this.toggleConnection());
        this.elements.captureBtn.addEventListener('click', () => this.captureState());
        this.elements.testBtn.addEventListener('click', () => this.testSelectors());
        this.elements.saveConfigBtn.addEventListener('click', () => this.saveConfig());
        this.elements.resetConfigBtn.addEventListener('click', () => this.resetConfig());
        this.elements.clearLogsBtn.addEventListener('click', () => this.clearLogs());
        
        // Config input events
        Object.values(this.elements).forEach(element => {
            if (element && element.classList && element.classList.contains('config-input')) {
                element.addEventListener('change', () => this.onConfigChange());
            }
        });
    }
    
    async loadInitialData() {
        try {
            // Carregar status do MCP
            const mcpStatus = await chrome.runtime.sendMessage({
                type: 'get_mcp_status'
            });
            
            if (mcpStatus.success) {
                this.updateMCPStatus(mcpStatus.connected);
                if (mcpStatus.gameData) {
                    this.updateGameData(mcpStatus.gameData);
                }
            }
            
            // Carregar configurações salvas
            await this.loadSavedConfig();
            
            // Verificar tab ativa
            const [activeTab] = await chrome.tabs.query({ active: true, currentWindow: true });
            this.updateGameStatus(activeTab);
            
        } catch (error) {
            this.addLog(`Erro ao carregar dados iniciais: ${error.message}`, 'error');
        }
    }
    
    switchTab(tabName) {
        // Atualizar tabs
        document.querySelectorAll('.tab').forEach(tab => {
            tab.classList.remove('active');
        });
        document.querySelector(`[data-tab="${tabName}"]`).classList.add('active');
        
        // Mostrar/esconder seções
        document.querySelectorAll('.status-section, .config-section').forEach(section => {
            section.style.display = 'none';
        });
        document.getElementById(`${tabName}-tab`).style.display = 'block';
        
        this.currentTab = tabName;
        this.addLog(`Mudou para aba: ${tabName}`);
    }
    
    async toggleConnection() {
        if (this.isConnected) {
            // Desconectar
            await this.disconnect();
        } else {
            // Conectar
            await this.connect();
        }
    }
    
    async connect() {
        this.elements.connectBtn.textContent = '🔄 Conectando...';
        this.elements.connectBtn.disabled = true;
        
        try {
            const result = await chrome.runtime.sendMessage({
                type: 'connect_mcp',
                url: this.elements.mcpUrlInput.value
            });
            
            if (result.success) {
                this.isConnected = true;
                this.updateMCPStatus(true);
                this.addLog('Conectado ao MCP Server com sucesso');
            } else {
                throw new Error(result.error || 'Falha na conexão');
            }
            
        } catch (error) {
            this.addLog(`Erro de conexão: ${error.message}`, 'error');
            this.updateMCPStatus(false);
        } finally {
            this.elements.connectBtn.disabled = false;
            this.updateConnectButton();
        }
    }
    
    async disconnect() {
        try {
            await chrome.runtime.sendMessage({
                type: 'disconnect_mcp'
            });
            
            this.isConnected = false;
            this.updateMCPStatus(false);
            this.addLog('Desconectado do MCP Server');
            
        } catch (error) {
            this.addLog(`Erro ao desconectar: ${error.message}`, 'error');
        }
    }
    
    async captureState() {
        this.elements.captureBtn.innerHTML = '🔄 Capturando...';
        this.elements.captureBtn.disabled = true;
        
        try {
            const [activeTab] = await chrome.tabs.query({ active: true, currentWindow: true });
            
            const result = await chrome.tabs.sendMessage(activeTab.id, {
                type: 'force_capture_state'
            });
            
            if (result && result.success) {
                this.addLog('Estado capturado com sucesso');
                this.updateGameData(result.data);
            } else {
                throw new Error('Falha ao capturar estado');
            }
            
        } catch (error) {
            this.addLog(`Erro na captura: ${error.message}`, 'error');
        } finally {
            this.elements.captureBtn.innerHTML = '📸 Capturar Estado';
            this.elements.captureBtn.disabled = false;
        }
    }
    
    async testSelectors() {
        this.elements.testBtn.innerHTML = '🧪 Testando...';
        this.elements.testBtn.disabled = true;
        
        try {
            const [activeTab] = await chrome.tabs.query({ active: true, currentWindow: true });
            
            const selectors = {
                roadmap: this.elements.roadmapSelector.value,
                beads: this.elements.beadSelector.value,
                timer: this.elements.timerSelector.value
            };
            
            const result = await chrome.tabs.sendMessage(activeTab.id, {
                type: 'test_selectors',
                selectors: selectors
            });
            
            if (result && result.success) {
                this.addLog(`Teste de seletores: ${result.results}`, 'success');
            } else {
                throw new Error('Falha no teste de seletores');
            }
            
        } catch (error) {
            this.addLog(`Erro no teste: ${error.message}`, 'error');
        } finally {
            this.elements.testBtn.innerHTML = '🧪 Teste Seletores';
            this.elements.testBtn.disabled = false;
        }
    }
    
    async saveConfig() {
        try {
            const config = {
                mcpUrl: this.elements.mcpUrlInput.value,
                reconnectTimeout: parseInt(this.elements.reconnectTimeout.value),
                selectors: {
                    roadmap: this.elements.roadmapSelector.value,
                    beads: this.elements.beadSelector.value,
                    timer: this.elements.timerSelector.value
                }
            };
            
            await chrome.storage.sync.set({ baccaratConfig: config });
            
            // Aplicar configurações ao content script
            const [activeTab] = await chrome.tabs.query({ active: true, currentWindow: true });
            await chrome.tabs.sendMessage(activeTab.id, {
                type: 'update_config',
                config: config
            });
            
            this.addLog('Configurações salvas com sucesso', 'success');
            
            // Feedback visual
            const originalText = this.elements.saveConfigBtn.textContent;
            this.elements.saveConfigBtn.textContent = '✅ Salvo!';
            this.elements.saveConfigBtn.classList.add('button-success');
            
            setTimeout(() => {
                this.elements.saveConfigBtn.textContent = originalText;
                this.elements.saveConfigBtn.classList.remove('button-success');
            }, 2000);
            
        } catch (error) {
            this.addLog(`Erro ao salvar configurações: ${error.message}`, 'error');
        }
    }
    
    async resetConfig() {
        if (confirm('Tem certeza que deseja restaurar as configurações padrão?')) {
            try {
                const defaultConfig = {
                    mcpUrl: 'ws://localhost:8765',
                    reconnectTimeout: 5000,
                    selectors: {
                        roadmap: '.roadmap-container, .roads-container',
                        beads: '.bead-item, .result-item',
                        timer: '.timer, .countdown'
                    }
                };
                
                await chrome.storage.sync.set({ baccaratConfig: defaultConfig });
                
                // Atualizar interface
                this.elements.mcpUrlInput.value = defaultConfig.mcpUrl;
                this.elements.reconnectTimeout.value = defaultConfig.reconnectTimeout;
                this.elements.roadmapSelector.value = defaultConfig.selectors.roadmap;
                this.elements.beadSelector.value = defaultConfig.selectors.beads;
                this.elements.timerSelector.value = defaultConfig.selectors.timer;
                
                this.addLog('Configurações restauradas para o padrão', 'success');
                
            } catch (error) {
                this.addLog(`Erro ao restaurar configurações: ${error.message}`, 'error');
            }
        }
    }
    
    async loadSavedConfig() {
        try {
            const result = await chrome.storage.sync.get(['baccaratConfig']);
            
            if (result.baccaratConfig) {
                const config = result.baccaratConfig;
                
                this.elements.mcpUrlInput.value = config.mcpUrl || 'ws://localhost:8765';
                this.elements.reconnectTimeout.value = config.reconnectTimeout || 5000;
                
                if (config.selectors) {
                    this.elements.roadmapSelector.value = config.selectors.roadmap || '';
                    this.elements.beadSelector.value = config.selectors.beads || '';
                    this.elements.timerSelector.value = config.selectors.timer || '';
                }
                
                this.addLog('Configurações carregadas');
            }
            
        } catch (error) {
            this.addLog(`Erro ao carregar configurações: ${error.message}`, 'error');
        }
    }
    
    onConfigChange() {
        // Marcar que há mudanças não salvas
        this.elements.saveConfigBtn.style.background = 'linear-gradient(90deg, #FF9800, #F57C00)';
        this.elements.saveConfigBtn.textContent = '💾 Salvar Mudanças';
    }
    
    updateMCPStatus(connected) {
        this.isConnected = connected;
        
        if (connected) {
            this.elements.mcpStatus.textContent = 'Conectado';
            this.elements.mcpStatus.className = 'status-value status-connected';
            this.elements.mcpIndicator.className = 'indicator green';
            this.elements.captureBtn.disabled = false;
        } else {
            this.elements.mcpStatus.textContent = 'Desconectado';
            this.elements.mcpStatus.className = 'status-value status-disconnected';
            this.elements.mcpIndicator.className = 'indicator red';
            this.elements.captureBtn.disabled = true;
        }
        
        this.updateConnectButton();
    }
    
    updateConnectButton() {
        if (this.isConnected) {
            this.elements.connectBtn.textContent = '🔌 Desconectar';
            this.elements.connectBtn.className = 'button button-danger';
        } else {
            this.elements.connectBtn.textContent = '🔌 Conectar MCP';
            this.elements.connectBtn.className = 'button';
        }
    }
    
    updateGameStatus(tab) {
        const isBaccaratSite = tab && (
            tab.url.includes('betano.com') ||
            tab.url.includes('stake.com') ||
            tab.url.includes('blaze.com') ||
            tab.url.includes('evolution.com') ||
            tab.url.toLowerCase().includes('baccarat')
        );
        
        if (isBaccaratSite) {
            this.elements.gameStatus.textContent = 'Detectado';
            this.elements.gameStatus.className = 'status-value status-connected';
            this.elements.gameIndicator.className = 'indicator green';
        } else {
            this.elements.gameStatus.textContent = 'Não Detectado';
            this.elements.gameStatus.className = 'status-value status-disconnected';
            this.elements.gameIndicator.className = 'indicator red';
        }
    }
    
    updateGameData(data) {
        if (!data) return;
        
        this.gameData = data;
        
        // Atualizar informações básicas
        this.elements.tableId.textContent = data.tableId || 'N/A';
        this.elements.roundNumber.textContent = data.roundNumber || '0';
        
        // Atualizar estatísticas
        if (data.statistics) {
            this.elements.bankerCount.textContent = data.statistics.banker || 0;
            this.elements.playerCount.textContent = data.statistics.player || 0;
            this.elements.tieCount.textContent = data.statistics.tie || 0;
        }
        
        // Status de apostas
        if (data.bettingOpen !== undefined) {
            this.elements.bettingStatus.textContent = data.bettingOpen ? 'Abertas' : 'Fechadas';
            this.elements.bettingStatus.className = data.bettingOpen ? 
                'status-value status-connected' : 'status-value status-disconnected';
        }
        
        // Tempo restante
        this.elements.timeLeft.textContent = `${data.timeLeft || 0}s`;
        
        // Histórico recente
        if (data.history && data.history.length > 0) {
            this.updateRecentResults(data.history.slice(-20)); // Últimos 20
        }
        
        // Atualizar timestamp
        this.elements.lastUpdate.textContent = `Última atualização: ${new Date().toLocaleTimeString()}`;
        
        this.addLog(`Dados atualizados: Round ${data.roundNumber}, ${data.history?.length || 0} resultados`);
    }
    
    updateRecentResults(results) {
        this.elements.recentResults.innerHTML = '';
        
        results.forEach(result => {
            const bead = document.createElement('div');
            bead.className = `result-bead result-${result.result}`;
            bead.textContent = result.result;
            bead.title = `Posição ${result.position}`;
            
            this.elements.recentResults.appendChild(bead);
        });
    }
    
    startAutoUpdate() {
        // Atualizar status a cada 5 segundos
        setInterval(async () => {
            try {
                // Verificar tab ativa
                const [activeTab] = await chrome.tabs.query({ active: true, currentWindow: true });
                this.updateGameStatus(activeTab);
                
                // Verificar status MCP
                const mcpStatus = await chrome.runtime.sendMessage({
                    type: 'get_mcp_status'
                });
                
                if (mcpStatus.success) {
                    this.updateMCPStatus(mcpStatus.connected);
                    if (mcpStatus.gameData) {
                        this.updateGameData(mcpStatus.gameData);
                    }
                }
                
            } catch (error) {
                // Ignorar erros de comunicação
            }
        }, 5000);
        
        // Limpar logs antigos a cada minuto
        setInterval(() => {
            if (this.logs.length > 100) {
                this.logs = this.logs.slice(-50);
                this.renderLogs();
            }
        }, 60000);
    }
    
    addLog(message, type = 'info') {
        const timestamp = new Date().toLocaleTimeString();
        const logEntry = {
            timestamp: timestamp,
            message: message,
            type: type
        };
        
        this.logs.push(logEntry);
        
        // Manter apenas últimos 100 logs
        if (this.logs.length > 100) {
            this.logs = this.logs.slice(-100);
        }
        
        this.renderLogs();
        
        console.log(`[${timestamp}] ${message}`);
    }
    
    renderLogs() {
        if (!this.elements.logsContainer) return;
        
        this.elements.logsContainer.innerHTML = '';
        
        this.logs.slice(-50).forEach(log => { // Mostrar últimos 50
            const logElement = document.createElement('div');
            logElement.className = 'log-item';
            
            let icon = '📝';
            if (log.type === 'error') icon = '❌';
            else if (log.type === 'success') icon = '✅';
            else if (log.type === 'warning') icon = '⚠️';
            
            logElement.innerHTML = `
                <span class="log-timestamp">${log.timestamp}</span>
                ${icon} ${log.message}
            `;
            
            this.elements.logsContainer.appendChild(logElement);
        });
        
        // Scroll para o final
        this.elements.logsContainer.scrollTop = this.elements.logsContainer.scrollHeight;
    }
    
    clearLogs() {
        this.logs = [];
        this.renderLogs();
        this.addLog('Logs limpos');
    }
}

// Listener para mensagens do background/content script
chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
    if (window.baccaratPopup) {
        switch (message.type) {
            case 'game_data_update':
                window.baccaratPopup.updateGameData(message.data);
                window.baccaratPopup.addLog('Dados do jogo atualizados');
                break;
                
            case 'connection_status_changed':
                window.baccaratPopup.updateMCPStatus(message.connected);
                break;
                
            case 'log_message':
                window.baccaratPopup.addLog(message.message, message.type);
                break;
        }
    }
});

// Inicializar interface quando DOM carregar
document.addEventListener('DOMContentLoaded', () => {
    window.baccaratPopup = new BaccaratPopupInterface();
});
