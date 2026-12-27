# Build script for MJ POS Desktop Application
# This script builds the complete desktop app with bundled backend

param(
    [switch]$SkipFrontend,
    [switch]$SkipBackend,
    [switch]$SkipElectron
)

$ErrorActionPreference = "Stop"

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "  Building MJ POS Desktop App" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

# Get paths
$desktopAppDir = $PSScriptRoot
$frontendDir = Join-Path (Join-Path $desktopAppDir "..") "frontend"
$backendDir = Join-Path (Join-Path $desktopAppDir "..") "backend"
$frontendBuildDir = Join-Path $desktopAppDir "frontend-build"
$backendDistDir = Join-Path $desktopAppDir "backend-dist"
$installerOutputDir = Join-Path (Join-Path (Join-Path $desktopAppDir "..") "backend") "installer\dist"

# Step 1: Build Frontend (Next.js static export)
if (-not $SkipFrontend) {
    Write-Host "Step 1: Building Frontend..." -ForegroundColor Yellow
    Write-Host "Directory: $frontendDir" -ForegroundColor Gray
    
    Push-Location $frontendDir
    
    # Install dependencies if needed
    if (-not (Test-Path "node_modules")) {
        Write-Host "Installing frontend dependencies..." -ForegroundColor Gray
        npm install
    }
    
    # Build Next.js app
    Write-Host "Building Next.js production build..." -ForegroundColor Gray
    $env:NEXT_PUBLIC_API_URL = "http://127.0.0.1:8000"
    npm run build
    
    # Copy build output to desktop-app
    Write-Host "Copying build to desktop-app..." -ForegroundColor Gray
    if (Test-Path $frontendBuildDir) {
        Remove-Item -Recurse -Force $frontendBuildDir
    }
    
    # For Next.js, copy the .next/standalone or out directory
    $nextOutDir = Join-Path $frontendDir ".next"
    if (Test-Path $nextOutDir) {
        Copy-Item -Recurse -Force $nextOutDir $frontendBuildDir
        Write-Host "✅ Frontend built successfully" -ForegroundColor Green
    } else {
        Write-Host "❌ Frontend build failed - .next directory not found" -ForegroundColor Red
        Pop-Location
        exit 1
    }
    
    Pop-Location
    Write-Host ""
} else {
    Write-Host "Skipping frontend build" -ForegroundColor Gray
    Write-Host ""
}

