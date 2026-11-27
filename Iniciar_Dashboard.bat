@echo off
setlocal EnableExtensions
title Dashboard Automatico - Preparando...
color 0B
cd /d "%~dp0"

echo.
echo   =====================================================
echo        DASHBOARD AUTOMATICO  -  preparando tudo...
echo   =====================================================
echo.

rem -----------------------------------------------------------
rem  1) Verifica se o Python esta instalado
rem -----------------------------------------------------------
echo   [1/3] Procurando o Python...
set "PY="
python --version >nul 2>&1 && set "PY=python"
if not defined PY (
    py -3 --version >nul 2>&1 && set "PY=py -3"
)
if not defined PY goto :sem_python
for /f "tokens=2" %%v in ('%PY% --version 2^>^&1') do echo         Python %%v encontrado.

if not exist "app.py" goto :sem_arquivos
if not exist "requirements.txt" goto :sem_arquivos

rem -----------------------------------------------------------
rem  2) Instala as dependencias em silencio
rem -----------------------------------------------------------
echo.
echo   [2/3] Verificando as bibliotecas necessarias...
echo         (na primeira vez pode levar alguns minutos - aguarde)
set "LOG=%TEMP%\dashboard_instalacao.log"

%PY% -m pip --version >nul 2>&1
if errorlevel 1 %PY% -m ensurepip --upgrade >"%LOG%" 2>&1

%PY% -m pip install --quiet --disable-pip-version-check --no-warn-script-location -r requirements.txt >"%LOG%" 2>&1
if errorlevel 1 (
    rem Sem permissao de administrador? Tenta instalar so para este usuario.
    %PY% -m pip install --user --quiet --disable-pip-version-check --no-warn-script-location -r requirements.txt >>"%LOG%" 2>&1
    if errorlevel 1 goto :erro_pip
)
echo         Tudo pronto!

rem Evita que o Streamlit pare pedindo e-mail na primeira execucao
if not exist "%USERPROFILE%\.streamlit\credentials.toml" (
    mkdir "%USERPROFILE%\.streamlit" >nul 2>&1
    >"%USERPROFILE%\.streamlit\credentials.toml" echo [general]
    >>"%USERPROFILE%\.streamlit\credentials.toml" echo email = ""
)

rem -----------------------------------------------------------
rem  3) Abre o dashboard (servidor fica numa janela minimizada)
rem -----------------------------------------------------------
echo.
echo   [3/3] Abrindo o dashboard no seu navegador...
start "Dashboard Automatico - NAO FECHE (feche para encerrar o painel)" /min %PY% -m streamlit run app.py ^
    --server.headless false ^
    --browser.gatherUsageStats false ^
    --client.toolbarMode minimal ^
    --theme.base light ^
    --theme.primaryColor "#1E88E5" ^
    --theme.backgroundColor "#F5F7FB" ^
    --theme.secondaryBackgroundColor "#FFFFFF" ^
    --theme.textColor "#0F172A"

echo.
echo         O navegador vai abrir em instantes.
echo         Para encerrar o painel, feche a janela minimizada
echo         "Dashboard Automatico" na barra de tarefas.
timeout /t 5 /nobreak >nul
exit /b 0

rem ===========================================================
:sem_python
echo.
echo   [X] O Python nao foi encontrado neste computador.
echo.
echo       1. Na pagina que vai abrir, baixe o Python (botao amarelo).
echo       2. Na instalacao, MARQUE a opcao "Add python.exe to PATH".
echo       3. Depois, de dois cliques neste arquivo novamente.
echo.
start "" "https://www.python.org/downloads/"
pause
exit /b 1

:sem_arquivos
echo.
echo   [X] Nao encontrei o app.py e/ou o requirements.txt.
echo       Extraia TODO o conteudo do ZIP para uma pasta antes de
echo       abrir este arquivo (nao rode de dentro do ZIP).
echo.
pause
exit /b 1

:erro_pip
echo.
echo   [X] Nao foi possivel instalar as bibliotecas.
echo       Verifique sua conexao com a internet e tente de novo.
echo       Detalhes do erro em: %LOG%
echo.
pause
exit /b 1
