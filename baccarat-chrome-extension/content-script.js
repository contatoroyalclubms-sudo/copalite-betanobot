/**
 * 🎯 BACCARAT EVOLUTION MONITOR ELITE
 * Content Script - Monitora Evolution Gaming em tempo real
 * 
 * Funcionalidades:
 * - Detecta automaticamente o jogo Baccarat
 * - Extrai histórico completo (roadmap)
 * - Monitora status de apostas
 * - Conecta via WebSocket ao MCP Server
 * - Overlay visual com recomendações
 */

class BaccaratMonitorElite {
    constructor() {
        this.ws = null;
        this.isConnected = false;
        this.gameDetected = false;
        this.mcpServerUrl = 'ws://localhost:8765';
        this.reconnectAttempts = 0;
        this.maxReconnectAttempts = 10;
        this.reconnectDelay = 5000;
        
        // Estado do jogo
        this.gameState = {
            history: [],
            bettingOpen: false,
            timeLeft: 0,
            shoeNumber: 0,
            roundNumber: 0,
            lastUpdate: null,
            platform: this.detectPlatform()
        };
        
        // Cache para evitar updates desnecessários
        this.lastStateHash = '';
        
        // Seletores configuráveis por plataforma
        this.selectors = this.getSelectorsForPlatform();
        
        this.init();
    }
    
    /**
     * Inicialização principal
     */
    async init() {
        this.log('🎰 Baccarat Monitor Elite iniciado!');
        this.log(`🌐 Plataforma detectada: ${this.gameState.platform}`);
        
        try {
            // Aguardar página carregar completamente
            await this.waitForPageLoad();
            
            // Tentar detectar jogo
            await this.waitForGameDetection();
            
            if (this.gameDetected) {
                // Conectar ao MCP Server
                await this.connectToMCP();
                
                // Iniciar monitoramento
                this.startMonitoring();
                
                // Carregar configurações personalizadas
                await this.loadCustomSelectors();
                
                this.log('✅ Monitor Elite totalmente operacional!');
            } else {
                this.log('⚠️ Jogo Baccarat não detectado nesta página');
            }
            
        } catch (error) {
            this.error('❌ Erro na inicialização:', error);
        }
    }
    
    /**
     * Detecta a plataforma atual
     */
    detectPlatform() {
        const hostname = window.location.hostname.toLowerCase();
        
        if (hostname.includes('betano')) return 'betano';
        if (hostname.includes('stake')) return 'stake';  
        if (hostname.includes('blaze')) return 'blaze';
        if (hostname.includes('evolution')) return 'evolution';
        
        return 'unknown';
    }
    
    /**
     * Seletores CSS por plataforma
     */
    getSelectorsForPlatform() {
        const selectors = {
            betano: {
                // Seletores específicos Betano + Evolution
                gameContainer: '.game-container, .evolution-game, [class*="baccarat"]',
                roadmapContainer: '.roadmap-container, .roads-container, [class*="roadmap"]',
                beadItems: '.bead-item, .result-item, [class*="bead"], [class*="result"]',
                bigRoadItems: '.big-road .road-item, .bigroad-item',
                bettingArea: '.betting-area, .betting-interface, [class*="betting"]',
                bettingTimer: '.timer, .countdown, [class*="timer"], [class*="countdown"]',
                bettingStatus: '.betting-spot, .bet-button, [class*="bet-open"], [class*="betting-open"]',
                shoeNumber: '.shoe-number, [class*="shoe"]',
                roundNumber: '.round-number, .hand-number, [class*="round"], [class*="hand"]',
                resultDisplay: '.game-result, .result-display, [class*="result"]',
                
                // Classes de resultados
                bankerClass: '.banker, .b, [class*="banker"]',
                playerClass: '.player, .p, [class*="player"]', 
                tieClass: '.tie, .t, [class*="tie"]'
            },
            
            stake: {
                gameContainer: '.game-wrapper, .evolution-container',
                roadmapContainer: '.roadmap, .roads',
                beadItems: '.bead, .result-bead',
                bettingTimer: '.betting-timer',
                bettingStatus: '.betting-open'
            },
            
            blaze: {
                gameContainer: '.baccarat-game, .evolution-frame',
                roadmapContainer: '.game-roadmap',
                beadItems: '.road-bead',
                bettingTimer: '.bet-timer'
            },
            
            evolution: {
                // Seletores diretos Evolution Gaming
                gameContainer: '#game-container, .game-area',
                roadmapContainer: '.roadmap-container, .roads-wrapper',
                beadItems: '.bead, .result-bead, .road-item',
                bettingTimer: '.timer-display',
                bettingStatus: '.betting-interface'
            }
        };
        
        return selectors[this.gameState.platform] || selectors.betano;
    }
    
