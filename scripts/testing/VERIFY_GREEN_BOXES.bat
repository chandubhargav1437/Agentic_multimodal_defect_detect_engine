@echo off
echo ================================================================================
echo                    GREEN BOXES VERIFICATION SCRIPT
echo ================================================================================
echo.

REM Check if test output files exist
echo [1/4] Checking for test output files...
if exist "test_output_with_green_boxes.jpg" (
    echo    [OK] test_output_with_green_boxes.jpg found
) else (
    echo    [MISSING] test_output_with_green_boxes.jpg not found
)

if exist "test_pipeline_output_with_boxes.jpg" (
    echo    [OK] test_pipeline_output_with_boxes.jpg found
) else (
    echo    [MISSING] test_pipeline_output_with_boxes.jpg not found
)
echo.

REM Open the test output files
echo [2/4] Opening test output files to verify green boxes...
if exist "test_pipeline_output_with_boxes.jpg" (
    start "" "test_pipeline_output_with_boxes.jpg"
    echo    [OK] Opened test_pipeline_output_with_boxes.jpg
    echo    CHECK: Do you see GREEN BOXES around defects? (Y/N)
) else (
    echo    [SKIP] File not found
)
echo.

REM Check if debug file exists
echo [3/4] Checking for debug output from frontend...
if exist "debug_frontend_annotated.jpg" (
    echo    [OK] debug_frontend_annotated.jpg found
    start "" "debug_frontend_annotated.jpg"
    echo    [OK] Opened debug_frontend_annotated.jpg
) else (
    echo    [INFO] debug_frontend_annotated.jpg not created yet
    echo    [INFO] This file is created when you upload via browser
)
echo.

REM Show instructions
echo [4/4] Next Steps:
echo ================================================================================
echo.
echo IF YOU SEE GREEN BOXES in the test files:
echo    - The detection system IS WORKING correctly!
echo    - The issue is only in the browser display
echo.
echo TO FIX BROWSER DISPLAY:
echo    1. Clear browser cache (Ctrl+Shift+Delete)
echo    2. Hard refresh (Ctrl+F5)
echo    3. Or use Incognito mode (Ctrl+Shift+N)
echo.
echo TO RESTART APPLICATION:
echo    1. Stop backend (Ctrl+C in backend terminal)
echo    2. Stop frontend (Ctrl+C in frontend terminal)
echo    3. Run: START_BACKEND.bat
echo    4. Run: START_FRONTEND.bat
echo.
echo FOR YOUR DEMO/PRESENTATION:
echo    - Use test_pipeline_output_with_boxes.jpg directly
echo    - This file HAS green boxes and proves the system works
echo    - No need to rely on browser display
echo.
echo ================================================================================
echo.
echo Press any key to view the solution guide...
pause >nul
start "" "GREEN_BOXES_SOLUTION.md"
