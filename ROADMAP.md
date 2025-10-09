# 🗺️ ROADMAP COMPLETO - SISTEMA AUTOMÁTICO BACCARAT

## 📋 VISÃO GERAL

Este documento detalha **TUDO** que será implementado passo a passo para transformar seu sistema manual em **TOTALMENTE AUTOMÁTICO**.

---

## ✅ FASE 0 - O QUE VOCÊ JÁ TEM (100% Funcional)

### Arquivos Existentes:
```
betano_analyzer/
├── core/
│   ├── analyzer.py              ✅ 4 padrões (streak, zigzag, double, statistical)
│   ├── scraper.py               ✅ Playwright browser automation
│   └── telegram_bot.py          ✅ Telegram notifications
├── big_road_analyzer.py         ✅ 5 indicadores internos
├── confluence_system.py         ✅ 6 gráficos de confluência
├── evolution_patterns.py        ✅ 10 padrões Evolution Gaming
├── ultra_precision_bot.py       ✅ Orquestrador principal
└── main.py                      ✅ Sistema manual (digita P/B/T)
```

### Problema Atual:
- ❌ Você precisa digitar P/B/T manualmente
- ❌ Não captura dados automaticamente da tela
- ❌ Não abre navegador e vai até a mesa automaticamente

---

## 🚀 FASE 1 - AUTOMAÇÃO CORE (O QUE ESTOU CRIANDO AGORA)

### Objetivo:
Capturar resultados automaticamente da tela + navegar até a mesa + integrar com sua análise existente.

### 1.1 - Módulo Collector (OCR) ✅ CRIADO

**Arquivos:**
```
collector/
├── __init__.py                  ✅ Module init
├── preprocessor.py              ✅ OpenCV pipeline (gray, threshold, denoise)
└── ocr_stream.py                ✅ OCR em tempo real com EasyOCR
```

**Funcionalidades:**
- ✅ Captura ROI (região da tela) configurável
- ✅ 3 estratégias de detecção:
  - EasyOCR (texto)
  - Color detection (azul=P, vermelho=B, verde=T)
  - Template matching (ícones)
- ✅ Sistema de votação (consenso 2/3)
- ✅ Callback assíncrono `on_result(symbol, timestamp)`
- ✅ CLI: `python -m collector.ocr_stream --roi 100,200,360,120 --fps 2`

**Detalhes Técnicos:**
```python
# preprocessor.py
- Resize 2x para melhor OCR
- Grayscale conversion
- Adaptive threshold
- Morphological operations (dilate + erode)
- Color detection (HSV ranges)
- Template matching (cv2.matchTemplate)

# ocr_stream.py
- EasyOCR reader (pt + en)
- Multi-strategy detection com votação
- Anti-duplicação (5s cooldown)
- Stats tracking
- Async capture loop @ configurable FPS
```

---

### 1.2 - Módulo Automation (Navegação) 🔄 PRÓXIMO

**Arquivos:**
```
automation/
├── __init__.py
├── betano_nav.py                # Navegação automática
└── human_behavior.py            # Anti-detecção
```

**Funcionalidades:**
- Login automático na Betano
- Navegar até Baccarat A
- Abrir mesa específica
- Anti-detecção:
  - `undetected-chromedriver`
  - Mouse movements com curvas Bézier
  - Typing com delays randômicos
  - Random scrolling
  - User-agent brasileiro

**Exemplo de Uso:**
```python
from automation.betano_nav import BetanoNavigator

nav = BetanoNavigator()
await nav.login(email, password)
await nav.goto_baccarat()
await nav.open_table("Baccarat A")
# Navegador fica aberto na mesa
```

---

### 1.3 - Módulo Pipeline (Orquestração) 🔄 PRÓXIMO

**Arquivos:**
```
pipeline/
├── __init__.py
├── live_pipeline.py             # Orquestrador principal
├── event_queue.py               # Queue thread-safe
└── watchdog.py                  # Auto-recovery
```

**Funcionalidades:**
- Orquestra OCR + Navigator + Analyzer
- `asyncio.Queue` para eventos ROUND_RESULT
- CSV rotativo: `data/live/live_results_20251007.csv`
- Watchdog:
  - Detecta ROI inválido (OCR falhando 5x)
  - Tira screenshot debug
  - Tenta recalibrar
  - Alerta Telegram
  - Fallback para modo manual