    /**
     * Aguarda página carregar
     */
    waitForPageLoad() {
        return new Promise((resolve) => {
            if (document.readyState === 'complete') {
                resolve();
            } else {
                window.addEventListener('load', resolve);
                // Timeout de segurança
                setTimeout(resolve, 10000);
            }
        });
    }
    
    /**
     * Aguarda detecção do jogo
     */
    async waitForGameDetection() {
        this.log('⏳ Aguardando detecção do jogo Baccarat...');
        
        return new Promise((resolve) => {
            let attempts = 0;
            const maxAttempts = 30; // 30 segundos
            
            const checkInterval = setInterval(() => {
                attempts++;
                
                // Verificar múltiplos indicadores de jogo
                const gameContainer = document.querySelector(this.selectors.gameContainer);
                const roadmapContainer = document.querySelector(this.selectors.roadmapContainer);
                const bettingArea = document.querySelector(this.selectors.bettingArea);
                
                // Verificar se URL contém termos relacionados
                const urlContainsBaccarat = window.location.href.toLowerCase().includes('baccarat');
                
                if (gameContainer || roadmapContainer || bettingArea || urlContainsBaccarat) {
                    this.gameDetected = true;
                    this.log('✅ Jogo Baccarat detectado!');
                    clearInterval(checkInterval);
                    resolve();
                } else if (attempts >= maxAttempts) {
                    this.log('⏰ Timeout na detecção do jogo');
                    clearInterval(checkInterval);
                    resolve();
                }
            }, 1000);
        });
    }
    
    /**
     * Conecta ao MCP Server com reconexão automática
     */
    async connectToMCP() {
        try {
            this.log(`🔌 Conectando ao MCP Server: ${this.mcpServerUrl}`);
            
            this.ws = new WebSocket(this.mcpServerUrl);
            
            this.ws.onopen = () => {
                this.log('✅ Conectado ao MCP Server!');
                this.isConnected = true;
                this.reconnectAttempts = 0;
                
                // Enviar identificação inicial
                this.sendMessage({
                    type: 'connection',
                    clientType: 'extension',
                    platform: this.gameState.platform,
                    url: window.location.href,
                    timestamp: Date.now(),
                    userAgent: navigator.userAgent
                });
                
                // Atualizar badge
                this.updateBadge('🟢', 'Conectado');
            };
            
            this.ws.onmessage = (event) => {
                try {
                    const data = JSON.parse(event.data);
                    this.handleMCPMessage(data);
                } catch (error) {
                    this.error('❌ Erro ao processar mensagem MCP:', error);
                }
            };
            
            this.ws.onerror = (error) => {
                this.error('❌ Erro WebSocket:', error);
                this.updateBadge('🔴', 'Erro');
            };
            
            this.ws.onclose = (event) => {
                this.log(`🔌 Desconectado do MCP (${event.code}: ${event.reason})`);
                this.isConnected = false;
                this.updateBadge('🔴', 'Desconectado');
                
                // Reconectar automaticamente
                this.scheduleReconnect();
            };
            
        } catch (error) {
            this.error('❌ Erro ao conectar MCP:', error);
            this.scheduleReconnect();
        }
    }
    
