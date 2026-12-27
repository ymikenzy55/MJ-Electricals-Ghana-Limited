# MJ POS Desktop Application

This is the Electron-based desktop application for MJ Electricals Point of Sale system. It bundles both the frontend and backend into a single installable Windows application.

## Features

- **Offline-first**: Works without internet connection
- **Auto-sync**: Syncs with cloud when internet is available
- **Native performance**: Runs as a desktop application
- **Self-contained**: Includes both frontend and backend
- **Auto-updates**: Check for and install updates automatically

## Development

### Prerequisites

- Node.js 18+ 
- Python 3.11+ with uv
- Both POS frontend and backend must be set up

### Run in Development Mode

```bash
cd desktop-app
npm install
npm start
```

This will:
1. Start the backend server (using uv from ../backend)
2. Start the Next.js dev server (from ../frontend)
3. Open an Electron window

## Building the Installer

### Quick Build (All Steps)

```powershell
.\build-app.ps1
```

### Build Individual Components

```powershell
# Build only frontend
.\build-app.ps1 -SkipBackend -SkipElectron

# Build only backend
.\build-app.ps1 -SkipFrontend -SkipElectron

# Build only Electron installer (requires frontend/backend already built)
.\build-app.ps1 -SkipFrontend -SkipBackend
```

## Build Output

The installer will be created in:
- `desktop-app/dist/MJ POS Setup.exe`

It's also automatically copied to:
- `backend/installer/dist/MJ-POS-Setup.exe` (for the download endpoint)

## Distribution

Users can download the installer from:
- Direct download: `http://localhost:8000/api/v1/system/download/installer`
- After login: Prompted automatically when logging into web version

## Installation

1. Download `MJ POS Setup.exe`
2. Run the installer
3. Follow the installation wizard
4. Launch "MJ POS" from Desktop or Start Menu

## Architecture

```
desktop-app/
├── main.js           # Electron main process
├── preload.js        # Electron preload script (security)
├── package.json      # Electron config & dependencies
├── build/            # App icons and build resources
├── frontend-build/   # Built Next.js app (created during build)
├── backend-dist/     # Python executable (created during build)
└── dist/             # Final installer output
```

## Notes

- The backend runs as a bundled Python executable (PyInstaller)
- The frontend is served from the built Next.js output
- Local SQLite database is used for offline capability
- Backend automatically syncs with cloud PostgreSQL when online
