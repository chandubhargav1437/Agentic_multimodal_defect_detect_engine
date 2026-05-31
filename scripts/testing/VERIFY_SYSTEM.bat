@echo off
REM ============================================================================
REM System Verification Script
REM Checks that all components are ready for demo
REM ============================================================================

echo.
echo ========================================
echo   DEFECT DIAGNOSTIC ENGINE
echo   System Verification
echo ========================================
echo.

REM Check Python version
echo [1/8] Checking Python version...
python --version
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Python not found!
    pause
    exit /b 1
)
echo OK
echo.

REM Check virtual environment
echo [2/8] Checking virtual environment...
if exist "venv\Scripts\activate.bat" (
    echo OK - Virtual environment found
) else (
    echo WARNING: Virtual environment not found
    echo Run: python -m venv venv
)
echo.

REM Check .env file
echo [3/8] Checking .env configuration...
if exist ".env" (
    echo OK - .env file found
    findstr /C:"OPENAI_API_KEY" .env >nul
    if %ERRORLEVEL% EQU 0 (
        echo OK - OPENAI_API_KEY configured
    ) else (
        echo WARNING: OPENAI_API_KEY not found in .env
    )
) else (
    echo ERROR: .env file not found!
    echo Copy .env.example to .env and add your API key
)
echo.

REM Check YOLOv8 model
echo [4/8] Checking YOLOv8 model...
if exist "yolov8n.pt" (
    echo OK - YOLOv8 model found (yolov8n.pt)
) else (
    echo WARNING: YOLOv8 model not found
    echo It will be auto-downloaded on first run
)
echo.

REM Check FAISS index
echo [5/8] Checking FAISS index...
if exist "data\faiss_index\index.faiss" (
    echo OK - FAISS index found
) else (
    echo WARNING: FAISS index not found
    echo Run: python scripts\ingest_docs.py
)
echo.

REM Check knowledge base
echo [6/8] Checking knowledge base...
if exist "data\knowledge_base\defect_knowledge.json" (
    echo OK - Knowledge base found
) else (
    echo ERROR: Knowledge base not found!
)
echo.

REM Check key Python files
echo [7/8] Checking key Python files...
set FILES_OK=1
if not exist "backend\app\agents\nodes.py" set FILES_OK=0
if not exist "backend\app\vision\detector.py" set FILES_OK=0
if not exist "backend\app\rag\retriever.py" set FILES_OK=0
if not exist "frontend\app.py" set FILES_OK=0

if %FILES_OK% EQU 1 (
    echo OK - All key files present
) else (
    echo ERROR: Some key files are missing!
)
echo.

REM Check documentation
echo [8/8] Checking documentation...
set DOCS_OK=1
if not exist "DEMO_GUIDE.md" set DOCS_OK=0
if not exist "INTERVIEW_QUICK_REFERENCE.md" set DOCS_OK=0
if not exist "REQUIREMENTS_COMPARISON.md" set DOCS_OK=0
if not exist "SYSTEM_ARCHITECTURE.md" set DOCS_OK=0

if %DOCS_OK% EQU 1 (
    echo OK - All documentation present
) else (
    echo WARNING: Some documentation files missing
)
echo.

REM Summary
echo ========================================
echo   VERIFICATION COMPLETE
echo ========================================
echo.
echo Next steps:
echo 1. Activate virtual environment: venv\Scripts\activate
echo 2. Install dependencies: pip install -r requirements.txt
echo 3. Build FAISS index: python scripts\ingest_docs.py
echo 4. Start application: python frontend\app.py
echo 5. Open browser: http://127.0.0.1:7860
echo.
echo For demo preparation, read:
echo - DEMO_GUIDE.md
echo - INTERVIEW_QUICK_REFERENCE.md
echo.

pause
