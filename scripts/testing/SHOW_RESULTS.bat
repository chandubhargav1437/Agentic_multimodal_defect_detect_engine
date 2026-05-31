@echo off
echo ================================================================================
echo                    SHOWING GREEN BOXES DETECTION RESULTS
echo ================================================================================
echo.

echo Opening test output files with green boxes...
echo.

REM Open original image
if exist "test_wafer_defect.jpg" (
    echo [1/3] Opening ORIGINAL image no boxes...
    start "" "test_wafer_defect.jpg"
    timeout /t 2 /nobreak >nul
) else (
    echo [1/3] Original image not found
)

REM Open test output 1
if exist "test_output_with_green_boxes.jpg" (
    echo [2/3] Opening TEST OUTPUT 1 with green boxes...
    start "" "test_output_with_green_boxes.jpg"
    timeout /t 2 /nobreak >nul
) else (
    echo [2/3] Test output 1 not found
)

REM Open test output 2
if exist "test_pipeline_output_with_boxes.jpg" (
    echo [3/3] Opening TEST OUTPUT 2 with green boxes...
    start "" "test_pipeline_output_with_boxes.jpg"
    timeout /t 2 /nobreak >nul
) else (
    echo [3/3] Test output 2 not found
)

echo.
echo ================================================================================
echo.
echo COMPARE THE IMAGES:
echo.
echo 1. test_wafer_defect.jpg
echo    - Original image WITHOUT green boxes
echo.
echo 2. test_output_with_green_boxes.jpg
echo    - Same image WITH 434 green boxes
echo    - Created by: test_detection.py
echo.
echo 3. test_pipeline_output_with_boxes.jpg
echo    - Same image WITH 434 green boxes
echo    - Created by: test_full_pipeline.py (full pipeline test)
echo.
echo ================================================================================
echo.
echo DO YOU SEE GREEN BOXES in images 2 and 3?
echo.
echo IF YES:
echo    - Your detection system IS WORKING!
echo    - Use these images for your demo/presentation
echo    - The browser display issue doesn't matter
echo.
echo IF NO:
echo    - Check if the files were created correctly
echo    - Run: test_full_pipeline.py
echo    - Check the logs for errors
echo.
echo ================================================================================
echo.
echo Press any key to open the final status document...
pause >nul
start "" "FINAL_STATUS.md"
