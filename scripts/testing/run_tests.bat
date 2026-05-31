@echo off
REM Run all tests for Defect Diagnostic Engine

echo ========================================
echo Running Test Suite
echo ========================================
echo.

REM Activate virtual environment
call venv\Scripts\activate

REM Install pytest if not already installed
pip install pytest pytest-cov --quiet

echo.
echo Running tests...
echo.

REM Run tests with coverage
pytest tests/ -v --cov=backend/app --cov-report=term-missing

echo.
echo ========================================
echo Test run complete!
echo ========================================
pause
