@echo off
echo ============================================================
echo Installing Remaining Packages for Defect Diagnostic Engine
echo ============================================================
echo.

REM Activate virtual environment
call venv\Scripts\activate.bat

echo [1/4] Installing Vision Libraries...
pip install ultralytics opencv-python-headless --no-cache-dir
echo.

echo [2/4] Installing RAG Libraries...
pip install sentence-transformers faiss-cpu --no-cache-dir
echo.

echo [3/4] Installing LangChain & Agent...
pip install langchain langchain-community langchain-openai langgraph --no-cache-dir
echo.

echo [4/4] Installing API & UI...
pip install fastapi uvicorn gradio openai anthropic google-generativeai --no-cache-dir
echo.

echo ============================================================
echo Installation Complete!
echo ============================================================
echo.
echo Next steps:
echo 1. Run: python scripts\ingest_docs.py
echo 2. Run: python scripts\verify_setup.py
echo 3. Launch: python frontend\app.py
echo.
pause
