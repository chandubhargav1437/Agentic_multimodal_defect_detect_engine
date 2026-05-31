@echo off
REM ============================================================================
REM Automated Setup Script for Defect Diagnostic Engine
REM ============================================================================

echo.
echo ========================================
echo  Defect Diagnostic Engine Setup
echo ========================================
echo.

REM Check Python installation
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.10 or higher from https://www.python.org/
    pause
    exit /b 1
)

echo [1/5] Creating virtual environment...
python -m venv venv
if errorlevel 1 (
    echo [ERROR] Failed to create virtual environment
    pause
    exit /b 1
)

echo [2/5] Activating virtual environment...
call venv\Scripts\activate.bat

echo [3/5] Upgrading pip...
python -m pip install --upgrade pip --quiet

echo [4/5] Installing dependencies (this may take 2-3 minutes)...
pip install -r requirements.txt --quiet
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies
    pause
    exit /b 1
)

echo [5/5] Verifying installation...
python -c "import ultralytics, sentence_transformers, faiss, langgraph, gradio, fastapi; print('All packages installed successfully!')"
if errorlevel 1 (
    echo [ERROR] Some packages failed to install
    pause
    exit /b 1
)

echo.
echo ========================================
echo  Setup Complete!
echo ========================================
echo.
echo Next steps:
echo   1. Edit .env file and add your API key
echo   2. Run: python scripts\ingest_docs.py
echo   3. Run: python frontend\app.py
echo.
pause
