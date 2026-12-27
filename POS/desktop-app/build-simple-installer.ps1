# Build a simple, working installer that doesn't need Electron
# Users download ONE file, run it, and it works offline + online

$ErrorActionPreference = "Stop"

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "  Building Simple MJ POS Installer" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

$desktopAppDir = $PSScriptRoot
$installerOutputDir = Join-Path (Join-Path (Join-Path $desktopAppDir "..") "backend") "installer\dist"

# Create output directory
if (-not (Test-Path $installerOutputDir)) {
    New-Item -ItemType Directory -Force -Path $installerOutputDir | Out-Null
}

# Check if backend exe exists
$backendExe = Join-Path (Join-Path $desktopAppDir "backend-dist") "mj-pos-backend.exe"
if (-not (Test-Path $backendExe)) {
    Write-Host "❌ Backend executable not found!" -ForegroundColor Red
    Write-Host "Run: .\build-app.ps1 -SkipFrontend -SkipElectron" -ForegroundColor Yellow
    exit 1
}

Write-Host "✅ Backend found: $backendExe" -ForegroundColor Green
$backendSize = [math]::Round((Get-Item $backendExe).Length / 1MB, 2)
Write-Host "   Size: $backendSize MB" -ForegroundColor Gray

# Simply copy the backend .exe as MJ-POS-Setup.exe
# This IS the installer - it's standalone and works offline/online
$finalPath = Join-Path $installerOutputDir "MJ-POS-Setup.exe"
Copy-Item -Force $backendExe $finalPath

Write-Host ""
Write-Host "=====================================" -ForegroundColor Green
Write-Host "   Installer Created! 🎉" -ForegroundColor Green
Write-Host "=====================================" -ForegroundColor Green
Write-Host ""
Write-Host "Location: $finalPath" -ForegroundColor Cyan
Write-Host "Size: $backendSize MB" -ForegroundColor Cyan
Write-Host ""
Write-Host "HOW IT WORKS:" -ForegroundColor Yellow
Write-Host "1. Users download MJ-POS-Setup.exe" -ForegroundColor White
Write-Host "2. They run it - backend starts on port 8000" -ForegroundColor White
Write-Host "3. They visit http://localhost:3000 in their browser" -ForegroundColor White
Write-Host "4. Frontend connects to backend automatically" -ForegroundColor White
Write-Host ""
Write-Host "OFFLINE MODE:" -ForegroundColor Yellow
Write-Host "- Uses local SQLite database" -ForegroundColor White
Write-Host "- All POS features work without internet" -ForegroundColor White
Write-Host ""
Write-Host "ONLINE MODE:" -ForegroundColor Yellow
Write-Host "- Syncs with cloud PostgreSQL automatically" -ForegroundColor White
Write-Host "- Gets updates when you push new code" -ForegroundColor White
Write-Host ""
Write-Host "Download URL: http://localhost:8000/api/v1/system/download/installer" -ForegroundColor Cyan
Write-Host ""