**Fluxo:**
```
Navigator abre mesa
    ↓
OCR captura tela @ 2 FPS
    ↓
Detecta P/B/T
    ↓
Envia evento para Queue
    ↓
Pipeline processa
    ↓
Alimenta Analyzers (seu código)
    ↓
Gera sinais
    ↓
Telegram notifica
```

---

### 1.4 - Módulo Integration (Ponte) 🔄 PRÓXIMO

**Arquivos:**
```
integration/
├── __init__.py
└── bridge.py                    # Conecta OCR → betano_analyzer
```

**Funcionalidade:**
```python
class AutomationBridge:
    def __init__(self):
        # OCR novo
        self.ocr = OCRStream()

        # Seus analisadores (código existente - ZERO MUDANÇAS)
        self.pattern_analyzer = PatternAnalyzer()
        self.big_road = BigRoadAnalyzer()
        self.confluence = ConfluenceSystem()
        self.evolution = EvolutionPatterns()
        self.telegram = TelegramSignaler()

    async def on_ocr_result(self, symbol, timestamp):
        # Converter P/B/T → GameResult
        game_result = GameResult(outcome=symbol, ...)

        # Adicionar aos seus analisadores
        self.pattern_analyzer.add_result(game_result)
        self.big_road.add_result(game_result)
        self.confluence.add_result(game_result)

        # Sua lógica de análise (ZERO MUDANÇAS)
        await self.analyze_and_signal()
```

**Vantagem:**
- ✅ SEU CÓDIGO NÃO MUDA
- ✅ Apenas alimenta com dados automáticos
- ✅ Toda lógica de análise permanece igual

---

### 1.5 - Configuração Centralizada 🔄 PRÓXIMO

**Arquivos:**
```
config/
├── settings.yaml                # Configuração principal
└── roi_profiles.json            # ROIs por resolução
```

**settings.yaml:**
```yaml
ocr:
  roi:
    x: 100
    y: 200
    width: 360
    height: 120
  fps: 2
  confidence_threshold: 0.75
  strategies:
    ocr: true
    color: true
    template: false

betano:
  email: ${BETANO_EMAIL}
  password: ${BETANO_PASSWORD}
  url: "https://www.betano.com/casino/live/baccarat-a"
  headless: false

pipeline:
  csv_rotation: daily
  csv_path: "data/live/live_results_{date}.csv"
  watchdog_enabled: true
  watchdog_failure_threshold: 5

telegram:
  bot_token: ${TELEGRAM_BOT_TOKEN}
  chat_id: ${TELEGRAM_CHAT_ID}
  throttle_seconds: 60
```

**roi_profiles.json:**
```json
{
  "1920x1080": {"x": 100, "y": 200, "w": 360, "h": 120},
  "2560x1440": {"x": 133, "y": 267, "w": 480, "h": 160},
  "3840x2160": {"x": 200, "y": 400, "w": 720, "h": 240}
}
```

---

### 1.6 - Scripts e Ferramentas 🔄 PRÓXIMO

**Arquivos:**
```
scripts/
├── start_live.bat               # Launcher Windows
├── start_live.sh                # Launcher Linux/Mac
├── calibrate_roi.py             # Tool interativa de calibração
└── test_ocr.py                  # Test OCR isolado
```

**calibrate_roi.py:**
```python
# Interface gráfica para selecionar ROI
python scripts/calibrate_roi.py

# 1. Abre navegador na mesa
# 2. Você clica na área de resultados
# 3. Sistema detecta coordenadas
# 4. Salva em roi_profiles.json
# 5. Testa captura em tempo real
```

**start_live.bat:**
```batch
@echo off
echo Iniciando sistema automatico...
cd /d "%~dp0.."
python betano_analyzer/main_auto.py
pause
```

---

### 1.7 - Testes Automatizados 🔄 PRÓXIMO

**Arquivos:**
```
tests/
├── test_ocr_stream.py           # Testes OCR
├── test_betano_nav.py           # Testes navegação
├── test_pipeline.py             # Testes integração
└── fixtures/
    ├── images/
    │   ├── player_1.png         # Imagens sintéticas para teste
    │   ├── banker_1.png
    │   └── tie_1.png
    └── templates/
        ├── P.png                # Templates de ícones
        ├── B.png
        └── T.png
```

