# Docker Hub Deployment Guide

This guide explains how to publish InternTrack to Docker Hub so other institutions can easily deploy it.

## Prerequisites

1. **Docker Hub account:** Create one at https://hub.docker.com if you don't have one
2. **Docker logged in:** Run `docker login` and enter your credentials

## Publishing to Docker Hub

### Step 1: Tag the Image

Choose a Docker Hub username (e.g., `shayanagha` or your organization name) and tag the image:

```bash
# Build the image first (if not already built)
docker compose build web

# Tag it for Docker Hub
# Format: docker tag <local-image> <dockerhub-username>/interntrack:<version>
docker tag intern-track-web hammadasher/interntrack:latest
docker tag intern-track-web hammadasher/interntrack:1.0.0
```

### Step 2: Push to Docker Hub

```bash
docker push hammadasher/interntrack:latest
docker push hammadasher/interntrack:1.0.0
```

The push will upload all layers (about 500-700 MB total) to Docker Hub.

### Step 3: Update docker-compose.yml for Distribution

Create a production-ready `docker-compose.yml` that uses the published image:

```yaml
services:
  web:
    image: hammadasher/interntrack:latest  # Use published image instead of building
    env_file: .env
    environment:
      POSTGRES_HOST: db
    ports:
      - "8000:8000"
    volumes:
      - media:/app/media
      - private_media:/app/private_media
    depends_on:
      db:
        condition: service_healthy
      redis:
        condition: service_healthy
  
  db:
    image: postgres:16
    environment:
      POSTGRES_DB: ${POSTGRES_DB:-interntrack}
      POSTGRES_USER: ${POSTGRES_USER:-interntrack}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:-local-dev-password}
    volumes:
      - pgdata:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER:-interntrack} -d ${POSTGRES_DB:-interntrack}"]
      interval: 5s
      timeout: 5s
      retries: 10
  
  redis:
    image: redis:7
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 5s
      timeout: 3s
      retries: 10

volumes:
  pgdata:
  media:
  private_media:
```

## For Other Institutions (Deployment)

### Quick Start with Published Image

Other colleges can deploy InternTrack without cloning the full repository:

```bash
# 1. Create a deployment directory
mkdir interntrack-deployment
cd interntrack-deployment

# 2. Download docker-compose.yml and .env.example
curl -O https://raw.githubusercontent.com/ShayanAgha/Intern-Track/main/docker-compose.yml
curl -O https://raw.githubusercontent.com/ShayanAgha/Intern-Track/main/.env.example

# 3. Configure environment
cp .env.example .env
# Edit .env and set:
#   - DJANGO_SECRET_KEY (generate with: python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())")
#   - POSTGRES_PASSWORD (strong password)
#   - ALLOWED_STUDENT_EMAIL_DOMAIN (optional: restrict to @youruniversity.edu)
#   - DJANGO_ALLOWED_HOSTS (your domain, comma-separated)

# 4. Start the application
docker compose up -d

# 5. Create placement officer account
docker compose exec web python manage.py create_officer --email officer@youruniversity.edu --full-name "Your Name"

# 6. Access at http://localhost:8000
```

### Customization and Development

If institutions want to customize the application:

```bash
# 1. Clone the full repository
git clone https://github.com/ShayanAgha/Intern-Track.git
cd Intern-Track

# 2. Make your changes to templates, settings, etc.

# 3. Rebuild with your changes
docker compose build web

# 4. Test locally
docker compose up -d

# 5. (Optional) Push your customized version
docker tag intern-track-web youruniversity/interntrack:custom
docker push youruniversity/interntrack:custom
```

## Version Management

We recommend tagging releases semantically:

```bash
# Latest stable
docker tag intern-track-web shayanagha/interntrack:latest

# Semantic versions
docker tag intern-track-web shayanagha/interntrack:1.0.0
docker tag intern-track-web shayanagha/interntrack:1.0

# Push all tags
docker push shayanagha/interntrack:latest
docker push shayanagha/interntrack:1.0.0
docker push shayanagha/interntrack:1.0
```

Institutions can pin to specific versions:
```yaml
services:
  web:
    image: shayanagha/interntrack:1.0.0  # Pin to specific version
```

## Image Details

- **Base image:** python:3.12-slim
- **Size:** ~500-700 MB (compressed layers)
- **Included:**
  - Django 5.2 application
  - All Python dependencies
  - Collected static files
  - Application code and templates
- **Not included (external):**
  - Database (PostgreSQL 16 in separate container)
  - Redis (Redis 7 in separate container)
  - Uploaded files (mounted volumes)

## Security Notes for Production

When deploying to production:

1. **Set DJANGO_HTTPS=1** in `.env` if behind HTTPS
2. **Use strong passwords** for `POSTGRES_PASSWORD` and officer accounts
3. **Set DJANGO_ALLOWED_HOSTS** to your actual domain(s)
4. **Generate unique DJANGO_SECRET_KEY** (never use the development default)
5. **Restrict ALLOWED_STUDENT_EMAIL_DOMAIN** to your university domain
6. **Use specific version tags** (not `:latest`) for production stability
7. **Enable SSL/TLS** with a reverse proxy (nginx, Caddy, Traefik)
8. **Regular backups** of PostgreSQL volume and uploaded files

## Updating Deployed Instances

When a new version is published:

```bash
# Pull the latest image
docker compose pull web

# Restart with new image
docker compose up -d web

# Check logs
docker compose logs -f web
```

The database migrations run automatically on container startup.

## Support and Contributions

- **GitHub:** https://github.com/ShayanAgha/Intern-Track
- **Issues:** Report bugs or request features via GitHub Issues
- **Pull requests:** Contributions welcome for bug fixes and enhancements
- **Documentation:** See README.md and docs/ folder in repository

## Example: Multi-University Setup

If you're a hosting provider serving multiple universities:

```bash
# University A
docker compose -p university-a up -d

# University B  
docker compose -p university-b up -d
```

Each gets isolated databases and uploaded files. Configure different:
- Ports (8000, 8001, etc.)
- Database credentials
- Student email domains
- Branding (fork and customize templates)
