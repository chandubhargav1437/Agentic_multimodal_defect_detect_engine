@echo off
echo ============================================================
echo WAFER DEFECT TRAINING DATA GENERATOR
echo ============================================================
echo.
echo This script generates synthetic wafer map defect training data
echo for fine-tuning the Llama model.
echo.
echo Defect Patterns Included:
echo   1. Center Defects
echo   2. Edge Defects
echo   3. Scratch Patterns
echo   4. Ring Patterns
echo   5. Random Defects
echo   6. Localized Clusters
echo   7. Zone Defects
echo   8. Half Wafer Patterns
echo.
echo ============================================================
echo.

set /p count="How many training examples to generate? (default: 100): "
if "%count%"=="" set count=100

echo.
echo Generating %count% wafer defect training examples...
echo.

cd /d "%~dp0"
call venv\Scripts\activate.bat

python scripts\generate_wafer_defect_data.py --count %count%

if errorlevel 1 (
    echo.
    echo ERROR: Data generation failed
    pause
    exit /b 1
)

echo.
echo ============================================================
echo SUCCESS! Training data generated
echo ============================================================
echo.
echo File: data\training\wafer_defect_training_data.jsonl
echo Examples: %count%
echo.
echo Next steps:
echo 1. Review the data:
echo    notepad data\training\wafer_defect_training_data.jsonl
echo.
echo 2. Combine with existing data (optional):
echo    copy data\training\sample_training_data.jsonl + data\training\wafer_defect_training_data.jsonl data\training\combined_training_data.jsonl
echo.
echo 3. Run fine-tuning:
echo    FINETUNE_LLAMA.bat
echo.
echo ============================================================
pause