**test_ocr_stream.py:**
```python
def test_ocr_detects_player():
    img = cv2.imread('fixtures/images/player_1.png')
    result = ocr.detect(img)
    assert result[0] == 'P'
    assert result[1] > 0.75

def test_color_detection():
    # Imagem com círculo azul
    assert preprocessor.detect_color(blue_img) == 'P'

def test_template_matching():
    # Match com template
    assert preprocessor.template_match(img, templates) == ('P', 0.85)
```

---

### 1.8 - Entry Point Automático 🔄 PRÓXIMO

**Arquivo:**
```
betano_analyzer/main_auto.py     # Novo ponto de entrada
```

**Funcionalidade:**
```python
async def main():
    """
    MODO TOTALMENTE AUTOMÁTICO:
    1. Abre navegador
    2. Login Betano
    3. Vai para Baccarat A
    4. OCR captura resultados automaticamente
    5. Seus analisadores processam
    6. Telegram envia sinais
    """

    # 1. Navegação
    nav = BetanoNavigator()
    await nav.login()
    await nav.goto_baccarat()

    # 2. Bridge (integra OCR + sua análise)
    bridge = AutomationBridge()
    await bridge.run()

    # Sistema roda infinitamente até Ctrl+C
```

**Uso:**
```bash
python betano_analyzer/main_auto.py

# Output:
# 🚀 SISTEMA AUTOMÁTICO INICIANDO
# 🌐 Abrindo navegador...
# ✅ Login realizado
# ✅ Mesa Baccarat A aberta
# 🔍 OCR iniciado @ 2 FPS
# 📊 Detectado: PLAYER (conf: 0.87)
# ✅ Analisando...
# 🎯 SINAL: BANKER (72% confiança, confluência 83%)
# 📱 Telegram notificado!
```

---

## 📊 FASE 2 - MELHORIAS E OTIMIZAÇÕES (Futuro)

### 2.1 - Dashboard Web Real-time
```
dashboard/
├── app.py                       # FastAPI + WebSocket
├── templates/index.html
└── static/app.css
```

**Features:**
- Gráfico em tempo real dos últimos 100 resultados
- Sinal atual + confiança + confluência
- Estatísticas da sessão (win rate, ROI, PnL)
- Controle remoto (pausar/retomar)

**Acesso:**
```
http://localhost:8000
Auto-atualiza a cada 2s via WebSocket
```

---

### 2.2 - Backtesting Engine
```
backtest/
├── runner.py                    # Motor de backtest
├── metrics.py                   # Sharpe, MaxDD, Win Rate
└── optimizer.py                 # Grid search parâmetros
```

**Features:**
- Carregar CSV histórico (1000+ rodadas)
- Simular estratégias (fixo vs Kelly)
- Otimizar parâmetros (janelas, pesos)
- Relatórios HTML com gráficos

**Uso:**
```bash
python -m backtest.runner --data data/historical/*.csv --output reports/
# Gera: reports/backtest_20251007.html
```

---

### 2.3 - Multi-Mesa Paralela
```
orchestrator/
└── multi_tables.py              # Orquestrar N mesas
```

**Features:**
- Monitorar 3-5 mesas simultaneamente
- ROI diferente por mesa
- Consolidar sinais (melhor oportunidade)
- Portfolio tracking

**Uso:**
```yaml
# config/tables.yaml
tables:
  - name: "Baccarat A"
    roi: [100, 200, 360, 120]
    weight: 1.0
  - name: "Baccarat B"
    roi: [500, 200, 360, 120]
    weight: 0.8
```

---

### 2.4 - Machine Learning (Opcional)
```
ml/
├── feature_store.py             # Extrair features dos roads
├── train.py                     # Train RandomForest
└── model.pkl                    # Modelo treinado
```

**Features:**
- Extrair 50+ features (roads, streaks, ratios)
- Train/validation split temporal
- Feature como "voto adicional" (não decisor único)
- Continuar usando confluência como base

---

## 🎯 CRITÉRIOS DE ACEITE (DoD)

### ✅ Fase 1 Completa Quando:

1. **OCR Funciona:**
   ```bash
   python -m collector.ocr_stream --help
   # Mostra ajuda

   python -m collector.ocr_stream --roi 100,200,360,120 --fps 2
   # Captura tela e detecta P/B/T
   ```

