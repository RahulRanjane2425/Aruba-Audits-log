@echo off
REM Quick run script for Aruba API Comparison Tool

REM Activate virtual environment
call venv\Scripts\Activate.bat

REM Run the comparison
python aruba_live_compare.py

REM Keep window open if there was an error
if %errorlevel% neq 0 (
    echo.
    echo Press any key to exit...
    pause >nul
)
