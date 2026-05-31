@echo off
echo ╔══════════════════════════════════════════════════════════════════════════════╗
echo ║                                                                              ║
echo ║                    Starting Defect Diagnostic Engine                        ║
echo ║                                                                              ║
echo ╚══════════════════════════════════════════════════════════════════════════════╝
echo.
echo Status:
echo   ✓ Bounding boxes: GREEN
echo   ✓ Diagnostic text: WHITE
echo   ✓ Fine-tuned model: READY
echo   ✓ LLM: Ollama (llama3.1:8b)
echo.
echo Starting application...
echo.

cd /d "%~dp0"

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Start backend
echo Starting backend on port 8000...
start "Backend" cmd /k "venv\Scripts\activate.bat && python -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000"

REM Wait for backend to start
timeout /t 5 /nobreak >nul

REM Start frontend
echo Starting frontend on port 7860...
start "Frontend" cmd /k "venv\Scripts\activate.bat && python frontend\app.py"

echo.
echo ╔══════════════════════════════════════════════════════════════════════════════╗
echo ║                                                                              ║
echo ║                    Application Starting...                                  ║
echo ║                                                                              ║
echo ║   Backend:  http://127.0.0.1:8000                                           ║
echo ║   Frontend: http://127.0.0.1:7860                                           ║
echo ║                                                                              ║
echo ║   Wait 10-15 seconds for full startup                                       ║
echo ║                                                                              ║
echo ╚══════════════════════════════════════════════════════════════════════════════╝
echo.
pause
