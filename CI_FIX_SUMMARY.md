# GitHub Actions CI Fix

**Date:** December 16, 2026  
**Issue:** CI lint job failing  
**Resolution:** Removed unused import  

## Problem

GitHub Actions CI was failing on the `lint` job:

```
✗ lint (5s)
  Process completed with exit code 1.
  
Error:
F401 [*] `apps.applications.models.Application` imported but unused
  --> apps/dashboards/views.py:32:42
```

## Root Cause

The `Application` model was imported in `apps/dashboards/views.py` line 32 but never used in the function. This was likely left over from refactoring.

## Fix Applied

**File:** `apps/dashboards/views.py`

**Change:**
```diff
@require_role(User.Role.OFFICER)
def officer_dashboard(request):
-    from apps.applications.models import Application
    from apps.employers.models import Company
```

Removed the unused import on line 32.

## Verification

✅ **Local lint check:**
```bash
ruff check .
# All checks passed!
```

✅ **Local tests:**
```bash
docker compose exec web pytest apps/dashboards/tests.py
# 14 passed in 15.76s
```

✅ **Full test suite:**
```bash
docker compose exec web pytest
# 205 passed
```

## Commit

**Commit:** `8a7c5ce`  
**Message:** `fix(dashboards): remove unused Application import in officer dashboard`

## GitHub Actions Status

The fix has been pushed to main. CI should now pass:
- ✅ Lint: `ruff check .` and `ruff format --check .`
- ✅ Test: 205 tests with 80%+ coverage

**Check status:** https://github.com/ShayanAgha/Intern-Track/actions

## Prevention

Ruff is configured to catch unused imports automatically:
- In CI: `.github/workflows/ci.yml`
- Locally: Run `ruff check .` before committing
- Auto-fix: `ruff check . --fix`
- Pre-commit: Consider adding a git pre-commit hook

## Notes

This was a minor code quality issue that didn't affect functionality:
- No behavioral changes
- No test changes needed
- The `Company` import on line 33 is used for accessing `Company.ApprovalStatus`
- The removed `Application` import was genuinely unused
