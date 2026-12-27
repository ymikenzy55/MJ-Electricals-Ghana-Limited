"""System information and local backups (offline/local mode only)."""
import asyncio
import tempfile
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from fastapi.responses import FileResponse, JSONResponse

from app.core.database import IS_LOCAL, IS_SQLITE
from app.dependencies.auth import require_permission
from app.models import User
from app.services import backup as backup_service

router = APIRouter(prefix="/api/v1/system", tags=["system"])


# Version information for desktop app auto-update
APP_VERSION = "1.0.0"
INSTALLER_PATH = Path(__file__).parent.parent.parent / "installer" / "dist" / "MJ-POS-Setup.exe"
INSTRUCTIONS_PATH = Path(__file__).parent.parent.parent / "installer" / "dist" / "INSTALL-INSTRUCTIONS.txt"


@router.get("/version")
def get_version():
    """Return current desktop app version for auto-update checking"""
    return {
        "version": APP_VERSION,
        "download_url": "/api/v1/download/installer",
        "release_date": "2026-12-26",
        "changes": ["Initial release", "Offline-first capability", "Auto-sync"]
    }


@router.get("/download/installer")
async def download_installer():
    """Serve the desktop app installer"""
    if not INSTALLER_PATH.exists():
        # If installer doesn't exist yet, provide instructions
        if INSTRUCTIONS_PATH.exists():
            return FileResponse(
                INSTRUCTIONS_PATH,
                media_type="text/plain",
                filename="MJ-POS-Installation-Instructions.txt"
            )
        return JSONResponse({
            "error": "Installer not ready yet",
            "message": "The desktop app is built but needs Administrator privileges to create the installer",
            "steps": [
                "1. The frontend and backend are ready",
                "2. To create the installer: Run PowerShell as Administrator",
                "3. cd d:\\MJ Electricals\\POS\\desktop-app",
                "4. Run: .\\build-app.ps1 -SkipFrontend -SkipBackend",
                "5. Or enable Developer Mode in Windows 11 Settings"
            ],
            "alternative": "Run in development mode: cd desktop-app && npm start"
        }, status_code=503)
    
    return FileResponse(
        INSTALLER_PATH,
        media_type="application/octet-stream",
        filename="MJ-POS-Setup.exe",
        headers={
            "Content-Disposition": "attachment; filename=MJ-POS-Setup.exe"
        }
    )


def _require_local():
    if not (IS_LOCAL and IS_SQLITE):
        raise HTTPException(404, "Local backups are only available on the offline terminal")


@router.get("/backups")
def backups(_: User = Depends(require_permission("settings.manage"))):
    _require_local()
    return backup_service.list_backups()


@router.post("/backups")
async def create_backup(_: User = Depends(require_permission("settings.manage"))):
    _require_local()
    path = await asyncio.to_thread(backup_service.make_backup)
    await asyncio.to_thread(backup_service.prune)
    return {"name": path.name, "size": path.stat().st_size}


@router.get("/backups/download")
async def download_backup(background: BackgroundTasks, _: User = Depends(require_permission("settings.manage"))):
    """A fresh snapshot of the local database as a downloadable file."""
    _require_local()
    tmp = Path(tempfile.gettempdir()) / f"mjpos_backup_{datetime.now():%Y%m%d_%H%M%S}.db"
    await asyncio.to_thread(backup_service.make_backup, tmp)
    background.add_task(lambda: tmp.unlink(missing_ok=True))
    return FileResponse(tmp, media_type="application/octet-stream", filename=tmp.name)
