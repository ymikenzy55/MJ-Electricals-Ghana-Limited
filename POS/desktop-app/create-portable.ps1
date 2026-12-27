# Create a portable ZIP distribution of MJ POS Desktop
# This bypasses the NSIS installer build which requires symlink permissions

$ErrorActionPreference = "Stop"

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "  Creating Portable MJ POS Package" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

$desktopAppDir = $PSScriptRoot
$portableDir = Join-Path $desktopAppDir "portable"
$distDir = Join-Path (Join-Path $desktopAppDir "..") "backend\installer\dist"

# Clean portable directory
if (Test-Path $portableDir) {
    Remove-Item -Recurse -Force $portableDir
}
New-Item -ItemType Directory -Force -Path $portableDir | Out-Null

# Copy Electron files
Write-Host "Copying application files..." -ForegroundColor Yellow

# Copy main Electron files
Copy-Item -Path (Join-Path $desktopAppDir "main.js") -Destination $portableDir
Copy-Item -Path (Join-Path $desktopAppDir "preload.js") -Destination $portableDir
Copy-Item -Path (Join-Path $desktopAppDir "package.json") -Destination $portableDir

# Copy frontend build
$frontendBuildDir = Join-Path $desktopAppDir "frontend-build"
if (Test-Path $frontendBuildDir) {
    Copy-Item -Recurse -Path $frontendBuildDir -Destination (Join-Path $portableDir "frontend-build")
    Write-Host "✅ Frontend copied" -ForegroundColor Green
} else {
    Write-Host "⚠️  Frontend build not found. Run build-app.ps1 first." -ForegroundColor Yellow
}

# Copy backend executable
$backendDistDir = Join-Path $desktopAppDir "backend-dist"
if (Test-Path $backendDistDir) {
    Copy-Item -Recurse -Path $backendDistDir -Destination (Join-Path $portableDir "backend-dist")
    Write-Host "✅ Backend copied" -ForegroundColor Green
} else {
    Write-Host "⚠️  Backend executable not found. Run build-app.ps1 first." -ForegroundColor Yellow
}

# Install node_modules for portable version
Write-Host "Installing production dependencies..." -ForegroundColor Yellow
Push-Location $portableDir
npm install --production --omit=dev
Pop-Location
Write-Host "✅ Dependencies installed" -ForegroundColor Green

# Create launcher script
$launcherScript = @'
@echo off
echo Starting MJ POS Desktop...
start "" node_modules\.bin\electron.cmd .
'@

Set-Content -Path (Join-Path $portableDir "MJ-POS.bat") -Value $launcherScript
Write-Host "✅ Launcher created" -ForegroundColor Green

# Create README
$readme = @'
# MJ POS Desktop - Portable Version

## Installation

1. Extract this ZIP to any location (e.g., C:\MJ-POS)
2. Double-click `MJ-POS.bat` to launch the application

## Requirements

- Windows 10/11
- No additional software needed - everything is included

## First Run

The first time you run the app, it may take a few seconds to start.
The application will:
- Start the backend server
- Start the frontend interface
- Open in a desktop window

## Data Location

Your local database will be stored in:
`%APPDATA%\mj-pos\data\`

## Support

For issues or questions, contact MJ Electricals Ghana Limited support.
'@

Set-Content -Path (Join-Path $portableDir "README.txt") -Value $readme
Write-Host "✅ README created" -ForegroundColor Green

# Create ZIP archive
Write-Host "Creating ZIP archive..." -ForegroundColor Yellow
$zipPath = Join-Path $desktopAppDir "MJ-POS-Portable.zip"
if (Test-Path $zipPath) {
    Remove-Item -Force $zipPath
}

Compress-Archive -Path (Join-Path $portableDir "*") -DestinationPath $zipPath -CompressionLevel Optimal
Write-Host "✅ ZIP created: $zipPath" -ForegroundColor Green

# Copy to installer dist for download
if (-not (Test-Path $distDir)) {
    New-Item -ItemType Directory -Force -Path $distDir | Out-Null
}
Copy-Item -Force $zipPath (Join-Path $distDir "MJ-POS-Setup.exe")
Write-Host "✅ Copied to download location" -ForegroundColor Green

$zipSize = [math]::Round((Get-Item $zipPath).Length / 1MB, 2)

Write-Host ""
Write-Host "=====================================" -ForegroundColor Green
Write-Host "   Portable Package Created! 🎉" -ForegroundColor Green
Write-Host "=====================================" -ForegroundColor Green
Write-Host ""
Write-Host "Package: $zipPath" -ForegroundColor Cyan
Write-Host "Size: $zipSize MB" -ForegroundColor Cyan
Write-Host ""
Write-Host "Users can:" -ForegroundColor White
Write-Host "1. Download from: http://localhost:8000/api/v1/system/download/installer" -ForegroundColor Gray
Write-Host "2. Extract the ZIP" -ForegroundColor Gray
Write-Host "3. Run MJ-POS.bat" -ForegroundColor Gray
Write-Host ""
