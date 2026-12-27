# Push all 6 repositories to GitHub
# Replace YOUR_GITHUB_USERNAME with your actual GitHub username

$username = Read-Host "Enter your GitHub username"

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "  Pushing to GitHub" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

# Array of repos
$repos = @(
    @{Path="POS\backend"; Name="mj-pos-backend"},
    @{Path="POS\frontend"; Name="mj-pos-frontend"},
    @{Path="Website\backend"; Name="mj-website-backend"},
    @{Path="Website\frontend"; Name="mj-website-frontend"},
    @{Path="Payroll\backend"; Name="mj-payroll-backend"},
    @{Path="Payroll\frontend"; Name="mj-payroll-frontend"}
)

foreach ($repo in $repos) {
    $path = Join-Path "d:\MJ Electricals" $repo.Path
    $name = $repo.Name
    
    Write-Host "Processing: $name" -ForegroundColor Yellow
    Write-Host "Path: $path" -ForegroundColor Gray
    
    Push-Location $path
    
    # Initialize git if not already
    if (-not (Test-Path ".git")) {
        Write-Host "  Initializing git..." -ForegroundColor Gray
        git init
    }
    
    # Add all files
    Write-Host "  Adding files..." -ForegroundColor Gray
    git add .
    
    # Commit
    Write-Host "  Committing..." -ForegroundColor Gray
    git commit -m "Initial commit"
    
    # Set branch to main
    git branch -M main
    
    # Add remote (will error if already exists, that's ok)
    $remoteUrl = "https://github.com/$username/$name.git"
    Write-Host "  Setting remote: $remoteUrl" -ForegroundColor Gray
    git remote remove origin 2>$null
    git remote add origin $remoteUrl
    
    # Push
    Write-Host "  Pushing to GitHub..." -ForegroundColor Green
    try {
        git push -u origin main
        Write-Host "  ✅ Pushed successfully!" -ForegroundColor Green
    } catch {
        Write-Host "  ⚠️  Push failed. Create repo on GitHub first:" -ForegroundColor Yellow
        Write-Host "     https://github.com/new" -ForegroundColor Cyan
        Write-Host "     Repo name: $name" -ForegroundColor Cyan
    }
    
    Pop-Location
    Write-Host ""
}

Write-Host "=====================================" -ForegroundColor Green
Write-Host "  Complete!" -ForegroundColor Green
Write-Host "=====================================" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Verify all repos on GitHub" -ForegroundColor White
Write-Host "2. Deploy backends on Render.com" -ForegroundColor White
Write-Host "3. Deploy frontends on Vercel.com" -ForegroundColor White
Write-Host ""
