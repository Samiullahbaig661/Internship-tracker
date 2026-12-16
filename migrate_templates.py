#!/usr/bin/env python3
"""
Template migration script to convert all authenticated pages from base.html to app_shell.html
"""

TEMPLATES_TO_MIGRATE = [
    # Employer pages
    ("templates/dashboards/employer.html", "employer_dashboard"),
    ("templates/postings/employer_list.html", "employer_postings"),
    ("templates/postings/employer_detail.html", "employer_posting_detail"),
    ("templates/postings/posting_form.html", "posting_form"),
    ("templates/applications/employer_list.html", "employer_applications"),
    ("templates/applications/employer_detail.html", "employer_application_detail"),
    
    # Student pages
    ("templates/postings/browse.html", "browse_postings"),
    ("templates/postings/student_detail.html", "student_posting_detail"),
    ("templates/applications/student_list.html", "student_applications"),
    ("templates/applications/student_detail.html", "student_application_detail"),
    ("templates/students/profile.html", "student_profile"),
    
    # Officer detail pages
    ("templates/employers/officer_company_detail.html", "officer_company_detail"),
    ("templates/postings/officer_detail.html", "officer_posting_detail"),
    
    # Shared authenticated pages
    ("templates/notifications/list.html", "notifications"),
]

ICON_MAPPINGS = {
    'bi-speedometer2': 'layout-dashboard',
    'bi-buildings': 'building-2',
    'bi-briefcase': 'briefcase',
    'bi-graph-up': 'trending-up',
    'bi-shield-check': 'shield-check',
    'bi-bell': 'bell',
    'bi-person': 'user',
    'bi-search': 'search',
    'bi-card-list': 'file-text',
    'bi-check-circle': 'check-circle',
    'bi-x-circle': 'x-circle',
    'bi-exclamation-triangle': 'alert-circle',
    'bi-calendar': 'clock',
    'bi-trophy': 'award',
}

print("Template Migration Plan")
print("=" * 60)
print(f"\nTotal templates to migrate: {len(TEMPLATES_TO_MIGRATE)}")
print("\nTemplates:")
for path, name in TEMPLATES_TO_MIGRATE:
    print(f"  - {path}")
print("\n" + "=" * 60)
