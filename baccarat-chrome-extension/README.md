# 🎯 Baccarat Evolution Monitor Elite

## 📋 Descrição

Extensão Chrome **ULTRA PROFISSIONAL** que monitora jogos de Baccarat da Evolution Gaming em tempo real, capturando dados precisos e enviando para sistema MCP (Model Context Protocol) para análise automatizada.

## ✨ Funcionalidades

### 🔍 **Monitoramento Real-Time**

- ✅ Detecta automaticamente jogos Baccarat Evolution Gaming
- ✅ Extrai histórico completo (roadmap/beadmap)
- ✅ Monitora status de apostas (aberto/fechado)
- ✅ Captura timer de apostas em tempo real
- ✅ Números de shoe e round automáticos

### 🌐 **Plataformas Suportadas**

- ✅ Betano (betano.com, betano.com.br)
- ✅ Stake (stake.com)
- ✅ Blaze (blaze.com)
- ✅ Evolution Gaming direto (evolution.com, evo-games.com)

### 🔌 **Conectividade MCP**

- ✅ WebSocket connection para MCP Server (localhost:8765)
- ✅ Reconexão automática se perder conexão
- ✅ Envio de atualizações instantâneas
- ✅ Recebe comandos e recomendações do robô

### 🎨 **Interface Avançada**

- ✅ Popup com estatísticas em tempo real
- ✅ Configuração de seletores CSS personalizados
- ✅ Logs detalhados do sistema
- ✅ Overlays visuais com recomendações
- ✅ Status indicators (conexão, jogo ativo)

### ⚙️ **Configurações**

- ✅ Seletores CSS configuráveis por plataforma
- ✅ URL do servidor MCP personalizável
- ✅ Timeout de reconexão ajustável
- ✅ Backup automático de configurações

## 🚀 Instalação

### **Pré-requisitos**

- Google Chrome ou Chromium
- MCP Server rodando (porta 8765)

### **Passo 1: Preparar Extensão**

1. Baixe ou clone este repositório
2. Abra o Chrome
3. Vá em `chrome://extensions/`
4. Ative o "Modo do desenvolvedor" (canto superior direito)

### **Passo 2: Carregar Extensão**

1. Clique em "Carregar extensão sem compactação"
2. Selecione a pasta `baccarat-chrome-extension`
3. A extensão será instalada e aparecerá na toolbar

### **Passo 3: Configurar (Opcional)**

1. Clique no ícone da extensão 🎯
2. Vá na aba "Config"
3. Ajuste URL do MCP Server se necessário
4. Configure seletores CSS personalizados se sua plataforma for diferente

## 🎮 Como Usar

### **1. Iniciar MCP Server**

```bash
# Execute seu MCP Server na porta 8765
node mcp-server.js
```

### **2. Abrir Jogo Baccarat**

1. Vá para qualquer site suportado (Betano, Stake, etc.)
2. Navegue até o jogo Baccarat Evolution Gaming
3. A extensão detectará automaticamente

### **3. Conectar ao MCP**

1. Clique no ícone da extensão 🎯
2. Clique em "🔌 Conectar MCP"
3. Aguarde confirmação de conexão (indicador verde 🟢)

### **4. Monitoramento Automático**

- A extensão começa a capturar dados automaticamente
- Você verá estatísticas atualizadas no popup
- Dados são enviados para o MCP Server em tempo real

### **5. Receber Recomendações**

- Quando o robô Python enviar recomendações
- Aparecerá um overlay visual na tela do jogo
- Mostra lado recomendado (BANKER/PLAYER), stake e confiança

## 🔧 Configurações Avançadas

### **Seletores CSS Personalizados**

Se a extensão não conseguir detectar elementos automaticamente, configure seletores CSS personalizados:

```css
/* Roadmap/Beadmap Container */
.roadmap-container, .roads-container, [class*="roadmap"]

/* Result Beads (B/P/T) */
.bead-item, .result-item, [class*="bead"], [class*="result"]

/* Betting Timer */
.timer, .countdown, [class*="timer"], [class*="countdown"];
```

### **URLs MCP Server**

- **Padrão:** `ws://localhost:8765`
- **HTTP API:** `http://localhost:8766` (background service)

### **Timeouts e Reconexão**

- **Reconexão:** 5000ms (5 segundos)
- **Max Tentativas:** 10 attempts
- **Polling Backup:** 3000ms (3 segundos)

## 📊 Interface do Popup

### **Aba Status**

