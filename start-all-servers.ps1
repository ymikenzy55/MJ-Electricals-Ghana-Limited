# Start all MJ Electricals servers (3 backends + 3 frontends)

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "  Starting MJ Electricals Servers" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

# Start backends in separate PowerShell windows
Write-Host "Starting backends..." -ForegroundColor Yellow
Start-Process pwsh -ArgumentList '-NoExit', '-Command', 'cd "d:\MJ Electricals\POS\backend"; Write-Host "POS Backend - Port 8000" -ForegroundColor Cyan; uv run uvicorn app.main:app --host 127.0.0.1 --port 8000'

Start-Process pwsh -ArgumentList '-NoExit', '-Command', 'cd "d:\MJ Electricals\Website\backend"; Write-Host "Website Backend - Port 8001" -ForegroundColor Cyan; uv run uvicorn app.main:app --host 127.0.0.1 --port 8001'

Start-Process pwsh -ArgumentList '-NoExit', '-Command', 'cd "d:\MJ Electricals\Payroll\backend"; Write-Host "Payroll Backend - Port 8002" -ForegroundColor Cyan; uv run uvicorn app.main:app --host 127.0.0.1 --port 8002'

# Wait for backends to start
Write-Host "Waiting for backends to start..." -ForegroundColor Gray
Start-Sleep -Seconds 5

# Start frontends in separate PowerShell windows
Write-Host "Starting frontends..." -ForegroundColor Yellow
Start-Process pwsh -ArgumentList '-NoExit', '-Command', 'cd "d:\MJ Electricals\POS\frontend"; Write-Host "POS Frontend - Port 3000" -ForegroundColor Green; npm run dev'

Start-Process pwsh -ArgumentList '-NoExit', '-Command', 'cd "d:\MJ Electricals\Website\frontend"; Write-Host "Website Frontend - Port 3001" -ForegroundColor Green; npm run dev'

Start-Process pwsh -ArgumentList '-NoExit', '-Command', 'cd "d:\MJ Electricals\Payroll\frontend"; Write-Host "Payroll Frontend - Port 3002" -ForegroundColor Green; npm run dev'

Write-Host ""
Write-Host "=====================================" -ForegroundColor Green
Write-Host "  All Servers Starting..." -ForegroundColor Green
Write-Host "=====================================" -ForegroundColor Green
Write-Host ""
Write-Host "Backends:" -ForegroundColor Cyan
Write-Host "  POS:     http://localhost:8000" -ForegroundColor White
Write-Host "  Website: http://localhost:8001" -ForegroundColor White
Write-Host "  Payroll: http://localhost:8002" -ForegroundColor White
Write-Host ""
Write-Host "Frontends:" -ForegroundColor Green
Write-Host "  POS:     http://localhost:3000" -ForegroundColor White
Write-Host "  Website: http://localhost:3001" -ForegroundColor White
Write-Host "  Payroll: http://localhost:3002" -ForegroundColor White
Write-Host ""
Write-Host "Press any key to close this window..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
