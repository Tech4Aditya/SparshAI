$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location (Join-Path $Root "backend")

if (-not (Get-Command py -ErrorAction SilentlyContinue)) {
    Write-Host "Python launcher 'py' was not found. Install Python 3.12 or 3.13 first." -ForegroundColor Red
    exit 1
}

if (-not (Test-Path ".venv")) {
    py -3.12 -m venv .venv 2>$null
    if ($LASTEXITCODE -ne 0) { py -3.13 -m venv .venv }
}

$Python = Join-Path (Get-Location) ".venv\Scripts\python.exe"
& $Python -m pip install --upgrade pip setuptools wheel
& $Python -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    Write-Host "Native install failed. On Windows ARM64, use the Docker instructions in README.md." -ForegroundColor Yellow
    exit $LASTEXITCODE
}
& $Python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
