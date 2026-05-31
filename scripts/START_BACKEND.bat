@echo off
echo ================================================================================
echo                         STARTING BACKEND SERVER
echo ================================================================================
echo.

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Start backend
echo Starting FastAPI backend on http://127.0.0.1:8000
echo.
echo Press Ctrl+C to stop the server
echo.

cd backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
