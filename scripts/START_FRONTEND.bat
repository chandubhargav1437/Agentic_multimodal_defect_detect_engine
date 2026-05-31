@echo off
echo ================================================================================
echo                        STARTING FRONTEND SERVER
echo ================================================================================
echo.

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Start frontend
echo Starting Gradio frontend on http://127.0.0.1:7860
echo.
echo Press Ctrl+C to stop the server
echo.
echo IMPORTANT: Watch for DEBUG messages when you upload an image!
echo Look for lines starting with: [DEBUG]
echo.

python frontend\app.py
