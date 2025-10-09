@echo off
REM Betano Baccarat - Start Automation (Windows)

echo ========================================
echo   BETANO BACCARAT - SISTEMA AUTOMATICO
echo ========================================
echo.

REM Change to project directory
cd /d "%~dp0.."

REM Check if .env exists
if not exist ".env" (
    echo [ERRO] Arquivo .env nao encontrado!
    echo.
    echo Por favor:
    echo 1. Copie .env.example para .env
    echo 2. Preencha suas credenciais
    echo.
    pause
    exit /b 1
)

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERRO] Python nao encontrado!
    echo Instale Python 3.8+ de python.org
    pause
    exit /b 1
)

REM Install dependencies if needed
if not exist "venv\" (
    echo Criando ambiente virtual...
    python -m venv venv
    call venv\Scripts\activate
    echo Instalando dependencias...
    pip install -r requirements.txt
) else (
    call venv\Scripts\activate
)

echo.
echo Iniciando sistema automatico...
echo.

REM Run main
python betano_analyzer\main_auto.py

pause
