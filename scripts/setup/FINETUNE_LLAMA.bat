@echo off
echo ============================================================
echo LLAMA 3.1 FINE-TUNING FOR DEFECT DIAGNOSIS
echo ============================================================
echo.
echo This script will fine-tune Llama 3.1 8B using QLoRA
echo.
echo Hardware Requirements:
echo - GPU: NVIDIA RTX 4060+ (8GB+ VRAM)
echo - RAM: 16GB+ system RAM
echo - Storage: 15GB free space
echo.
echo Time Estimate: 1-2 hours
echo.
pause

cd /d "%~dp0"

echo.
echo [Step 1/5] Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment
    pause
    exit /b 1
)
echo ✓ Virtual environment activated
echo.

echo [Step 2/5] Installing fine-tuning dependencies...
echo This may take 10-15 minutes...
echo.
pip install -r requirements_finetuning.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)
echo ✓ Dependencies installed
echo.

echo [Step 3/5] Verifying CUDA...
python -c "import torch; print(f'CUDA Available: {torch.cuda.is_available()}'); print(f'GPU: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else \"None\"}')"
if errorlevel 1 (
    echo ERROR: CUDA verification failed
    pause
    exit /b 1
)
echo ✓ CUDA verified
echo.

echo [Step 4/5] Starting fine-tuning...
echo This will take 30-60 minutes for 8 examples
echo.
echo Training progress will be displayed below.
echo You can monitor detailed metrics with TensorBoard:
echo   tensorboard --logdir data\models\llama-3.1-8b-defect-lora\logs
echo.
pause

python scripts\finetune_llama.py
if errorlevel 1 (
    echo ERROR: Fine-tuning failed
    pause
    exit /b 1
)
echo ✓ Fine-tuning complete
echo.

echo [Step 5/5] Testing fine-tuned model...
echo.
python scripts\test_finetuned_model.py
if errorlevel 1 (
    echo WARNING: Testing failed (model may still be usable)
)
echo.

echo ============================================================
echo FINE-TUNING COMPLETE!
echo ============================================================
echo.
echo Next steps:
echo 1. Export to Ollama:
echo    python scripts\export_to_ollama.py
echo.
echo 2. Or use directly with Hugging Face:
echo    - Model saved at: data\models\llama-3.1-8b-defect-lora\
echo.
echo 3. Read the guide:
echo    FINETUNE_GUIDE.md
echo.
echo ============================================================
pause
