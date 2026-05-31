@echo off
echo ============================================================
echo Defect Diagnostic Engine - Quick Launch
echo ============================================================
echo.

REM Activate virtual environment
call venv\Scripts\activate.bat

echo Checking setup...
python check_status.py
echo.

echo ============================================================
echo Choose an option:
echo ============================================================
echo 1. Build FAISS Index (first time setup)
echo 2. Verify Setup
echo 3. Launch Gradio UI
echo 4. Launch FastAPI Backend
echo 5. Exit
echo.

set /p choice="Enter your choice (1-5): "

if "%choice%"=="1" (
    echo.
    echo Building FAISS index...
    python scripts\ingest_docs.py
    pause
    goto menu
)

if "%choice%"=="2" (
    echo.
    echo Verifying setup...
    python scripts\verify_setup.py
    pause
    goto menu
)

if "%choice%"=="3" (
    echo.
    echo Launching Gradio UI...
    echo Open http://localhost:7860 in your browser
    echo.
    python frontend\app.py
    pause
)

if "%choice%"=="4" (
    echo.
    echo Launching FastAPI Backend...
    echo API docs at http://localhost:8000/docs
    echo.
    python backend\app\main.py
    pause
)

if "%choice%"=="5" (
    exit
)

:menu
goto :eof
