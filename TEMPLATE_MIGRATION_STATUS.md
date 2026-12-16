# Template Migration Status

## Overview
Migrating all authenticated pages from `base.html` to `layouts/app_shell.html` with the burgundy sidebar design system.

## Completed ✅

### Officer Pages
- [x] `templates/dashboards/officer_new.html` - Already using app_shell
- [x] `templates/employers/officer_company_list.html` - Migrated with tabs and data table
- [x] `templates/postings/officer_list.html` - Migrated with tabs and data table
- [x] `templates/dashboards/placement.html` - Placement summary with filters and progress bars
- [x] `templates/audit/list.html` - Audit log with comprehensive filters
- [x] `templates/employers/officer_company_detail.html` - Detail page with approval actions
- [x] `templates/postings/officer_detail.html` - Detail page with approval actions

### Student Pages
- [x] `templates/dashboards/student_new.html` - New dashboard with welcome banner, stats, interviews
- [x] `templates/postings/browse.html` - Browse internships
- [x] `templates/postings/student_detail.html` - Internship details
- [x] `templates/applications/student_list.html` - My applications
- [x] `templates/applications/student_detail.html` - Application details
- [x] `templates/students/profile.html` - Profile management

### Employer Pages
- [x] `templates/dashboards/employer.html` - Dashboard
- [x] `templates/postings/employer_list.html` - My postings
- [x] `templates/postings/employer_detail.html` - Posting details
- [x] `templates/postings/posting_form.html` - Create/edit posting
- [x] `templates/applications/employer_list.html` - Applicants
- [x] `templates/applications/employer_detail.html` - Review application
- [x] `templates/employers/company_form.html` - Rejected-company resubmit (authenticated)

### Shared Authenticated Pages
- [x] `templates/notifications/list.html` - Notifications with tabs
- [x] `templates/accounts/password_change.html` - Change password
- [x] `templates/accounts/password_change_done.html` - Password changed confirmation

## Removed

- `templates/dashboards/officer.html` — view renders `officer_new.html`
- `templates/dashboards/student.html` — view renders `student_new.html`

## Keep on base.html (Public Pages) 📄

These should stay on `base.html` or use a modified public layout:
- `templates/home.html` - Landing page
- `templates/accounts/login.html` - Login page
- `templates/accounts/register.html` - Registration form
- `templates/accounts/register_options.html` - Registration type selector
- `templates/accounts/employer_pending.html` - Pending approval message
- `templates/errors/403.html` - Error page
- `templates/errors/404.html` - Error page
- `templates/errors/500.html` - Error page

## Migration Checklist

Authenticated pages now follow this pattern:
1. [x] Change extends from `"base.html"` to `"layouts/app_shell.html"`
2. [x] Add `{% load icons %}` at the top
3. [x] Remove container div wrappers
4. [x] Replace page heading with `.page-header` structure
5. [x] Replace Bootstrap tables with `.data-table`
6. [x] Replace Bootstrap buttons with `.btn-primary`, `.btn-secondary`, etc.
7. [x] Replace Bootstrap badges with `.status-badge`
8. [x] Replace `bi bi-*` icons with `{% icon 'icon-name' %}`
9. [x] Replace Bootstrap tabs/pills with `.page-tabs`
10. [x] Update pagination to use shared `.pagination` styles
11. [x] Remove legacy footer references
12. [ ] Browser-check every flow once Postgres is available

## Common Patterns

### Page Header
```django
<div class="page-header">
  <h1 class="page-title">Page Title</h1>
  <p class="page-description">Page description text.</p>
</div>
```

### Tabs
```django
<div class="page-tabs">
  <a href="?status=all" class="tab-link active">All</a>
  <a href="?status=pending" class="tab-link">Pending</a>
</div>
```

### Data Table
```django
<table class="data-table">
  <thead>
    <tr>
      <th>Column</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>Data</td>
    </tr>
  </tbody>
</table>
```

### Status Badge
```django
<span class="status-badge {{ status|lower }}">
  {{ label }}
</span>
```

### Buttons
```django
<a href="#" class="btn-primary">Primary Action</a>
<a href="#" class="btn-secondary">Secondary Action</a>
<button type="submit" class="btn-danger">Delete</button>
```

### Icons
```django
{% icon 'icon-name' %}
```

### Back Link
```django
<a href="{% url 'back' %}" class="back-link">
  <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m15 18-6-6 6-6"/></svg>
  Back
</a>
```

## Notes
- All shared styles are in `static/css/app.css`
- Icon system is in `apps/core/templatetags/icons.py`
- Test each page after migration
- Commit frequently with descriptive messages
