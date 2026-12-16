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

### Student Pages
- [x] `templates/dashboards/student_new.html` - New dashboard with welcome banner, stats, interviews

### Shared Authenticated Pages
- [x] `templates/notifications/list.html` - Notifications with tabs

## In Progress ⏳

### Officer Pages
- [ ] `templates/employers/officer_company_detail.html` - Detail page with approval actions
- [ ] `templates/postings/officer_detail.html` - Detail page with approval actions
- [ ] `templates/dashboards/officer.html` - OLD dashboard (should be removed/replaced)

### Employer Pages
- [ ] `templates/dashboards/employer.html` - Dashboard
- [ ] `templates/postings/employer_list.html` - My postings
- [ ] `templates/postings/employer_detail.html` - Posting details
- [ ] `templates/postings/posting_form.html` - Create/edit posting
- [ ] `templates/applications/employer_list.html` - Applicants
- [ ] `templates/applications/employer_detail.html` - Review application

### Student Pages
- [ ] `templates/dashboards/student.html` - Dashboard
- [ ] `templates/postings/browse.html` - Browse internships
- [ ] `templates/postings/student_detail.html` - Internship details
- [ ] `templates/applications/student_list.html` - My applications
- [ ] `templates/applications/student_detail.html` - Application details
- [ ] `templates/students/profile.html` - Profile management

### Shared Authenticated Pages
- [ ] `templates/notifications/list.html` - Notifications
- [ ] `templates/accounts/password_change.html` - Change password
- [ ] `templates/accounts/password_change_done.html` - Password changed confirmation

## Keep on base.html (Public Pages) 📄

These should stay on `base.html` or use a modified public layout:
- `templates/home.html` - Landing page
- `templates/accounts/login.html` - Login page
- `templates/accounts/register.html` - Registration form
- `templates/accounts/register_options.html` - Registration type selector
- `templates/accounts/employer_pending.html` - Pending approval message
- `templates/employers/company_form.html` - Company registration form (pre-approval)
- `templates/errors/403.html` - Error page
- `templates/errors/404.html` - Error page
- `templates/errors/500.html` - Error page

## Migration Checklist

For each template:
1. [ ] Change extends from `"base.html"` to `"layouts/app_shell.html"`
2. [ ] Add `{% load static icons %}` at the top
3. [ ] Remove container div wrappers
4. [ ] Replace page heading with `.page-header` structure
5. [ ] Replace Bootstrap tables with `.data-table`
6. [ ] Replace Bootstrap buttons with `.btn-primary`, `.btn-secondary`, etc.
7. [ ] Replace Bootstrap badges with `.status-badge`
8. [ ] Replace `bi bi-*` icons with `{% icon 'icon-name' %}`
9. [ ] Replace Bootstrap tabs/pills with `.page-tabs`
10. [ ] Update pagination to use shared `.pagination` styles
11. [ ] Remove legacy footer references
12. [ ] Test all links and interactions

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
