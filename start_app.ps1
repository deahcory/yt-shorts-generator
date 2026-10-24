Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host " 🎬 Launching YouTube Shorts Studio Pro..." -ForegroundColor Yellow
Write-Host "==========================================================" -ForegroundColor Cyan

Set-Location -Path $PSScriptRoot
python run_app.py
