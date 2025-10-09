@echo off
echo.
echo ====================================================
echo    🎯 BACCARAT CHROME EXTENSION - INSTALACAO RAPIDA
echo ====================================================
echo.

echo 📋 Verificando arquivos necessarios...

if not exist "manifest.json" (
    echo ❌ Erro: manifest.json nao encontrado!
    echo    Execute este script na pasta da extensao.
    pause
    exit /b 1
)

if not exist "content-script.js" (
    echo ❌ Erro: content-script.js nao encontrado!
    pause
    exit /b 1
)

echo ✅ Arquivos encontrados!
echo.

echo 🚀 INSTRUCOES DE INSTALACAO:
echo.
echo 1. Abra o Google Chrome
echo 2. Digite na barra de endereco: chrome://extensions/
echo 3. Ative o "Modo do desenvolvedor" (canto superior direito)
echo 4. Clique em "Carregar extensao sem compactacao"
echo 5. Selecione esta pasta: %CD%
echo 6. A extensao aparecera na toolbar com icone 🎯
echo.

echo ⚙️  CONFIGURACAO RAPIDA:
echo.
echo 1. Clique no icone da extensao 🎯
echo 2. Clique em "🔌 Conectar MCP" 
echo 3. Abra um jogo Baccarat em qualquer site suportado
echo 4. A extensao detectara automaticamente!
echo.

echo 🌐 SITES SUPORTADOS:
echo   • Betano (betano.com, betano.com.br)
echo   • Stake (stake.com)  
echo   • Blaze (blaze.com)
echo   • Evolution Gaming (evolution.com, evo-games.com)
echo.

echo 📡 MCP SERVER:
echo   • Certifique-se que seu MCP Server esta rodando na porta 8765
echo   • URL padrao: ws://localhost:8765
echo   • HTTP API: http://localhost:8766
echo.

echo 🔧 TROUBLESHOOTING:
echo   • Se nao detectar jogo: Configure seletores CSS na aba Config
echo   • Se nao conectar MCP: Verifique se server esta rodando
echo   • Logs detalhados: Aba Logs na extensao
echo.

echo ✅ INSTALACAO PRONTA!
echo    Siga as instrucoes acima para ativar a extensao.
echo.

pause