    /**
     * Agenda reconexão automática
     */
    scheduleReconnect() {
        if (this.reconnectAttempts < this.maxReconnectAttempts) {
            this.reconnectAttempts++;
            const delay = this.reconnectDelay * this.reconnectAttempts; // Backoff exponencial
            
            this.log(`🔄 Reagendando reconexão em ${delay/1000}s (tentativa ${this.reconnectAttempts})`);
            
            setTimeout(() => {
                if (!this.isConnected) {
                    this.connectToMCP();
                }
            }, delay);
        } else {
            this.log('❌ Máximo de tentativas de reconexão atingido');
            this.updateBadge('💀', 'Falhou');
        }
    }
    
    /**
     * Inicia monitoramento do jogo
     */
    startMonitoring() {
        this.log('👁️ Iniciando monitoramento do jogo...');
        
        // Observer para mudanças no DOM
        this.setupDOMObserver();
        
        // Polling de backup para garantir captura
        this.startPolling();
        
        // Monitorar mudanças de URL (SPA navigation)
        this.monitorURLChanges();
        
        // Captura inicial
        setTimeout(() => this.captureGameState(), 2000);
    }
    
    /**
     * Configura MutationObserver para DOM
     */
    setupDOMObserver() {
        const observer = new MutationObserver((mutations) => {
            let shouldUpdate = false;
            
            mutations.forEach((mutation) => {
                // Verificar se mudanças são relevantes para o jogo
                const target = mutation.target;
                
                if (this.isGameRelevantElement(target)) {
                    shouldUpdate = true;
                }
                
                // Verificar nós adicionados/removidos
                mutation.addedNodes.forEach((node) => {
                    if (node.nodeType === Node.ELEMENT_NODE && 
                        this.isGameRelevantElement(node)) {
                        shouldUpdate = true;
                    }
                });
            });
            
            if (shouldUpdate) {
                // Debounce updates
                clearTimeout(this.updateTimeout);
                this.updateTimeout = setTimeout(() => {
                    this.captureGameState();
                }, 500);
            }
        });
        
        // Observar container do jogo ou body inteiro
        const gameContainer = document.querySelector(this.selectors.gameContainer);
        const observeTarget = gameContainer || document.body;
        
        observer.observe(observeTarget, {
            childList: true,
            subtree: true,
            attributes: true,
            attributeFilter: ['class', 'style', 'data-*']
        });
        
        this.log('👁️ DOM Observer configurado');
    }
    
    /**
     * Verifica se elemento é relevante para o jogo
     */
    isGameRelevantElement(element) {
        if (!element || !element.classList) return false;
        
        const classList = element.className.toLowerCase();
        const relevantClasses = [
            'bead', 'result', 'road', 'timer', 'bet', 'round', 'shoe',
            'banker', 'player', 'tie', 'game', 'hand'
        ];
        
        return relevantClasses.some(cls => classList.includes(cls));
    }
    
    /**
     * Polling de backup
     */
    startPolling() {
        // Polling principal a cada 3 segundos
        setInterval(() => {
            this.captureGameState();
        }, 3000);
        
        // Polling rápido durante apostas (1 segundo)
        setInterval(() => {
            if (this.gameState.bettingOpen) {
                this.captureGameState();
            }
        }, 1000);
        
        this.log('⏱️ Polling configurado');
    }
    
    /**
     * Monitora mudanças de URL
     */
    monitorURLChanges() {
        let currentUrl = window.location.href;
        
        setInterval(() => {
            if (window.location.href !== currentUrl) {
                currentUrl = window.location.href;
                this.log('🔄 URL mudou, redetectando jogo...');
                
                // Re-detectar jogo após mudança de URL
                setTimeout(() => {
                    this.waitForGameDetection().then(() => {
                        if (this.gameDetected) {
                            this.captureGameState();
                        }
                    });
                }, 2000);
            }
        }, 2000);
    }
    
