# Contributing to InternTrack

Thank you for your interest in contributing to InternTrack! This guide will help you get started whether you're fixing a bug, adding a feature, or adapting it for your institution.

## Table of Contents

- [Getting Started](#getting-started)
- [Development Workflow](#development-workflow)
- [Making Changes](#making-changes)
- [Testing](#testing)
- [Submitting Changes](#submitting-changes)
- [Customizing for Your Institution](#customizing-for-your-institution)

## Getting Started

### Prerequisites

- **Git** installed
- **Docker Desktop** with Docker Compose v2 (easiest option)
- OR **Python 3.12**, **PostgreSQL 16**, and **Redis 7** for local development

### Fork and Clone

1. **Fork the repository** on GitHub (click "Fork" button)
2. **Clone your fork**:
   ```bash
   git clone https://github.com/YOUR_USERNAME/Intern-Track.git
   cd Intern-Track
   ```
3. **Add upstream remote**:
   ```bash
   git remote add upstream https://github.com/ShayanAgha/Intern-Track.git
   ```

### Set Up Development Environment

#### Option A: Docker (Recommended)

```bash
# Copy environment template
cp .env.example .env

# Edit .env if needed (defaults work for local development)

# Start services
make up
make migrate
make seed  # Load demo data

# View logs
make logs
```

Your development server is now running at http://localhost:8000

#### Option B: Local Python

```bash
# Create virtual environment
python -m venv .venv
.venv\Scripts\Activate.ps1  # Windows PowerShell
# source .venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements/dev.txt

# Set up environment
cp .env.example .env
# Edit .env to set DJANGO_SETTINGS_MODULE=config.settings.dev and local database connection

# Run migrations
python manage.py migrate

# Create superuser
python manage.py create_officer --email admin@test.com --full-name "Admin User"

# Run development server
python manage.py runserver
```

## Development Workflow

### Keep Your Fork Updated

```bash
# Fetch latest from upstream
git fetch upstream

# Update your main branch
git checkout main
git merge upstream/main
git push origin main
```

### Create a Feature Branch

```bash
# Create and switch to a new branch
git checkout -b feature/your-feature-name

# Or for bug fixes
git checkout -b fix/bug-description
```

Branch naming conventions:
- `feature/` - New features
- `fix/` - Bug fixes
- `docs/` - Documentation changes
- `refactor/` - Code refactoring
- `test/` - Test additions/changes

## Making Changes

### Code Style

We use **Ruff** for linting and formatting:

```bash
# Check code style
make lint
# Or manually:
ruff check .

# Format code
ruff format .
```

Configuration is in `.ruff.toml`.

### Project Structure

```
apps/
├── accounts/       # User authentication, roles
├── students/       # Student profiles, CVs
├── employers/      # Company management
├── postings/       # Internship postings
├── applications/   # Application workflow
├── notifications/  # WebSocket notifications
├── dashboards/     # Role-specific dashboards
├── audit/          # Audit logging
└── core/           # Shared utilities

config/
├── settings/       # Environment-specific settings
│   ├── base.py
│   ├── dev.py
│   ├── prod.py
│   └── test.py
├── urls.py
└── asgi.py

templates/
├── layouts/        # Base layouts (app_shell.html)
├── accounts/       # Login, registration
├── students/       # Student-facing templates
├── officer/        # Officer-facing templates
└── employer/       # Employer-facing templates

static/
├── css/           # Custom CSS (theme.css, app.css)
├── js/            # JavaScript (notifications.js)
└── vendor/        # Bootstrap, Bootstrap Icons
```

### Common Development Tasks

#### Adding a New Model

1. Create model in appropriate `apps/*/models.py`
2. Add to `apps/*/admin.py` if needed
3. Create migration: `python manage.py makemigrations`
4. Run migration: `python manage.py migrate`
5. Add tests in `apps/*/tests.py`

#### Creating a New View

1. Add view in `apps/*/views.py`
2. Add URL pattern in `apps/*/urls.py`
3. Create template in `templates/*/`
4. Add permission check (`@role_required` decorator)
5. Add tests

#### Modifying Templates

Templates use the **burgundy sidebar design system**:

```django
{% extends "layouts/app_shell.html" %}

{% block title %}Page Title{% endblock %}

{% block sidebar_nav %}
  {# Sidebar navigation is in app_shell.html #}
{% endblock %}

{% block content %}
  <div class="page-header">
    <h1 class="page-title">Your Page</h1>
  </div>
  {# Your content #}
{% endblock %}
```

Design tokens in `static/css/theme.css`:
- Colors: `--brand-primary`, `--text-primary`, `--bg-surface`
- Typography: `--font-normal`, `--font-semibold`, `--font-bold`
- Spacing: `--space-xs`, `--space-sm`, `--space-md`, etc.

#### Adding Static Files

```bash
# After adding/modifying CSS/JS:
python manage.py collectstatic --noinput

# In Docker:
docker compose exec web python manage.py collectstatic --noinput
```

## Testing

### Run All Tests

```bash
make test
# Or manually:
pytest

# With coverage:
pytest --cov=apps --cov-report=html
```

### Run Specific Tests

```bash
# Single app
pytest apps/accounts/tests.py

# Single test class
pytest apps/accounts/tests.py::LoginLockoutTests

# Single test method
pytest apps/accounts/tests.py::LoginLockoutTests::test_lockout_starts_after_five_failures_and_email_is_case_insensitive
```

### Writing Tests

Place tests in `apps/*/tests.py`. Use pytest-django fixtures:

```python
import pytest
from django.urls import reverse
from apps.accounts.models import User

@pytest.mark.django_db
def test_student_can_view_profile(client):
    user = User.objects.create_user(
        email="student@test.com",
        password="pass",
        role="STUDENT"
    )
    client.force_login(user)
    response = client.get(reverse('student_profile'))
    assert response.status_code == 200
```

Test categories we use:
- **Unit tests**: Individual function logic
- **Integration tests**: Multiple components working together
- **Permission tests**: Role-based access control
- **Concurrency tests**: Race conditions (requires PostgreSQL)
- **Regression tests**: Specific bug fixes

## Submitting Changes

### Before You Submit

1. **Run tests**: `make test`
2. **Check code style**: `make lint`
3. **Update documentation** if you changed APIs or added features
4. **Test manually** in Docker: `make up`

### Commit Messages

Follow [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation only
- `style`: Code style (formatting, no logic change)
- `refactor`: Code refactoring
- `test`: Adding tests
- `chore`: Maintenance

Examples:
```
feat(applications): add bulk status update for employers

fix(postings): deadline validation allows past dates

docs(readme): update Docker Hub deployment instructions

test(accounts): add concurrent login lockout test
```

### Create Pull Request

1. **Push your branch**:
   ```bash
   git push origin feature/your-feature-name
   ```

2. **Open Pull Request** on GitHub:
   - Go to your fork on GitHub
   - Click "Compare & pull request"
   - Fill in the template:
     - **Description**: What does this PR do?
     - **Motivation**: Why is this change needed?
     - **Testing**: How did you test it?
     - **Screenshots**: If UI changes

3. **Wait for CI checks** to pass (GitHub Actions runs tests automatically)

4. **Address review feedback** if requested

## Customizing for Your Institution

### Branding

**Logo and Colors** (`static/css/theme.css`):
```css
:root {
  --brand-primary: #590D22;  /* Your university color */
  --brand-deep: #3B0817;
  --brand-active: #800020;
}
```

**University Name** (`templates/layouts/app_shell.html`):
```html
<div class="sidebar-brand">
  <span class="brand-icon">I</span>
  <span class="brand-text">YourUniversity Track</span>
</div>
```

### Configuration

**Student ID Format** (`.env`):
```
STUDENT_ID_REGEX=^\d{2}-\d{6}-\d{3}$
```

**Email Domain Restriction** (`.env`):
```
ALLOWED_STUDENT_EMAIL_DOMAIN=youruniversity.edu
```

**Time Zone** (`.env`):
```
TIME_ZONE=America/New_York
```

### Publishing Your Custom Version

1. **Make your changes** in a fork
2. **Build and test**:
   ```bash
   docker compose build web
   docker compose up -d
   # Test thoroughly
   ```
3. **Publish to your Docker Hub**:
   ```bash
   docker tag intern-track-web youruniversity/interntrack:1.0.0
   docker push youruniversity/interntrack:1.0.0
   ```
4. **Share with other departments**:
   ```bash
   docker pull youruniversity/interntrack:1.0.0
   ```

See [`DOCKER_HUB_DEPLOYMENT.md`](DOCKER_HUB_DEPLOYMENT.md) for details.

## Getting Help

- **Issues**: Check [existing issues](https://github.com/ShayanAgha/Intern-Track/issues) or open a new one
- **Discussions**: Use GitHub Discussions for questions
- **Documentation**: See `docs/` folder for architecture and design decisions

## Code of Conduct

- Be respectful and inclusive
- Focus on constructive feedback
- Help others learn and grow
- Assume good intentions

## License

By contributing, you agree that your contributions will be licensed under the same license as the project.

---

Thank you for contributing to InternTrack! 🎉
