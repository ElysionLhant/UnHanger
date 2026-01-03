$VenvPath = Join-Path $PSScriptRoot ".venv"

if (-not (Test-Path $VenvPath)) {
    Write-Host "Virtual environment not found. Creating one..." -ForegroundColor Cyan
    python -m venv .venv
    if ($LASTEXITCODE -ne 0) {
        Write-Error "Failed to create virtual environment."
        return
    }
    Write-Host "Installing dependencies..." -ForegroundColor Cyan
    & "$VenvPath\Scripts\python.exe" -m pip install -r requirements.txt
}

Write-Host "Starting UnHanger..." -ForegroundColor Green
& "$VenvPath\Scripts\python.exe" "$PSScriptRoot\main.py"