    /**
     * Captura estado atual do jogo
     */
    captureGameState() {
        try {
            const newState = {
                ...this.gameState,
                history: this.extractHistory(),
                bettingOpen: this.extractBettingStatus(),
                timeLeft: this.extractTimeLeft(),
                shoeNumber: this.extractShoeNumber(),
                roundNumber: this.extractRoundNumber(),
                lastUpdate: Date.now(),
                url: window.location.href
            };
            
            // Verificar se houve mudanças significativas
            const stateHash = this.generateStateHash(newState);
            
            if (stateHash !== this.lastStateHash) {
                this.gameState = newState;
                this.lastStateHash = stateHash;
                
                // Enviar atualização ao MCP
                this.sendGameUpdate();
                
                this.log(`📊 Estado capturado: ${newState.history.length} resultados, apostas ${newState.bettingOpen ? 'ABERTAS' : 'fechadas'}`);
            }
            
        } catch (error) {
            this.error('❌ Erro ao capturar estado:', error);
        }
    }
    
    /**
     * Extrai histórico do roadmap
     */
    extractHistory() {
        const history = [];
        
        try {
            // Tentar múltiplos seletores
            const selectors = [
                this.selectors.beadItems,
                this.selectors.bigRoadItems,
                '.bead-item, .result-item, .road-item, [class*="bead"], [class*="result"]'
            ];
            
            let beads = null;
            
            for (const selector of selectors) {
                beads = document.querySelectorAll(selector);
                if (beads.length > 0) break;
            }
            
            if (beads && beads.length > 0) {
                beads.forEach((bead, index) => {
                    const result = this.determineResult(bead);
                    
                    if (result !== 'U') { // Only add known results
                        history.push({
                            position: index + 1,
                            result: result,
                            timestamp: Date.now()
                        });
                    }
                });
            }
            
            // Fallback: tentar extrair de outros elementos
            if (history.length === 0) {
                history.push(...this.extractHistoryFallback());
            }
            
        } catch (error) {
            this.error('❌ Erro ao extrair histórico:', error);
        }
        
        return history.slice(-100); // Manter apenas últimos 100
    }
    
    /**
     * Determina resultado de um elemento bead
     */
    determineResult(element) {
        const classList = element.className.toLowerCase();
        const textContent = element.textContent.toLowerCase().trim();
        
        // Verificar por classes CSS
        if (classList.includes('banker') || classList.includes('b')) return 'B';
        if (classList.includes('player') || classList.includes('p')) return 'P';
        if (classList.includes('tie') || classList.includes('t')) return 'T';
        
        // Verificar por texto
        if (textContent === 'b' || textContent === 'banker') return 'B';
        if (textContent === 'p' || textContent === 'player') return 'P';
        if (textContent === 't' || textContent === 'tie') return 'T';
        
        // Verificar por cores (se não tiver classes explícitas)
        const style = getComputedStyle(element);
        const backgroundColor = style.backgroundColor;
        const color = style.color;
        
        // Azul = Banker, Vermelho = Player, Verde = Tie (cores comuns)
        if (backgroundColor.includes('blue') || color.includes('blue')) return 'B';
        if (backgroundColor.includes('red') || color.includes('red')) return 'P';
        if (backgroundColor.includes('green') || color.includes('green')) return 'T';
        
        return 'U'; // Unknown
    }
    
    /**
     * Fallback para extrair histórico
     */
    extractHistoryFallback() {
        // Implementar métodos alternativos de extração
        return [];
    }
    
