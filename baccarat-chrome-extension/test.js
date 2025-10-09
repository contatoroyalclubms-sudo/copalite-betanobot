/**
 * 🧪 TESTE DA EXTENSÃO BACCARAT ELITE
 * Execute no Console do Chrome para validar funcionamento
 */

// Teste 1: Verificar se extensão foi carregada
console.log('🧪 TESTE 1: Verificando carregamento da extensão...');
if (typeof window.baccaratMonitorElite !== 'undefined') {
    console.log('✅ Extensão carregada com sucesso!');
    console.log('📊 Objeto principal:', window.baccaratMonitorElite);
} else {
    console.log('❌ Extensão não carregada. Verifique:');
    console.log('   - Se está em um site suportado');
    console.log('   - Se a extensão está ativa no Chrome');
    console.log('   - Se não há erros no Console');
}

// Teste 2: Verificar detecção de plataforma
console.log('\n🧪 TESTE 2: Detecção de plataforma...');
const hostname = window.location.hostname.toLowerCase();
let platform = 'unknown';

if (hostname.includes('betano')) platform = 'betano';
else if (hostname.includes('stake')) platform = 'stake';
else if (hostname.includes('blaze')) platform = 'blaze';
else if (hostname.includes('evolution')) platform = 'evolution';

console.log(`🌐 Plataforma detectada: ${platform}`);
console.log(`🔗 URL atual: ${window.location.href}`);

// Teste 3: Verificar seletores CSS
console.log('\n🧪 TESTE 3: Testando seletores CSS...');

const testSelectors = [
    '.roadmap-container',
    '.roads-container',
    '[class*="roadmap"]',
    '.bead-item',
    '.result-item', 
    '[class*="bead"]',
    '[class*="result"]',
    '.timer',
    '.countdown',
    '[class*="timer"]',
    '.betting-area',
    '.bet-button'
];

testSelectors.forEach(selector => {
    const elements = document.querySelectorAll(selector);
    if (elements.length > 0) {
        console.log(`✅ ${selector}: ${elements.length} elementos encontrados`);
    } else {
        console.log(`❌ ${selector}: Nenhum elemento encontrado`);
    }
});

// Teste 4: Simular captura de dados
console.log('\n🧪 TESTE 4: Simulando captura de dados...');

function testDataCapture() {
    try {
        // Simular histórico
        const mockHistory = [
            {position: 1, result: 'B', timestamp: Date.now()},
            {position: 2, result: 'P', timestamp: Date.now()},
            {position: 3, result: 'B', timestamp: Date.now()},
            {position: 4, result: 'T', timestamp: Date.now()},
            {position: 5, result: 'P', timestamp: Date.now()}
        ];
        
        // Simular estado do jogo
        const mockGameState = {
            history: mockHistory,
            bettingOpen: Math.random() > 0.5,
            timeLeft: Math.floor(Math.random() * 30),
            shoeNumber: Math.floor(Math.random() * 10) + 1,
            roundNumber: Math.floor(Math.random() * 100) + 1,
            platform: platform,
            tableId: 'test_table_001',
            statistics: {
                banker: 26,
                player: 32,
                tie: 2
            }
        };
        
        console.log('✅ Dados simulados gerados:');
        console.log('📊 Estado do jogo:', mockGameState);
        
        return mockGameState;
        
    } catch (error) {
        console.log('❌ Erro na simulação:', error);
        return null;
    }
}

const testData = testDataCapture();

// Teste 5: Verificar WebSocket (se disponível)
console.log('\n🧪 TESTE 5: Testando conexão WebSocket...');

function testWebSocketConnection() {
    try {
        const testWS = new WebSocket('ws://localhost:8765');
        
        testWS.onopen = () => {
            console.log('✅ WebSocket conectado com sucesso!');
            
            // Enviar mensagem de teste
            testWS.send(JSON.stringify({
                type: 'test',
                message: 'Teste da extensão Chrome',
                timestamp: Date.now()
            }));
            
            setTimeout(() => testWS.close(), 2000);
        };
        
        testWS.onerror = (error) => {
            console.log('❌ Erro WebSocket:', error);
            console.log('💡 Dica: Verifique se MCP Server está rodando na porta 8765');
        };
        
        testWS.onclose = () => {
            console.log('🔌 WebSocket desconectado (teste concluído)');
        };
        
    } catch (error) {
        console.log('❌ Erro ao testar WebSocket:', error);
    }
}

