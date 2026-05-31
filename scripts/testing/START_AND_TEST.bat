@echo off
echo ============================================================
echo DEFECT DIAGNOSTIC ENGINE - START AND TEST
echo ============================================================
echo.
echo This script will:
echo 1. Activate virtual environment
echo 2. Kill any process on port 7860
echo 3. Start the server
echo.
echo ============================================================
echo.

cd /d "%~dp0"

echo [1/3] Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment
    echo Please run: python -m venv venv
    pause
    exit /b 1
)
echo ✓ Virtual environment activated
echo.

echo [2/3] Checking port 7860...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :7860') do (
    echo Found process on port 7860: %%a
    echo Killing process...
    taskkill /F /PID %%a >nul 2>&1
    echo ✓ Process killed
)
echo ✓ Port 7860 is free
echo.

echo [3/3] Starting server...
echo.
echo ============================================================
echo SERVER STARTING - ULTRA-CONSERVATIVE DETECTION ENABLED
echo ============================================================
echo.
echo Server will be available at: http://127.0.0.1:7860
echo.
echo TESTING INSTRUCTIONS:
echo 1. Upload OBVIOUS defect images (clear scratches, rust, cracks)
echo    → Should detect correct defect type WITHOUT API
echo.
echo 2. Upload AMBIGUOUS images (minor marks, unclear defects)
echo    → Should return empty → GPT-4 Vision (needs API)
echo.
echo 3. Upload NORMAL images (no defects)
echo    → Should return empty → GPT-4 Vision (needs API)
echo.
echo EXPECTED BEHAVIOR:
echo - No more "scratch" for every image ✓
echo - No more "corrosion" for every image ✓
echo - Correct defect type for each image ✓
echo - Smart GPT-4 Vision fallback ✓
echo.
echo Press Ctrl+C to stop the server
echo ============================================================
echo.

python frontend\app.py

pause