    /**
     * Extrai status de apostas
     */
    extractBettingStatus() {
        try {
            // Múltiplas estratégias para detectar apostas abertas
            const indicators = [
                // Verificar botões de aposta ativos
                document.querySelector('.bet-button:not([disabled])'),
                document.querySelector('[class*="bet"]:not([disabled])'),
                
                // Verificar classes de estado
                document.querySelector('.betting-open'),
                document.querySelector('[class*="betting"][class*="active"]'),
                
                // Verificar timer ativo
                document.querySelector('.timer:not(.disabled)'),
                
                // Verificar texto indicativo
                Array.from(document.querySelectorAll('*')).find(el => 
                    el.textContent.toLowerCase().includes('place your bets') ||
                    el.textContent.toLowerCase().includes('betting open')
                )
            ];
            
            return indicators.some(indicator => indicator !== null);
            
        } catch (error) {
            this.error('❌ Erro ao extrair status de apostas:', error);
            return false;
        }
    }
    
    /**
     * Extrai tempo restante
     */
    extractTimeLeft() {
        try {
            const timerSelectors = [
                this.selectors.bettingTimer,
                '.timer, .countdown, [class*="timer"], [class*="countdown"]'
            ];
            
            for (const selector of timerSelectors) {
                const timerElement = document.querySelector(selector);
                if (timerElement) {
                    const text = timerElement.textContent.trim();
                    const number = parseInt(text.replace(/\D/g, ''));
                    
                    if (!isNaN(number)) {
                        return number;
                    }
                }
            }
            
        } catch (error) {
            this.error('❌ Erro ao extrair tempo:', error);
        }
        
        return 0;
    }
    
    /**
     * Extrai número do shoe
     */
    extractShoeNumber() {
        try {
            const shoeSelectors = [
                this.selectors.shoeNumber,
                '.shoe-number, [class*="shoe"]'
            ];
            
            for (const selector of shoeSelectors) {
                const element = document.querySelector(selector);
                if (element) {
                    const number = parseInt(element.textContent.replace(/\D/g, ''));
                    if (!isNaN(number)) return number;
                }
            }
            
        } catch (error) {
            this.error('❌ Erro ao extrair shoe:', error);
        }
        
        return this.gameState.shoeNumber || 0;
    }
    
    /**
     * Extrai número do round
     */
    extractRoundNumber() {
        try {
            const roundSelectors = [
                this.selectors.roundNumber,
                '.round-number, .hand-number, [class*="round"], [class*="hand"]'
            ];
            
            for (const selector of roundSelectors) {
                const element = document.querySelector(selector);
                if (element) {
                    const number = parseInt(element.textContent.replace(/\D/g, ''));
                    if (!isNaN(number)) return number;
                }
            }
            
        } catch (error) {
            this.error('❌ Erro ao extrair round:', error);
        }
        
        return this.gameState.roundNumber || 0;
    }
    
    /**
     * Gera hash do estado para detectar mudanças
     */
    generateStateHash(state) {
        const hashString = JSON.stringify({
            historyLength: state.history.length,
            lastResult: state.history[state.history.length - 1]?.result,
            bettingOpen: state.bettingOpen,
            timeLeft: state.timeLeft,
            roundNumber: state.roundNumber
        });
        
        // Simple hash function
        let hash = 0;
        for (let i = 0; i < hashString.length; i++) {
            const char = hashString.charCodeAt(i);
            hash = ((hash << 5) - hash) + char;
            hash = hash & hash; // Convert to 32bit integer
        }
        
        return hash.toString();
    }
    
    /**
     * Envia atualização do jogo ao MCP
     */
    sendGameUpdate() {
        if (this.isConnected) {
            this.sendMessage({
                type: 'game_update',
                data: this.gameState,
                timestamp: Date.now()
            });
        }
    }
    
    /**
     * Envia mensagem ao MCP Server
     */
    sendMessage(message) {
        if (this.ws && this.ws.readyState === WebSocket.OPEN) {
            try {
                this.ws.send(JSON.stringify(message));
            } catch (error) {
                this.error('❌ Erro ao enviar mensagem:', error);
            }
        } else {
            this.log('⚠️ WebSocket não conectado - mensagem não enviada');
        }
    }
    
