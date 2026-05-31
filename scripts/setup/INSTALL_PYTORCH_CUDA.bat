@echo off
echo ============================================================
echo INSTALL PYTORCH WITH CUDA SUPPORT
echo ============================================================
echo.
echo This will install PyTorch with CUDA 12.1 support for your
echo NVIDIA RTX 4060 GPU.
echo.
echo Current PyTorch: CPU-only version
echo Target: CUDA 12.1 version
echo.
echo This may take 5-10 minutes to download and install.
echo.
pause

cd /d "%~dp0"
call venv\Scripts\activate.bat

echo.
echo Uninstalling CPU-only PyTorch...
pip uninstall -y torch torchvision torchaudio

echo.
echo Installing PyTorch with CUDA 12.1...
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

echo.
echo Verifying CUDA installation...
python -c "import torch; print(f'CUDA Available: {torch.cuda.is_available()}'); print(f'GPU: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else \"None\"}')"

if errorlevel 1 (
    echo.
    echo ERROR: CUDA verification failed
    pause
    exit /b 1
)

echo.
echo ============================================================
echo SUCCESS! PyTorch with CUDA installed
echo ============================================================
echo.
echo Next step: Run FINETUNE_LLAMA.bat
echo.
pause