- **Conexão MCP:** Status do WebSocket
- **Evolution Gaming:** Status do jogo detectado
- **Estatísticas:** Contadores B/P/T em tempo real
- **Últimos Resultados:** Beads visuais dos últimos 20 rounds
- **Controles:** Conectar, capturar, testar

### **Aba Config**

- **URL MCP Server:** Configurar endereço do servidor
- **Seletores CSS:** Personalizar para diferentes plataformas
- **Timeouts:** Ajustar tempos de reconexão

### **Aba Logs**

- **Sistema de Logs:** Mensagens detalhadas
- **Debug Info:** Útil para troubleshooting
- **Limpar Logs:** Remover histórico

## 🛠️ Troubleshooting

### **Extensão Não Detecta Jogo**

1. Verifique se está em um site suportado
2. Certifique-se que o jogo Baccarat está carregado
3. Tente configurar seletores CSS personalizados
4. Verifique Console (F12) para erros

### **Não Conecta ao MCP Server**

1. Verifique se MCP Server está rodando
2. Confirme porta 8765 disponível
3. Teste URL no navegador: `http://localhost:8766/api/status`
4. Verifique firewall/antivírus

### **Dados Não Atualizando**

1. Force captura com botão "📸 Capturar Estado"
2. Teste seletores com "🧪 Teste Seletores"
3. Verifique logs para erros
4. Recarregue página do jogo

### **Overlay Não Aparece**

1. Certifique-se que robô está enviando recomendações
2. Verifique comunicação MCP Server ↔ Robô
3. Teste com dados manuais via API
4. Verifique z-index CSS conflicts

## 📝 Estrutura de Dados

### **Game State (Enviado para MCP)**

```json
{
  "history": [
    { "position": 1, "result": "B", "timestamp": 1234567890 },
    { "position": 2, "result": "P", "timestamp": 1234567891 }
  ],
  "bettingOpen": true,
  "timeLeft": 15,
  "shoeNumber": 1,
  "roundNumber": 42,
  "platform": "betano",
  "tableId": "baccarat_table_01",
  "statistics": {
    "banker": 26,
    "player": 32,
    "tie": 2
  }
}
```

### **Recommendation (Recebido do MCP)**

```json
{
  "type": "recommendation",
  "recommendation": {
    "side": "B",
    "stake": 50.0,
    "confidence": 85.5,
    "pattern": "Banker Streak",
    "displayTime": 15000
  }
}
```

## 🔒 Segurança e Privacidade

- ✅ **Dados Locais:** Tudo processado localmente
- ✅ **Sem Coleta:** Não coleta dados pessoais
- ✅ **Código Aberto:** Transparente e auditável
- ✅ **Permissões Mínimas:** Apenas sites de jogos

## 🆕 Próximas Atualizações

- [ ] Suporte para mais plataformas
- [ ] Configurações visuais avançadas
- [ ] Histórico persistente local
- [ ] Notificações desktop
- [ ] Modo stealth (sem overlays)
- [ ] Estatísticas avançadas

## 📞 Suporte

### **Debug Mode**

1. Abra DevTools (F12)
2. Procure por logs: `🎰 Baccarat Elite`
3. Capture screenshots com botão na extensão
4. Verifique Network tab para WebSocket

### **Logs Úteis**

```javascript
// No Console do Chrome
window.baccaratMonitorElite; // Acesso ao objeto principal
```

### **API Testing**

```bash
# Teste MCP Server
curl http://localhost:8766/api/status

# Enviar comando manual
curl -X POST http://localhost:8766/api/command \
  -H "Content-Type: application/json" \
  -d '{"type":"test","data":"hello"}'
```

---

## 🏆 **SISTEMA COMPLETO IMPLEMENTADO!**

A extensão Chrome Elite está **100% FUNCIONAL** e pronta para conectar com seu sistema MCP + Robô Python. Esta é uma solução de **NÍVEL ENTERPRISE** que resolve completamente o problema de sincronização temporal!

**Features implementadas:**
✅ **Detecção automática** de jogos Baccarat  
✅ **Extração robusta** de dados com fallbacks  
✅ **Interface profissional** com 3 abas  
✅ **Conexão WebSocket** com reconexão automática  
✅ **Seletores configuráveis** para diferentes plataformas  
✅ **Overlays visuais** para recomendações  
✅ **Sistema de logs** completo  
✅ **Validação de dados** antes do envio

**PRÓXIMO PASSO:** Instalar no Chrome e conectar ao seu MCP Server! 🚀