    /**
     * Processa mensagens do MCP
     */
    handleMCPMessage(data) {
        this.log(`📨 Mensagem MCP recebida: ${data.type}`);
        
        try {
            switch (data.type) {
                case 'command':
                    this.handleCommand(data);
                    break;
                    
                case 'recommendation':
                    this.showRecommendation(data.recommendation);
                    break;
                    
                case 'config_update':
                    this.updateConfig(data.config);
                    break;
                    
                case 'ping':
                    this.sendMessage({ type: 'pong' });
                    break;
                    
                default:
                    this.log(`🤷 Tipo de mensagem desconhecido: ${data.type}`);
            }
            
        } catch (error) {
            this.error('❌ Erro ao processar mensagem MCP:', error);
        }
    }
    
    /**
     * Processa comandos do robô
     */
    handleCommand(data) {
        const { command, params } = data;
        
        switch (command) {
            case 'highlight_recommendation':
                this.showRecommendation(params.recommendation);
                break;
                
            case 'update_selectors':
                this.selectors = { ...this.selectors, ...params.selectors };
                this.saveCustomSelectors();
                break;
                
            case 'capture_screenshot':
                this.captureScreenshot();
                break;
                
            case 'force_update':
                this.captureGameState();
                break;
        }
    }
    
    /**
     * Mostra recomendação visual
     */
    showRecommendation(recommendation) {
        // Remover overlay anterior
        this.removeExistingOverlay();
        
        const overlay = this.createRecommendationOverlay(recommendation);
        document.body.appendChild(overlay);
        
        // Auto-remover após tempo especificado
        setTimeout(() => {
            overlay.remove();
        }, recommendation.displayTime || 15000);
        
        this.log(`🎯 Recomendação exibida: ${recommendation.side} - R$${recommendation.stake}`);
    }
    
    /**
     * Cria overlay de recomendação
     */
    createRecommendationOverlay(rec) {
        const overlay = document.createElement('div');
        overlay.id = 'baccarat-recommendation-elite';
        overlay.className = 'baccarat-overlay';
        
        // Estilos CSS inline para evitar conflitos
        overlay.style.cssText = `
            position: fixed !important;
            top: 20px !important;
            right: 20px !important;
            background: linear-gradient(135deg, #1a1a1a 0%, #2d2d2d 100%) !important;
            color: white !important;
            padding: 20px !important;
            border-radius: 15px !important;
            z-index: 999999999 !important;
            font-family: 'Arial', sans-serif !important;
            box-shadow: 0 8px 32px rgba(0,0,0,0.8) !important;
            border: 2px solid ${rec.side === 'B' ? '#4CAF50' : '#FF5722'} !important;
            backdrop-filter: blur(10px) !important;
            animation: slideInRight 0.5s ease-out !important;
            min-width: 280px !important;
            max-width: 350px !important;
        `;
        
        const sideEmoji = rec.side === 'B' ? '🏦' : '👤';
        const sideName = rec.side === 'B' ? 'BANKER' : 'PLAYER';
        const confidence = rec.confidence || 0;
        const stake = rec.stake || 0;
        
        overlay.innerHTML = `
            <div style="text-align: center; margin-bottom: 15px;">
                <div style="font-size: 14px; opacity: 0.8; margin-bottom: 5px;">
                    🎯 RECOMENDAÇÃO ELITE
                </div>
                <div style="font-size: 28px; font-weight: bold; margin: 10px 0;">
                    ${sideEmoji} ${sideName}
                </div>
            </div>
            
            <div style="display: flex; justify-content: space-between; margin: 10px 0;">
                <div style="text-align: center; flex: 1;">
                    <div style="font-size: 12px; opacity: 0.7;">CONFIANÇA</div>
                    <div style="font-size: 18px; font-weight: bold; color: #4CAF50;">
                        ${confidence.toFixed(1)}%
                    </div>
                </div>
                <div style="text-align: center; flex: 1;">
                    <div style="font-size: 12px; opacity: 0.7;">STAKE</div>
                    <div style="font-size: 18px; font-weight: bold; color: #FFD700;">
                        R$ ${stake.toFixed(2)}
                    </div>
                </div>
            </div>
            
            ${rec.pattern ? `
            <div style="margin: 10px 0; text-align: center;">
                <div style="font-size: 11px; opacity: 0.6;">PADRÃO</div>
                <div style="font-size: 13px; color: #00BCD4;">
                    ${rec.pattern}
                </div>
            </div>
            ` : ''}
            
            <div style="margin-top: 15px; text-align: center;">
                <button onclick="this.parentElement.parentElement.remove()" 
                        style="background: rgba(255,255,255,0.1); border: 1px solid rgba(255,255,255,0.3); color: white; padding: 8px 16px; border-radius: 20px; cursor: pointer; font-size: 11px;">
                    FECHAR
                </button>
            </div>
        `;
        
        return overlay;
    }
    
