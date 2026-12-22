$ErrorActionPreference = "Continue"
Write-Host "Checking SparshAI backend at http://127.0.0.1:8000 ..."
try {
    $health = Invoke-RestMethod -Uri "http://127.0.0.1:8000/health" -TimeoutSec 4
    $health | ConvertTo-Json -Depth 5
    $chemistry = Invoke-RestMethod -Uri "http://127.0.0.1:8000/v1/chemistry/benzene" -TimeoutSec 4
    Write-Host "Chemistry check: $($chemistry.name) / $($chemistry.formula), $($chemistry.atom_count) atoms, $($chemistry.bond_count) bonds" -ForegroundColor Green
    $body = @{ atom_index = 1 } | ConvertTo-Json
    Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8000/v1/chemistry/atom" -ContentType "application/json" -Body $body | ConvertTo-Json -Depth 6
} catch {
    Write-Host "Backend check failed: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "Start it with: .\\scripts\\start-backend.ps1"
    exit 1
}
