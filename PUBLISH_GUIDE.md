# Quick Publishing Guide

## First Time Setup

1. **Create Docker Hub account** at https://hub.docker.com (if you don't have one)
2. **Login to Docker Hub** from your terminal:
   ```powershell
   docker login
   # Enter your Docker Hub username and password
   ```

## Publishing the Image

### Option 1: Use the PowerShell Script (Recommended)

```powershell
.\publish-to-dockerhub.ps1 -Username YOUR_DOCKERHUB_USERNAME -Version 1.0.0
```

Replace `YOUR_DOCKERHUB_USERNAME` with your actual Docker Hub username.

### Option 2: Manual Steps

```powershell
# 1. Make sure the app is running and tested
docker compose ps

# 2. Build the production image
docker compose build web

# 3. Tag the image (replace 'yourusername' with your Docker Hub username)
docker tag intern-track-web yourusername/interntrack:1.0.0
docker tag intern-track-web yourusername/interntrack:1.0
docker tag intern-track-web yourusername/interntrack:latest

# 4. Push to Docker Hub
docker push yourusername/interntrack:1.0.0
docker push yourusername/interntrack:1.0
docker push yourusername/interntrack:latest
```

## After Publishing

Update `docker-compose.hub.yml` with your username:

```yaml
services:
  web:
    image: yourusername/interntrack:latest  # Update this line
```

Commit and push this change to GitHub so others can use your published image.

## Verification

After pushing, verify the image is public:
- Visit: `https://hub.docker.com/r/yourusername/interntrack`
- Test pull: `docker pull yourusername/interntrack:latest`

## Telling Others About Your Published Image

Share these instructions with other colleges:

```bash
# Quick deployment without cloning repository
mkdir interntrack && cd interntrack
curl -O https://raw.githubusercontent.com/ShayanAgha/Intern-Track/main/docker-compose.hub.yml
curl -O https://raw.githubusercontent.com/ShayanAgha/Intern-Track/main/.env.example
mv docker-compose.hub.yml docker-compose.yml
cp .env.example .env
# Edit .env with their settings
docker compose up -d
docker compose exec web python manage.py create_officer --email admin@university.edu --full-name "Admin Name"
```

## Common Issues

**"unauthorized: authentication required"**
- Run `docker login` first
- Make sure you're logged in with the correct username

**"denied: requested access to the resource is denied"**
- Check repository name matches your Docker Hub username
- Repository name should be lowercase

**"Cannot connect to the Docker daemon"**
- Make sure Docker Desktop is running
- Try restarting Docker Desktop

## Image Size

Expected image size: **~500-700 MB compressed**

This includes:
- Python 3.12 base image
- Django 5.2 and all dependencies
- Application code and templates
- Collected static files

Database and Redis are separate images and not included.
