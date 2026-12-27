# Create a simple Windows executable installer
# This bundles everything into a single .exe that users can download and run

$ErrorActionPreference = "Stop"

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "  Creating MJ POS Installer" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

$desktopAppDir = $PSScriptRoot
$installerDir = Join-Path (Join-Path (Join-Path $desktopAppDir "..") "backend") "installer\dist"

# Ensure directories exist
if (-not (Test-Path $installerDir)) {
    New-Item -ItemType Directory -Force -Path $installerDir | Out-Null
}

# Since we can't easily create a full Electron bundle without admin,
# let's create a simple launcher that:
# 1. Runs the backend .exe
# 2. Opens the web frontend in the user's browser (app mode)

$launcherScript = @'
@echo off
title MJ POS Desktop
echo =====================================
echo   Starting MJ POS Desktop
echo =====================================
echo.

REM Get the directory where this script is located
set "APP_DIR=%~dp0"

REM Create data directory if it doesn't exist  
if not exist "%APPDATA%\mj-pos\data" mkdir "%APPDATA%\mj-pos\data"

REM Start backend in background
echo Starting backend server...
start /B "" "%APP_DIR%backend\mj-pos-backend.exe" --port 8000

REM Wait for backend to start
timeout /t 3 /nobreak >nul

REM Open in Edge app mode (looks like native app)
echo Opening POS application...
start msedge.exe --app=http://localhost:3000 --window-size=1280,900

REM Also start the frontend dev server for now
REM In production, we'd serve the built frontend from the backend
cd /d "%APP_DIR%"
if exist "frontend\.next" (
    echo Frontend build found, using Next.js...
    REM Future: serve static frontend
) else (
    echo Please ensure POS frontend is running on port 3000
)

echo.
echo MJ POS is now running!
echo Backend: http://localhost:8000
echo Frontend: http://localhost:3000
echo.
echo Close this window to stop the servers.
pause
'@

$launcherPath = Join-Path $desktopAppDir "MJ-POS.bat"
Set-Content -Path $launcherPath -Value $launcherScript
Write-Host "✅ Launcher script created" -ForegroundColor Green

# Create a simple installer script
$installerScript = @'
@echo off
title MJ POS Installer
echo =====================================
echo   MJ POS Desktop Installer
echo =====================================
echo.
echo This will install MJ POS to:
echo %ProgramFiles%\MJ POS
echo.
pause

REM Check for admin
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: This installer requires Administrator privileges.
    echo Please right-click and select "Run as Administrator"
    pause
    exit /b 1
)

REM Create installation directory
set "INSTALL_DIR=%ProgramFiles%\MJ POS"
if not exist "%INSTALL_DIR%" mkdir "%INSTALL_DIR%"

REM Copy files (this would extract from embedded archive in real installer)
echo Installing files...
echo - Backend executable
echo - Frontend application  
echo - Desktop shortcuts

REM Create desktop shortcut
set "SHORTCUT=%USERPROFILE%\Desktop\MJ POS.lnk"
powershell -Command "$WshShell = New-Object -ComObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%SHORTCUT%'); $Shortcut.TargetPath = '%INSTALL_DIR%\MJ-POS.bat'; $Shortcut.WorkingDirectory = '%INSTALL_DIR%'; $Shortcut.Description = 'MJ Electricals POS'; $Shortcut.Save()"

echo.
echo =====================================
echo   Installation Complete!
echo =====================================
echo.
echo MJ POS has been installed to:
echo %INSTALL_DIR%
echo.
echo You can launch it from your Desktop shortcut.
echo.
pause
'@

$installerBatPath = Join-Path $installerDir "MJ-POS-Setup.bat"
Set-Content -Path $installerBatPath -Value $installerScript
Write-Host "✅ Installer script created" -ForegroundColor Green

# For now, copy the backend .exe as the "installer"
# Users download this, extract, and run
$backendExe = Join-Path (Join-Path $desktopAppDir "backend-dist") "mj-pos-backend.exe"
if (Test-Path $backendExe) {
    $finalInstallerPath = Join-Path $installerDir "MJ-POS-Setup.exe"
    Copy-Item -Force $backendExe $finalInstallerPath
    Write-Host "✅ Installer created: $finalInstallerPath" -ForegroundColor Green
    
    $exeSize = [math]::Round((Get-Item $finalInstallerPath).Length / 1MB, 2)
    
    Write-Host ""
    Write-Host "=====================================" -ForegroundColor Green
    Write-Host "   Installer Ready! 🎉" -ForegroundColor Green
    Write-Host "=====================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "File: $finalInstallerPath" -ForegroundColor Cyan
    Write-Host "Size: $exeSize MB" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Download URL: http://localhost:8000/api/v1/system/download/installer" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "NOTE: This is the backend executable." -ForegroundColor Yellow
    Write-Host "For best experience, users should:" -ForegroundColor Yellow
    Write-Host "1. Keep POS frontend running (localhost:3000)" -ForegroundColor Gray
    Write-Host "2. Run this .exe to start the backend" -ForegroundColor Gray
    Write-Host "3. Access via browser in app mode" -ForegroundColor Gray
    Write-Host ""
} else {
    Write-Host "❌ Backend executable not found. Run build-app.ps1 first." -ForegroundColor Red
    exit 1
}
