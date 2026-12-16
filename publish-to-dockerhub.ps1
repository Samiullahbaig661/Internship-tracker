# PowerShell script to publish InternTrack to Docker Hub
# Usage: .\publish-to-dockerhub.ps1 -Username <dockerhub-username> -Version <version>
# Example: .\publish-to-dockerhub.ps1 -Username shayanagha -Version 1.0.0

param(
    [Parameter(Mandatory=$false)]
    [string]$Username = "shayanagha",
    
    [Parameter(Mandatory=$false)]
    [string]$Version = "1.0.0"
)

Write-Host "🐳 Publishing InternTrack to Docker Hub" -ForegroundColor Cyan
Write-Host "   Username: $Username"
Write-Host "   Version: $Version"
Write-Host ""

# Check if logged in to Docker Hub
$dockerInfo = docker info 2>&1 | Out-String
if (-not ($dockerInfo -match "Username: $Username")) {
    Write-Host "⚠️  Not logged in to Docker Hub as $Username" -ForegroundColor Yellow
    Write-Host "   Run: docker login"
    exit 1
}

# Build the image
Write-Host "📦 Building Docker image..." -ForegroundColor Green
docker compose build web
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Build failed" -ForegroundColor Red
    exit 1
}

# Tag with version and latest
Write-Host "🏷️  Tagging images..." -ForegroundColor Green
docker tag intern-track-web "$Username/interntrack:$Version"
docker tag intern-track-web "$Username/interntrack:latest"

# Get major.minor version (e.g., 1.0 from 1.0.0)
$MajorMinor = ($Version -split '\.')[0..1] -join '.'
docker tag intern-track-web "$Username/interntrack:$MajorMinor"

# Push all tags
Write-Host "⬆️  Pushing to Docker Hub..." -ForegroundColor Green
docker push "$Username/interntrack:$Version"
docker push "$Username/interntrack:$MajorMinor"
docker push "$Username/interntrack:latest"

Write-Host ""
Write-Host "✅ Successfully published to Docker Hub!" -ForegroundColor Green
Write-Host ""
Write-Host "📋 Published tags:" -ForegroundColor Cyan
Write-Host "   - $Username/interntrack:$Version"
Write-Host "   - $Username/interntrack:$MajorMinor"
Write-Host "   - $Username/interntrack:latest"
Write-Host ""
Write-Host "🌐 View on Docker Hub:" -ForegroundColor Cyan
Write-Host "   https://hub.docker.com/r/$Username/interntrack"
Write-Host ""
Write-Host "📝 Users can now deploy with:" -ForegroundColor Cyan
Write-Host "   docker pull $Username/interntrack:latest"
Write-Host "   docker compose -f docker-compose.hub.yml up -d"
