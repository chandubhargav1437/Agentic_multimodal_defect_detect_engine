@echo off
echo ============================================================
echo OLLAMA SETUP - LOCAL LLM WITH NO API COSTS
echo ============================================================
echo.
echo This script will help you set up Ollama for local inference.
echo.
echo ============================================================
echo.

cd /d "%~dp0"

echo [Step 1/5] Checking if Ollama is installed...
where ollama >nul 2>&1
if errorlevel 1 (
    echo.
    echo ❌ Ollama is NOT installed
    echo.
    echo Please install Ollama:
    echo 1. Visit: https://ollama.ai/download
    echo 2. Download and run the installer
    echo 3. Run this script again
    echo.
    pause
    exit /b 1
) else (
    echo ✓ Ollama is installed
    ollama --version
)
echo.

echo [Step 2/5] Checking if Ollama is running...
curl -s http://localhost:11434/api/tags >nul 2>&1
if errorlevel 1 (
    echo ❌ Ollama is NOT running
    echo.
    echo Starting Ollama...
    start "" ollama serve
    timeout /t 3 >nul
    echo ✓ Ollama started
) else (
    echo ✓ Ollama is running
)
echo.

echo [Step 3/5] Checking available models...
ollama list
echo.

echo [Step 4/5] Recommended models for defect diagnosis:
echo.
echo TEXT-ONLY MODELS (Use with YOLOv8 for vision):
echo   1. llama3:8b     - Best quality (5GB, 8GB+ RAM)
echo   2. mistral:7b    - Fast (4GB, 8GB+ RAM)
echo   3. phi3:mini     - Smallest (2.3GB, 4GB+ RAM)
echo.
echo VISION MODELS (Can analyze images directly):
echo   4. llava:7b      - Good quality (4.7GB, 8GB+ RAM)
echo   5. llava:13b     - Best quality (8GB, 16GB+ RAM)
echo.
echo Current models installed:
ollama list | findstr /V "NAME"
echo.

set /p INSTALL_MODEL="Do you want to pull a recommended model? (y/n): "
if /i "%INSTALL_MODEL%"=="y" (
    echo.
    echo Which model do you want to pull?
    echo   1. llama3:8b (Recommended for text)
    echo   2. mistral:7b (Fast alternative)
    echo   3. phi3:mini (Smallest)
    echo   4. llava:7b (Vision capable)
    echo   5. Skip
    echo.
    set /p MODEL_CHOICE="Enter choice (1-5): "
    
    if "%MODEL_CHOICE%"=="1" (
        echo.
        echo Pulling llama3:8b (~5GB download)...
        ollama pull llama3:8b
        set SELECTED_MODEL=llama3:8b
    )
    if "%MODEL_CHOICE%"=="2" (
        echo.
        echo Pulling mistral:7b (~4GB download)...
        ollama pull mistral:7b
        set SELECTED_MODEL=mistral:7b
    )
    if "%MODEL_CHOICE%"=="3" (
        echo.
        echo Pulling phi3:mini (~2.3GB download)...
        ollama pull phi3:mini
        set SELECTED_MODEL=phi3:mini
    )
    if "%MODEL_CHOICE%"=="4" (
        echo.
        echo Pulling llava:7b (~4.7GB download)...
        ollama pull llava:7b
        set SELECTED_MODEL=llava:7b
    )
    if "%MODEL_CHOICE%"=="5" (
        echo Skipping model pull
        set SELECTED_MODEL=llama3:8b
    )
) else (
    set SELECTED_MODEL=llama3:8b
)
echo.

echo [Step 5/5] Updating .env configuration...
echo.
echo Current configuration:
findstr "LLM_PROVIDER\|LLM_MODEL\|OLLAMA" .env
echo.

set /p UPDATE_ENV="Update .env to use Ollama? (y/n): "
if /i "%UPDATE_ENV%"=="y" (
    echo.
    echo Backing up .env to .env.backup...
    copy .env .env.backup >nul
    
    echo Updating .env...
    powershell -Command "(Get-Content .env) -replace '^LLM_PROVIDER=.*', 'LLM_PROVIDER=ollama' | Set-Content .env"
    powershell -Command "(Get-Content .env) -replace '^OLLAMA_MODEL=.*', 'OLLAMA_MODEL=%SELECTED_MODEL%' | Set-Content .env"
    
    echo ✓ .env updated
    echo.
    echo New configuration:
    findstr "LLM_PROVIDER\|OLLAMA_MODEL" .env
)
echo.

echo ============================================================
echo SETUP COMPLETE!
echo ============================================================
echo.
echo Your system is now configured to use Ollama for local inference.
echo.
echo NEXT STEPS:
echo 1. Start the system: python frontend\app.py
echo 2. Upload a defect image
echo 3. Get diagnosis with NO API costs!
echo.
echo BENEFITS:
echo ✓ NO API costs - Completely free
echo ✓ Works offline - No internet required
echo ✓ Privacy - Data never leaves your machine
echo ✓ Fast - Local inference
echo.
echo To switch back to GPT-4o:
echo 1. Edit .env
echo 2. Change: LLM_PROVIDER=openai
echo 3. Restart system
echo.
echo Documentation: OLLAMA_SETUP_GUIDE.md
echo ============================================================
echo.

pause
