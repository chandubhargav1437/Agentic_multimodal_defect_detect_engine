@echo off
echo ============================================================
echo QUICK INSTALL - Defect Diagnostic Engine
echo ============================================================
echo.
echo This will install all required packages in one go.
echo Estimated time: 5-10 minutes
echo.
pause

call venv\Scripts\activate.bat

echo.
echo [Step 1/3] Installing from requirements.txt...
echo This may take several minutes. Please wait...
echo.

pip install -r requirements.txt --quiet --no-warn-script-location

echo.
echo [Step 2/3] Verifying installation...
python -c "import ultralytics; import cv2; import faiss; import langchain; import gradio; print('✓ All packages installed successfully!')"

echo.
echo [Step 3/3] Setup complete!
echo.
echo ============================================================
echo NEXT STEPS:
echo ============================================================
echo 1. Build FAISS index:
echo    python scripts\ingest_docs.py
echo.
echo 2. Verify setup:
echo    python scripts\verify_setup.py
echo.
echo 3. Launch application:
echo    python frontend\app.py
echo.
echo Or simply run: launch.bat
echo ============================================================
pause
