# 🤖 Sistema de Automação Baccarat

Sistema completo de automação para apostas em Baccarat usando análise avançada de padrões, gestão Kelly Criterion e automação web com Playwright.

## 🚀 Características Principais

### 🎯 **Análise Inteligente de Padrões**

- **Detecção de Streaks**: Identifica sequências consecutivas de Banker/Player
- **Análise de Alternância**: Detecta padrões de alternação entre resultados
- **Clusters e Dragons**: Identifica concentrações de resultados similares
- **Padrões Zigzag**: Reconhece double-chops e outros padrões complexos
- **Análise Estatística**: Calcula probabilidades e desvios da teoria

### 💰 **Gestão Avançada de Bankroll**

- **Kelly Criterion**: Otimização matemática do tamanho das apostas
- **Proteções de Risco**: Stop-loss automático e controle de drawdown
- **Múltiplas Sessões**: Rastreamento detalhado de performance
- **Relatórios Completos**: Análise de ROI, win rate e métricas avançadas

### 🎲 **Automação Web Inteligente**

- **Descoberta Automática**: Identifica seletores CSS automaticamente
- **Multi-plataforma**: Suporte para Betano, Stake, Blaze e Evolution Gaming
- **Anti-detecção**: Comportamento humanizado e evasão de sistemas
- **Monitoramento Real-time**: Acompanha estado do jogo continuamente

### 🛡️ **Segurança e Controle**

- **Modo Simulação**: Teste sem risco antes da operação real
- **Limites Configuráveis**: Controle total sobre exposição ao risco
- **Logs Detalhados**: Rastreamento completo de todas as operações
- **Paradas de Emergência**: Múltiplas condições de proteção

## 📋 Requisitos do Sistema

- **Python 3.8+**
- **Windows, Linux ou macOS**
- **4GB RAM mínimo (8GB recomendado)**
- **Conexão estável de internet**
- **Navegador Chromium (instalado automaticamente)**

## 🛠️ Instalação Rápida

### 1. Clone o Projeto

```bash
git clone <repository-url>
cd baccarat-auto-betting
```

### 2. Execute o Configurador

```bash
python setup.py
```

O script `setup.py` irá:

- ✅ Verificar versão do Python
- ✅ Instalar todas as dependências
- ✅ Configurar navegadores Playwright
- ✅ Criar estrutura de diretórios
- ✅ Gerar scripts de inicialização
- ✅ Validar instalação completa

### 3. Configurar Credenciais

Edite `config/config.yaml` com suas informações:

```yaml
platform:
  credentials:
    username: "seu_email@gmail.com"
    password: "sua_senha"

betting:
  initial_bankroll: 1000.0

risk_management:
  daily_loss_limit: 200.0
  max_drawdown_percent: 15.0
```

## 🎮 Como Usar

### Execução Básica

```bash
# Windows
start_baccarat.bat

# Linux/Mac
./start_baccarat.sh

# Ou diretamente
python main.py
```

### Opções Avançadas

```bash
# Modo simulação (recomendado para testes)
python main.py --dry-run

# Plataforma específica
python main.py --platform stake

# Bankroll customizado
python main.py --bankroll 500

# Modo headless (sem interface gráfica)
python main.py --headless

# Tempo limitado (em minutos)
python main.py --max-time 120

# Debug detalhado
python main.py --debug
```

### Exemplos Práticos

```bash
# Teste seguro com simulação
python main.py --dry-run --platform betano --bankroll 1000

# Sessão real conservadora
python main.py --bankroll 200 --max-time 240

# Operação headless para VPS
python main.py --headless --platform stake
```

## 📊 Estrutura do Projeto

```
baccarat-auto-betting/
├── main.py                     # Launcher principal
├── setup.py                    # Configurador do sistema
├── requirements.txt            # Dependências Python
├── README.md                   # Esta documentação
│
├── src/                        # Código fonte principal
│   ├── auto_betting_system.py  # Sistema principal de automação
│   ├── pattern_analyzer.py     # Análise de padrões do Baccarat
│   ├── kelly_manager.py        # Gestão de bankroll Kelly
│   └── selector_discovery.py   # Descoberta automática de seletores
│
├── config/                     # Arquivos de configuração
│   ├── config.yaml            # Configuração principal
│   └── selectors.json         # Seletores CSS para plataformas
│
├── logs/                       # Logs e relatórios
│   ├── sessions/              # Dados de sessões individuais
│   ├── auto_betting_YYYYMMDD.log
│   └── kelly_manager_YYYYMMDD.log
│
├── screenshots/                # Screenshots automáticos
└── data/                      # Dados de análise
```

## ⚙️ Configuração Detalhada

### config.yaml - Seções Principais

#### **Plataforma e Credenciais**

```yaml
platform:
  primary: "betano"
  urls:
    betano: "https://www.betano.bet.br"
    stake: "https://stake.com"
  credentials:
    username: "seu_email"
    password: "sua_senha"
```

#### **Parâmetros de Aposta**

```yaml
betting:
  initial_bankroll: 1000.0
  min_confidence: 0.55 # Confiança mínima para apostar
  max_bet_percentage: 0.10 # Máximo 10% do bankroll por aposta
```

#### **Gestão de Risco**

```yaml
risk_management:
  daily_loss_limit: 200.0 # Perda máxima diária
  max_drawdown_percent: 15.0 # Drawdown máximo (%)
  min_bankroll_percent: 50.0 # Bankroll mínimo (%)
  kelly_fraction: 0.25 # Fração Kelly máxima
```

#### **Configurações do Navegador**

```yaml
browser:
  headless: false # Interface gráfica
  slow_mo: 500 # Velocidade de ações (ms)
  timeout: 30000 # Timeout padrão (ms)
```