# Step 2: Build Backend (Python executable)
if (-not $SkipBackend) {
    Write-Host "Step 2: Building Backend Executable..." -ForegroundColor Yellow
    Write-Host "Directory: $backendDir" -ForegroundColor Gray
    
    Push-Location $backendDir
    
    # Check if PyInstaller is available
    $pyinstallerAvailable = $false
    try {
        uv run pyinstaller --version | Out-Null
        $pyinstallerAvailable = $true
    } catch {
        Write-Host "PyInstaller not found. Installing..." -ForegroundColor Gray
        uv pip install pyinstaller
        $pyinstallerAvailable = $true
    }
    
    if ($pyinstallerAvailable) {
        Write-Host "Building backend executable with PyInstaller..." -ForegroundColor Gray
        
        # Create PyInstaller spec
        $specContent = @"
# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    [r'$backendDir\app\main.py'],
    pathex=[r'$backendDir'],
    binaries=[],
    datas=[
        (r'$backendDir\app', 'app'),
        (r'$backendDir\alembic', 'alembic'),
        (r'$backendDir\alembic.ini', '.'),
    ],
    hiddenimports=[
        'uvicorn.logging',
        'uvicorn.loops',
        'uvicorn.loops.auto',
        'uvicorn.protocols',
        'uvicorn.protocols.http',
        'uvicorn.protocols.http.auto',
        'uvicorn.protocols.websockets',
        'uvicorn.protocols.websockets.auto',
        'uvicorn.lifespan',
        'uvicorn.lifespan.on',
        'sqlalchemy.sql.default_comparator',
        'passlib.handlers.bcrypt',
        'psycopg',
        'asyncpg',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='mj-pos-backend',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
"@
        
        $specPath = Join-Path $backendDir "mj-pos-backend.spec"
        Set-Content -Path $specPath -Value $specContent
        
        # Build with PyInstaller
        uv run pyinstaller --clean --noconfirm $specPath
        
        # Copy to desktop-app directory
        if (Test-Path $backendDistDir) {
            Remove-Item -Recurse -Force $backendDistDir
        }
        New-Item -ItemType Directory -Force -Path $backendDistDir | Out-Null
        
        $exePath = Join-Path (Join-Path $backendDir "dist") "mj-pos-backend.exe"
        if (Test-Path $exePath) {
            Copy-Item -Force $exePath $backendDistDir
            Write-Host "✅ Backend executable built successfully" -ForegroundColor Green
        } else {
            Write-Host "❌ Backend build failed - executable not found" -ForegroundColor Red
            Pop-Location
            exit 1
        }
    } else {
        Write-Host "⚠️  PyInstaller not available. Skipping backend build." -ForegroundColor Yellow
        Write-Host "    The desktop app will run in development mode." -ForegroundColor Yellow
    }
    
    Pop-Location
    Write-Host ""
} else {
    Write-Host "Skipping backend build" -ForegroundColor Gray
    Write-Host ""
}

# Step 3: Install Electron dependencies and build installer
if (-not $SkipElectron) {
    Write-Host "Step 3: Building Electron Installer..." -ForegroundColor Yellow
    Write-Host "Directory: $desktopAppDir" -ForegroundColor Gray
    
    Push-Location $desktopAppDir
    
    # Install Electron dependencies
    if (-not (Test-Path "node_modules")) {
        Write-Host "Installing Electron dependencies..." -ForegroundColor Gray
        npm install
    }
    
    # Create build directory and icon if not exists
    $buildDir = Join-Path $desktopAppDir "build"
    if (-not (Test-Path $buildDir)) {
        New-Item -ItemType Directory -Force -Path $buildDir | Out-Null
    }
    
    # Build the installer
    Write-Host "Building Windows installer..." -ForegroundColor Gray
    npm run build:win
    
    # Copy installer to backend/installer/dist for download endpoint
    $installerPath = Join-Path (Join-Path $desktopAppDir "dist") "MJ POS Setup*.exe"
    $installerFiles = Get-ChildItem $installerPath -ErrorAction SilentlyContinue
    
    if ($installerFiles) {
        if (-not (Test-Path $installerOutputDir)) {
            New-Item -ItemType Directory -Force -Path $installerOutputDir | Out-Null
        }
        
        foreach ($file in $installerFiles) {
            Copy-Item -Force $file.FullName (Join-Path $installerOutputDir "MJ-POS-Setup.exe")
            Write-Host "✅ Installer copied to: $installerOutputDir\MJ-POS-Setup.exe" -ForegroundColor Green
        }
    } else {
        Write-Host "⚠️  Installer not found in dist folder" -ForegroundColor Yellow
    }
    
    Pop-Location
    Write-Host ""
} else {
    Write-Host "Skipping Electron build" -ForegroundColor Gray
    Write-Host ""
}

Write-Host "=====================================" -ForegroundColor Green
Write-Host "   Build Complete! 🎉" -ForegroundColor Green
Write-Host "=====================================" -ForegroundColor Green
Write-Host ""
Write-Host "Installer location:" -ForegroundColor White
Write-Host "  $desktopAppDir\dist\" -ForegroundColor Cyan
Write-Host ""
Write-Host "To test in development mode:" -ForegroundColor White
Write-Host "  cd desktop-app" -ForegroundColor Cyan
Write-Host "  npm start" -ForegroundColor Cyan
Write-Host ""
