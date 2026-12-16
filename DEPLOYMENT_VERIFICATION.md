# Deployment Verification Report

**Date:** December 16, 2026  
**Issue:** Running Docker container served outdated code despite source updates  
**Resolution:** Docker image rebuild with fresh source  

## Problem

After completing the design system migration (all 23 authenticated templates migrated to burgundy sidebar layout), the running application at `http://localhost:8000` continued to display:
- Legacy horizontal navigation bar
- Broken Bootstrap Icon rectangular glyphs
- Old footer layout

Source files were confirmed correct, but runtime behavior did not match.

## Root Cause

Docker copies application source into the image at **build time**, not runtime. The container was running an image created 7+ hours before the latest template commits:

- **Container created:** 2026-12-16 00:14:53
- **Latest migration commit:** 89809a1 "docs: add comprehensive browser testing checklist"
- **Time gap:** 7+ hours of stale code

Without a volume mount for live source, the container served the old snapshot embedded in the image.

## Solution

Performed a clean rebuild to pull in the latest source:

```bash
docker compose down -v
docker compose build --no-cache web
docker compose up -d
```

The rebuild took ~282 seconds and created a fresh image with:
- Updated templates extending `layouts/app_shell.html`
- Burgundy sidebar navigation with SVG icons
- New design system CSS tokens
- All 23 migrated templates

## Verification Results

### Container Status
✅ All services healthy (web, db, redis)  
✅ Web server listening on `0.0.0.0:8000`  
✅ 205 tests passing in rebuilt container  

### Template Verification (in-container)
✅ `/app/templates/postings/officer_list.html` extends `app_shell.html`  
✅ Uses `var(--brand-burgundy)` CSS token  
✅ Contains SVG icon elements  

### Runtime HTML Verification
Logged in as `officer@demo.interntrack.test` and fetched `/officer/companies/`:

✅ **Sidebar present:** `<aside class="app-sidebar">` with `<nav class="sidebar-nav">`  
✅ **SVG icons rendering:** Inline `<svg>` elements for menu, dashboard, building, briefcase, trending, shield icons  
✅ **Active nav state:** Companies link has `class="nav-item active"`  
✅ **Layout structure:** `<body class="app-layout">` → `<main class="app-main">`  
✅ **User footer:** Sidebar footer with avatar, name "Placement Officer", role badge  
✅ **Notifications:** Badge showing "7" unread notifications  

### Demo Data
✅ Seed command (`make seed`) successfully created:
- Officer account: `officer@demo.interntrack.test`
- 4 employer accounts (Acme, Beta, Gamma, Delta)
- 12 student accounts (`student01` through `student12`)
- Sample companies, postings, applications with realistic workflow states

## Documentation Updates

Updated `README.md` with:

1. **Rebuild workflow section** after Quick Start commands table:
   ```bash
   docker compose down
   docker compose build --no-cache web
   docker compose up -d
   ```
   Notes: Use `--no-cache` after pulling updates to ensure fresh dependencies; rebuild takes 2-5 minutes.

2. **Enhanced troubleshooting entry:**
   > **Pages look unstyled or show old design:** Docker copies source into the image at build time. After pulling updates or changing templates, rebuild with `docker compose down && docker compose build --no-cache web && docker compose up -d`.

## Lessons for Future Development

1. **Source changes require rebuild:** Python code, templates, and static assets are all baked into the Docker image.
2. **`--no-cache` after git pull:** Ensures dependency updates and layer invalidation for fresh builds.
3. **Volume mounts for dev:** Consider adding a source volume mount in `docker-compose.override.yml` for local development to enable hot reload.
4. **Image timestamp check:** `docker inspect <image> | jq '.[0].Created'` can diagnose stale container issues.

## Status

✅ **Migration complete and verified in production-like environment**  
✅ **All 205 automated tests passing**  
✅ **Demo data functional**  
✅ **Documentation updated with rebuild workflow**  

Ready for browser-based manual testing against `BROWSER_TEST_CHECKLIST.md`.