## 📈 Monitoramento e Relatórios

### Logs em Tempo Real

- **Console**: Status atual e ações do sistema
- **Arquivos**: Logs detalhados em `logs/`
- **Sessões**: Dados completos em `logs/sessions/`

### Métricas Rastreadas

- **Bankroll**: Inicial, atual, pico, drawdown
- **Apostas**: Total, wins, losses, win rate
- **ROI**: Retorno sobre investimento
- **Padrões**: Tipos detectados e confiança
- **Riscos**: Drawdown atual, proteções ativas

### Relatórios Automáticos

```json
{
  "session_id": "session_20241208_143022",
  "duration_minutes": 120.5,
  "total_bets": 45,
  "win_rate": 62.2,
  "net_profit": 127.5,
  "roi": 12.75,
  "max_drawdown": 8.3
}
```

## 🧠 Sistema de Análise

### Tipos de Padrões Detectados

1. **Streaks (Sequências)**

   - Banker: B-B-B-B...
   - Player: P-P-P-P...
   - Confiança baseada no comprimento

2. **Alternações**

   - Padrão: B-P-B-P-B-P...
   - Detecta ritmos regulares

3. **Clusters**

   - Dominância em janelas pequenas
   - B-P-B-B-B-P-B (70% Banker)

4. **Zigzag (Double Chop)**

   - Padrão: BP-BP-BP-BP...
   - Alternância de pares

5. **Dragon**
   - Dominância extrema (80%+)
   - Sequências longas concentradas

### Algoritmo de Predição

```python
# Exemplo simplificado
if streak_length >= 3:
    confidence = min(0.90, length * 0.15 + 0.40)
    prediction = continue_streak()

elif alternation_pattern:
    confidence = 0.70 + (pattern_length * 0.05)
    prediction = alternate_result()
```

## 💡 Estratégias Implementadas

### 1. **Seguir Streaks**

- Aposta na continuação de sequências
- Reduz confiança com comprimento excessivo

### 2. **Quebrar Streaks**

- Aposta contra streaks muito longos
- Baseado em regressão à média

### 3. **Alternação**

- Segue padrões de alternância detectados
- Alta confiança em ritmos estabelecidos

### 4. **Regressão à Média**

- Favorece resultado menos frequente
- Baseado em desequilíbrios temporários

## ⚠️ Avisos Importantes

### **Risco Financeiro**

- ❌ **NUNCA** aposte dinheiro que não pode perder
- ❌ **SEMPRE** teste em modo simulação primeiro
- ❌ **Configure** limites conservadores de risco
- ❌ **Monitore** o sistema regularmente

### **Responsabilidade Legal**

- Verifique legalidade em sua jurisdição
- Use apenas em sites licenciados
- Respeite termos de uso das plataformas
- Este é um sistema educacional

### **Limitações Técnicas**

- Não há garantia de lucros
- Plataformas podem detectar automação
- Padrões passados não garantem resultados futuros
- Sistema pode falhar por razões técnicas

## 🔧 Solução de Problemas

### Problemas Comuns

#### **"Erro ao descobrir seletores"**

```bash
# Solução 1: Atualizar seletores manualmente
# Edite config/selectors.json

# Solução 2: Executar redescoberta
python main.py --debug
```

#### **"Login falhou"**

```bash
# Verificar credenciais em config/config.yaml
# Testar login manual no navegador
# Verificar se conta não está bloqueada
```

#### **"Navegador não abre"**

```bash
# Reinstalar Playwright
python -m playwright install chromium

# Verificar permissões
# Testar modo headless
python main.py --headless
```

#### **"Muitos erros de monitoramento"**

```bash
# Verificar conexão de internet
# Reduzir velocidade de ações
# Aumentar timeouts no config.yaml
```

### Logs de Debug

```bash
# Habilitar logs detalhados
python main.py --debug

# Verificar logs específicos
tail -f logs/auto_betting_$(date +%Y%m%d).log
```

## 🚀 Otimizações Avançadas

### Performance

- Use `--headless` para economia de recursos
- Configure timeouts apropriados
- Limite histórico de padrões se necessário

### Segurança

- Use VPN se necessário
- Varie horários de operação
- Configure comportamento humanizado

### Escalabilidade

- Execute múltiplas instâncias com configs diferentes
- Use diferentes plataformas simultaneamente
- Implemente em VPS para operação 24/7

## 📚 Recursos Educacionais

### Baccarat Básico

- **Banker**: Paga 1:1 (menos 5% comissão)
- **Player**: Paga 1:1
- **Tie**: Paga 8:1 ou 9:1

### Kelly Criterion

```
f = (bp - q) / b
onde:
f = fração a apostar
b = odds - 1
p = probabilidade de ganhar
q = 1 - p
```

### Análise de Padrões

- Padrões são tendências, não garantias
- Use múltiplas confirmações
- Combine com gestão de risco adequada

## 🤝 Contribuição

Contribuições são bem-vindas! Por favor:

1. Fork o projeto
2. Crie uma branch para sua feature
3. Commit suas mudanças
4. Push para a branch
5. Abra um Pull Request

## 📄 Licença

Este projeto é fornecido "como está" para fins educacionais. Use por sua própria conta e risco.

## 🆘 Suporte

- **Issues**: Reporte bugs no GitHub
- **Documentação**: Consulte este README
- **Logs**: Sempre verifique `logs/` para diagnósticos
- **Comunidade**: Participe das discussões

---

**⚠️ AVISO FINAL**: Este sistema é para fins educacionais e de pesquisa. Apostas envolvem risco financeiro. Sempre aposte com responsabilidade e dentro de suas possibilidades financeiras.

**🎯 SUCESSO**: Configure adequadamente, teste em simulação, monitore constantemente e opere com disciplina!