2. **Navegação Funciona:**
   ```bash
   python -m automation.betano_nav --test
   # Abre navegador, faz login, vai para mesa
   ```

3. **Pipeline Funciona:**
   ```bash
   python -m pipeline.live_pipeline
   # Cria/atualiza data/live/live_results_20251007.csv
   # Com colunas: timestamp, round_id, result
   ```

4. **Sistema Completo Funciona:**
   ```bash
   python betano_analyzer/main_auto.py
   # Navegador abre
   # OCR captura
   # Análise roda
   # Telegram notifica
   ```

5. **Testes Passam:**
   ```bash
   pytest tests/ -v
   # Todos os testes passam
   ```

6. **Integração com Código Existente:**
   - ✅ PatternAnalyzer recebe dados automáticos
   - ✅ BigRoadAnalyzer continua funcionando
   - ✅ ConfluenceSystem gera sinais
   - ✅ Telegram envia notificações
   - ✅ **ZERO MUDANÇAS** no seu código existente

---

## 📦 ESTRUTURA FINAL

```
betano jogo/
│
├── betano_analyzer/             # ✅ SISTEMA EXISTENTE (intacto)
│   ├── core/
│   ├── big_road_analyzer.py
│   ├── confluence_system.py
│   ├── evolution_patterns.py
│   ├── ultra_precision_bot.py
│   ├── main.py                  # Modo manual (mantém)
│   └── main_auto.py             # ⭐ Modo automático (novo)
│
├── collector/                   # ⭐ NOVO - OCR
│   ├── __init__.py
│   ├── ocr_stream.py
│   └── preprocessor.py
│
├── automation/                  # ⭐ NOVO - Navegação
│   ├── __init__.py
│   ├── betano_nav.py
│   └── human_behavior.py
│
├── pipeline/                    # ⭐ NOVO - Orquestração
│   ├── __init__.py
│   ├── live_pipeline.py
│   ├── event_queue.py
│   └── watchdog.py
│
├── integration/                 # ⭐ NOVO - Ponte
│   ├── __init__.py
│   └── bridge.py
│
├── config/                      # ⭐ NOVO - Configuração
│   ├── settings.yaml
│   └── roi_profiles.json
│
├── scripts/                     # ⭐ NOVO - Ferramentas
│   ├── start_live.bat
│   ├── start_live.sh
│   └── calibrate_roi.py
│
├── tests/                       # ⭐ NOVO - Testes
│   ├── test_ocr_stream.py
│   ├── test_betano_nav.py
│   └── fixtures/
│
├── data/
│   └── live/                    # CSV rotativo
│
├── .env                         # Credenciais
├── requirements.txt             # Dependencies
├── ROADMAP.md                   # 🗺️ Este arquivo
└── README_AUTO.md               # Documentação do sistema automático
```

---

## ⏱️ CRONOGRAMA

### Dia 1 (HOJE):
- [x] Collector (OCR)
- [ ] Automation (Navegação)
- [ ] Pipeline (Orquestração)
- [ ] Integration (Ponte)

### Dia 2:
- [ ] Config files
- [ ] Scripts e ferramentas
- [ ] Testes
- [ ] main_auto.py

### Dia 3:
- [ ] Documentação
- [ ] Calibração inicial
- [ ] Testes end-to-end
- [ ] Deploy

---

## 🎉 RESULTADO FINAL

**Antes (Manual):**
```
Você: P [ENTER]
Sistema: ✅ Registrado
Você: B [ENTER]
Sistema: ✅ Registrado
...
```

**Depois (Automático):**
```
$ python betano_analyzer/main_auto.py

🚀 Sistema automático rodando
🔍 OCR @ 2 FPS
📊 Detectado: PLAYER (0.92)
📊 Detectado: BANKER (0.88)
📊 Detectado: BANKER (0.91)
🎯 SINAL: PLAYER (74% conf, 83% confluence)
📱 Telegram enviado!
```

**Você só observa e decide se aposta!** ✅

---

## 📞 STATUS ATUAL

**Progresso: 25% ✅**

- [x] Collector module (OCR) ✅
- [x] Roadmap documentation ✅
- [ ] Automation module (navegação) 🔄 PRÓXIMO
- [ ] Pipeline module
- [ ] Integration bridge
- [ ] Config files
- [ ] Scripts
- [ ] Tests
- [ ] Documentation

**Continuando com implementação all-in...** 🚀