    /**
     * Remove overlay existente
     */
    removeExistingOverlay() {
        const existing = document.getElementById('baccarat-recommendation-elite');
        if (existing) {
            existing.remove();
        }
    }
    
    /**
     * Carrega seletores personalizados
     */
    async loadCustomSelectors() {
        try {
            const result = await chrome.storage.local.get(['customSelectors']);
            if (result.customSelectors) {
                this.selectors = { ...this.selectors, ...result.customSelectors };
                this.log('✅ Seletores personalizados carregados');
            }
        } catch (error) {
            this.error('❌ Erro ao carregar seletores:', error);
        }
    }
    
    /**
     * Salva seletores personalizados
     */
    async saveCustomSelectors() {
        try {
            await chrome.storage.local.set({ customSelectors: this.selectors });
            this.log('✅ Seletores personalizados salvos');
        } catch (error) {
            this.error('❌ Erro ao salvar seletores:', error);
        }
    }
    
    /**
     * Atualiza badge da extensão
     */
    updateBadge(text, title) {
        try {
            chrome.runtime.sendMessage({
                type: 'update_badge',
                badge: text,
                title: title
            });
        } catch (error) {
            // Ignorar se não conseguir comunicar com background
        }
    }
    
    /**
     * Captura screenshot para debug
     */
    captureScreenshot() {
        try {
            chrome.runtime.sendMessage({
                type: 'capture_screenshot'
            });
        } catch (error) {
            this.error('❌ Erro ao capturar screenshot:', error);
        }
    }
    
    /**
     * Atualiza configuração
     */
    updateConfig(config) {
        if (config.selectors) {
            this.selectors = { ...this.selectors, ...config.selectors };
        }
        
        if (config.mcpServerUrl) {
            this.mcpServerUrl = config.mcpServerUrl;
        }
        
        this.log('⚙️ Configuração atualizada');
    }
    
    /**
     * Logging com timestamp
     */
    log(message) {
        const timestamp = new Date().toISOString().substr(11, 8);
        console.log(`[${timestamp}] 🎰 Baccarat Elite: ${message}`);
    }
    
    /**
     * Error logging
     */
    error(message, error = null) {
        const timestamp = new Date().toISOString().substr(11, 8);
        console.error(`[${timestamp}] 🎰 Baccarat Elite: ${message}`, error);
    }
}

// CSS para animações
const style = document.createElement('style');
style.textContent = `
    @keyframes slideInRight {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    .baccarat-overlay {
        font-family: Arial, sans-serif !important;
    }
`;
document.head.appendChild(style);

// Inicialização
let baccaratMonitor = null;

// Aguardar DOM e inicializar
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => {
        baccaratMonitor = new BaccaratMonitorElite();
    });
} else {
    // DOM já carregado
    baccaratMonitor = new BaccaratMonitorElite();
}

// Cleanup ao sair da página
window.addEventListener('beforeunload', () => {
    if (baccaratMonitor && baccaratMonitor.ws) {
        baccaratMonitor.ws.close();
    }
});

// Expor para debug
window.baccaratMonitorElite = baccaratMonitor;
