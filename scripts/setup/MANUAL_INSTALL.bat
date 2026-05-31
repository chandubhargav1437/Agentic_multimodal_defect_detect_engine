@echo off
echo ============================================================
echo MANUAL INSTALLATION - Defect Diagnostic Engine
echo ============================================================
echo.
echo This will install packages one by one so you can see progress.
echo You can stop and resume at any time.
echo.
pause

call venv\Scripts\activate.bat

echo.
echo ============================================================
echo [1/5] Installing Vision Libraries
echo ============================================================
echo.
echo Installing Ultralytics (YOLOv8)...
pip install ultralytics
echo.
echo Installing OpenCV...
pip install opencv-python-headless
echo.
echo ✓ Vision libraries installed!
pause

echo.
echo ============================================================
echo [2/5] Installing RAG Libraries
echo ============================================================
echo.
echo Installing Sentence Transformers (this may take 5-10 minutes)...
pip install sentence-transformers
echo.
echo Installing FAISS...
pip install faiss-cpu
echo.
echo ✓ RAG libraries installed!
pause

echo.
echo ============================================================
echo [3/5] Installing LangChain & Agent
echo ============================================================
echo.
echo Installing LangChain...
pip install langchain langchain-community langchain-openai
echo.
echo Installing LangGraph...
pip install langgraph
echo.
echo ✓ Agent libraries installed!
pause

echo.
echo ============================================================
echo [4/5] Installing API & UI
echo ============================================================
echo.
echo Installing FastAPI...
pip install fastapi uvicorn
echo.
echo Installing Gradio...
pip install gradio
echo.
echo ✓ API & UI libraries installed!
pause

echo.
echo ============================================================
echo [5/5] Installing LLM SDKs
echo ============================================================
echo.
echo Installing OpenAI SDK...
pip install openai
echo.
echo Installing Anthropic SDK...
pip install anthropic
echo.
echo Installing Google Generative AI SDK...
pip install google-generativeai
echo.
echo ✓ LLM SDKs installed!
pause

echo.
echo ============================================================
echo INSTALLATION COMPLETE!
echo ============================================================
echo.
echo Verifying installation...
python check_status.py
echo.
echo ============================================================
echo NEXT STEPS:
echo ============================================================
echo.
echo 1. Build FAISS index:
echo    python scripts\ingest_docs.py
echo.
echo 2. Verify setup:
echo    python scripts\verify_setup.py
echo.
echo 3. Launch application:
echo    python frontend\app.py
echo.
echo Or run: launch.bat
echo.
echo ============================================================
pause
