# Setup script for Aruba API Comparison Project (PowerShell)
# Run: .\setup.ps1

Write-Host ""
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "ARUBA API COMPARISON TOOL - SETUP" -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host ""

# Check if Python is installed
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "ERROR: Python is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Please install Python 3.8+ from https://www.python.org/" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host ""
Write-Host "[1/3] Creating virtual environment..." -ForegroundColor Yellow

if (-not (Test-Path "venv")) {
    python -m venv venv
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: Failed to create virtual environment" -ForegroundColor Red
        Read-Host "Press Enter to exit"
        exit 1
    }
    Write-Host "✓ Virtual environment created" -ForegroundColor Green
} else {
    Write-Host "✓ Virtual environment already exists" -ForegroundColor Green
}

Write-Host ""
Write-Host "[2/3] Activating virtual environment and installing dependencies..." -ForegroundColor Yellow

& ".\venv\Scripts\Activate.ps1"

pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Failed to install dependencies" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Host "✓ Dependencies installed" -ForegroundColor Green

Write-Host ""
Write-Host "[3/3] Installing Playwright browsers..." -ForegroundColor Yellow

playwright install chromium
if ($LASTEXITCODE -ne 0) {
    Write-Host "WARNING: Playwright installation may have issues" -ForegroundColor Yellow
    Write-Host "Try running: playwright install chromium" -ForegroundColor Yellow
}
Write-Host "✓ Playwright browsers installed" -ForegroundColor Green

Write-Host ""
Write-Host "======================================================================" -ForegroundColor Green
Write-Host "SETUP COMPLETE!" -ForegroundColor Green
Write-Host "======================================================================" -ForegroundColor Green
Write-Host ""
Write-Host "To run the comparison, execute:" -ForegroundColor Cyan
Write-Host "  python aruba_live_compare.py" -ForegroundColor White
Write-Host ""
Write-Host "Your virtual environment is now active." -ForegroundColor Green
Write-Host ""
Read-Host "Press Enter to exit"
