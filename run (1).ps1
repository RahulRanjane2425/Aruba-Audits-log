# Quick run script for Aruba API Comparison Tool (PowerShell)

Write-Host ""
Write-Host "Starting Aruba API Comparison Tool..." -ForegroundColor Cyan
Write-Host ""

# Activate virtual environment
& ".\venv\Scripts\Activate.ps1"

# Run the comparison
python aruba_live_compare.py

if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "Process exited with code: $LASTEXITCODE" -ForegroundColor Yellow
}

Write-Host ""
