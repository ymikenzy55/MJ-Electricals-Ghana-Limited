# MJ Electricals POS - Distribution Guide

## How to Distribute the POS to Shop Owners

### Method 1: GitHub Releases (RECOMMENDED - Free & Professional)

#### Initial Setup (One Time):
1. Create a GitHub repository (can be private)
2. Build the installer: `powershell -ExecutionPolicy Bypass -File installer\build-installer.ps1`
3. Create a new release on GitHub
4. Upload `installer\dist\MJ-POS-Setup.exe` to the release
5. Copy the download URL

#### For Each Shop:
**Send them this link:**
```
https://github.com/YOUR-USERNAME/mjpos-releases/releases/latest/download/MJ-POS-Setup.exe
```

**Instructions for shop owner:**
1. Click the link to download MJ-POS-Setup.exe
2. Run the installer (no admin rights needed)
3. First start requires internet (registers the till)
4. After that, works offline

---

### Method 2: Google Drive / Dropbox (Simple)

#### Setup:
1. Build installer: `MJ-POS-Setup.exe`
2. Upload to Google Drive or Dropbox
3. Create a shareable link
4. Send link to shop owner

**Pros:** Very simple, no technical knowledge needed
**Cons:** Need to manually update link for new versions

---

### Method 3: Your Own Website (Most Professional)

Create a customer portal on your website:

```
https://mjelectricals.com/downloads
    ↓
Login Required (shop owner credentials)
    ↓
Download Latest POS Installer
```

**Advantages:**
- Track who downloads
- Require authentication
- Professional appearance
- Can provide documentation

---

### Method 4: Remote Installation Service (Premium)

**For non-technical customers:**
1. Shop owner calls/emails you
2. You schedule remote session (TeamViewer/AnyDesk)
3. You download and install on their machine
4. You verify it works
5. Train them on usage

**Charge extra for this service!**

---

## Security Considerations

### ⚠️ IMPORTANT - Till Database Credentials

Your installer contains restricted database credentials in `backend\.env`:
```
DATABASE_URL=postgresql://mjpos_till:PASSWORD@...
```

**Security Measures:**
1. ✅ Use restricted `mjpos_till` role (read/write POS tables only)
2. ✅ Never give full admin database access to tills
3. ✅ Rotate password if installer leaks
4. ✅ Share installer link privately (not public website)
5. ✅ Consider per-shop API keys in future

**Current Security:**
- Till role can only access POS tables ✅
- Cannot access payroll data ✅
- Cannot access website user accounts ✅
- Cannot drop/alter tables ✅

---

## Update Distribution

### When You Release New Version:

#### Automatic Updates (Future Enhancement):
Add auto-update checker to POS:
```javascript
// Check for updates on startup
const latestVersion = await fetch('https://api.github.com/repos/USER/REPO/releases/latest')
if (latestVersion > currentVersion) {
  notify('New version available!')
}
```

#### Manual Updates (Current):
1. Shop owner downloads new installer
2. Runs it (overwrites old version)
3. Data preserved (in %LOCALAPPDATA%\MJPOS)

---

## Recommended Distribution Flow

### For Beta Testing:
1. Build installer
2. Upload to Google Drive
3. Share with 1-2 friendly shops
4. Get feedback
5. Fix issues

### For Production:
1. Create GitHub repository
2. Set up releases
3. Document installation process
4. Create support email/WhatsApp
5. Distribute link to all shops

### For Enterprise (Multiple Locations):
1. Set up download portal on website
2. Require shop registration
3. Track downloads and versions
4. Provide remote support
5. Consider on-site installation service

---

## Support Documentation to Provide

Create a simple guide for shop owners:

**MJ POS Installation Guide.pdf**
- System Requirements (Windows 10/11)
- Download link
- Step-by-step installation
- First-time setup (requires internet)
- Basic usage
- Offline capabilities
- Support contact

---

## Cost Comparison

| Method | Setup Cost | Hosting Cost | Professionalism |
|--------|------------|--------------|-----------------|
| GitHub Releases | Free | Free | High ⭐ |
| Google Drive | Free | Free | Medium |
| Own Website Portal | $5-20/month | $5-20/month | Very High |
| Remote Installation | Your time | Free | Premium |
| USB Drive | $5/drive | One-time | Low (outdated) |

---

## Legal Considerations

### License Agreement
Include a license file with installer:
- Software is property of MJ Electricals
- Licensed for authorized shops only
- No redistribution allowed
- Support terms

### Terms of Use
- One license per shop/till
- Updates included
- Support hours/channels
- Data privacy policy

---

## Next Steps

1. **Immediate:** Set up GitHub repository for releases
2. **Week 1:** Test installer on a fresh Windows machine
3. **Week 2:** Beta test with one friendly shop
4. **Month 1:** Full rollout to all shops
5. **Ongoing:** Monitor for issues, provide updates