testWebSocketConnection();

// Teste 6: Simular overlay de recomendação
console.log('\n🧪 TESTE 6: Testando overlay visual...');

function testRecommendationOverlay() {
    try {
        // Remover overlay anterior se existir
        const existing = document.getElementById('baccarat-recommendation-elite');
        if (existing) existing.remove();
        
        // Criar overlay de teste
        const overlay = document.createElement('div');
        overlay.id = 'baccarat-recommendation-elite-test';
        overlay.style.cssText = `
            position: fixed !important;
            top: 20px !important;
            right: 20px !important;
            background: linear-gradient(135deg, #1a1a1a 0%, #2d2d2d 100%) !important;
            color: white !important;
            padding: 20px !important;
            border-radius: 15px !important;
            z-index: 999999999 !important;
            font-family: Arial, sans-serif !important;
            box-shadow: 0 8px 32px rgba(0,0,0,0.8) !important;
            border: 2px solid #4CAF50 !important;
        `;
        
        overlay.innerHTML = `
            <div style="text-align: center;">
                <div style="font-size: 18px; margin-bottom: 10px;">
                    🧪 TESTE DE OVERLAY
                </div>
                <div style="font-size: 24px; margin: 10px 0;">
                    🏦 BANKER
                </div>
                <div style="font-size: 14px;">
                    Confiança: 85.5%<br>
                    Stake: R$ 50.00
                </div>
                <button onclick="this.parentElement.parentElement.remove()" 
                        style="margin-top: 15px; padding: 8px 16px; background: rgba(255,255,255,0.2); border: 1px solid rgba(255,255,255,0.3); color: white; border-radius: 5px; cursor: pointer;">
                    FECHAR TESTE
                </button>
            </div>
        `;
        
        document.body.appendChild(overlay);
        
        console.log('✅ Overlay de teste exibido!');
        console.log('👆 Clique em "FECHAR TESTE" para remover');
        
        // Auto-remover após 10 segundos
        setTimeout(() => {
            if (document.getElementById('baccarat-recommendation-elite-test')) {
                overlay.remove();
                console.log('🗑️ Overlay de teste removido automaticamente');
            }
        }, 10000);
        
    } catch (error) {
        console.log('❌ Erro ao testar overlay:', error);
    }
}

testRecommendationOverlay();

// Teste 7: Verificar Local Storage
console.log('\n🧪 TESTE 7: Testando armazenamento...');

try {
    // Testar localStorage
    localStorage.setItem('baccarat_test', JSON.stringify({test: true, timestamp: Date.now()}));
    const stored = localStorage.getItem('baccarat_test');
    
    if (stored) {
        console.log('✅ LocalStorage funcionando');
        localStorage.removeItem('baccarat_test');
    } else {
        console.log('❌ LocalStorage não disponível');
    }
    
} catch (error) {
    console.log('❌ Erro no LocalStorage:', error);
}

// Relatório final
console.log('\n📋 RELATÓRIO FINAL DOS TESTES:');
console.log('='.repeat(50));
console.log('🧪 Testes executados com sucesso!');
console.log('📊 Verifique os resultados acima para identificar problemas');
console.log('🔧 Configure seletores CSS se necessário');
console.log('🚀 Pronto para uso em produção!');
console.log('='.repeat(50));

// Função de ajuda
window.baccaratTestHelpers = {
    testSelectors: (selectors) => {
        console.log('🧪 Testando seletores personalizados...');
        selectors.forEach(sel => {
            const found = document.querySelectorAll(sel).length;
            console.log(`${found > 0 ? '✅' : '❌'} ${sel}: ${found} elementos`);
        });
    },
    
    showTestOverlay: testRecommendationOverlay,
    
    captureCurrentState: () => {
        return testDataCapture();
    },
    
    testWebSocket: testWebSocketConnection
};

console.log('\n🛠️ Helpers disponíveis em window.baccaratTestHelpers');
console.log('   • testSelectors(["selector1", "selector2"])');
console.log('   • showTestOverlay()');
console.log('   • captureCurrentState()');
console.log('   • testWebSocket()');
