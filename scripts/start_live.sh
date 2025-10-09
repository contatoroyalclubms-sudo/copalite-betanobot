#!/bin/bash
# Betano Baccarat - Start Automation (Linux/Mac)

echo "========================================"
echo "  BETANO BACCARAT - SISTEMA AUTOMATICO"
echo "========================================"
echo ""

# Change to project directory
cd "$(dirname "$0")/.."

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "[ERRO] Arquivo .env não encontrado!"
    echo ""
    echo "Por favor:"
    echo "1. Copie .env.example para .env"
    echo "2. Preencha suas credenciais"
    echo ""
    exit 1
fi

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "[ERRO] Python não encontrado!"
    echo "Instale Python 3.8+ do python.org"
    exit 1
fi

# Create venv if needed
if [ ! -d "venv" ]; then
    echo "Criando ambiente virtual..."
    python3 -m venv venv
    source venv/bin/activate
    echo "Instalando dependências..."
    pip install -r requirements.txt
else
    source venv/bin/activate
fi

echo ""
echo "Iniciando sistema automático..."
echo ""

# Run main
python betano_analyzer/main_auto.py
