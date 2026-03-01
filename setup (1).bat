@echo off
REM Setup script for Aruba API Comparison Project
REM Run this script to automatically set up the environment

echo.
echo ======================================================================
echo ARUBA API COMPARISON TOOL - SETUP
echo ======================================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/
    pause
    exit /b 1
)

echo [1/3] Creating virtual environment...
if not exist venv (
    python -m venv venv
    if %errorlevel% neq 0 (
        echo ERROR: Failed to create virtual environment
        pause
        exit /b 1
    )
) else (
    echo Virtual environment already exists, skipping creation.
)

echo [2/3] Activating virtual environment and installing dependencies...
call venv\Scripts\Activate.ps1
if %errorlevel% neq 0 (
    REM Try the batch version instead
    call venv\Scripts\Activate.bat
)

pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo [3/3] Installing Playwright browsers...
playwright install chromium
if %errorlevel% neq 0 (
    echo WARNING: Playwright installation may have failed
    echo You may need to run: playwright install chromium
)

echo.
echo ======================================================================
echo SETUP COMPLETE!
echo ======================================================================
echo.
echo To run the comparison, execute:
echo   python aruba_live_compare.py
echo.
echo If you're using PowerShell, first activate the virtual environment:
echo   .\venv\Scripts\Activate.ps1
echo.
pause
