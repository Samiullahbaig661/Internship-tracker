# InternTrack UI/UX Redesign - Implementation Plan

## Design Direction Summary

We're creating a cohesive, professional internship management platform that combines:

- **Linear's precision** - 1px borders, tight grid alignment, structured workflows
- **Notion's warmth** - Readable typography, generous whitespace, approachable feel
- **Jobright's career focus** - Opportunity-first presentation, timeline tracking
- **Retool's operational efficiency** - Enterprise dashboards, practical data presentation

## Brand Identity

### Color System
- **Primary**: `#590D22` (Deep Crimson Burgundy)
- **Deep**: `#3B0817` (Burgundy Dark)
- **Interactive**: `#800020` (Burgundy Active)
- **Background**: `#F8F3E7` (Warm Ivory Cream)
- **Surface**: `#FFFDF8` (Elevated Ivory)
- **Text Primary**: `#292326` (Charcoal)
- **Text Secondary**: `#706364` (Muted Gray)
- **Border**: `#E3D8CC` (Subtle)

### Typography
- **Font Family**: Inter (Google Fonts)
- **Headings**: 600 weight, 24px-32px
- **Body**: 400 weight, 16px
- **Line Height**: 1.5-1.6 for body, 1.2-1.3 for headings

## Page Coverage Checklist

### Phase 1: Foundation (Global)
- [x] Design system documentation
- [x] Color tokens
- [x] Typography system
- [x] Spacing scale
- [ ] Global CSS file (theme.css)
- [ ] Design tokens CSS variables
- [ ] Font loading setup
- [ ] Reusable component classes

### Phase 2: Navigation & Layout
- [ ] Redesigned navigation (base.html)
- [ ] Consistent header for authenticated users
- [ ] Responsive mobile menu
- [ ] Footer redesign

### Phase 3: Public Pages
- [ ] Landing page (home.html)
- [ ] Login page
- [ ] Registration pages
- [ ] Error pages (403, 404, 500)

### Phase 4: Student Experience
- [ ] Student dashboard
- [ ] Browse internships
- [ ] Internship details
- [ ] Student profile
- [ ] Application list (student)
- [ ] Application detail (student)

### Phase 5: Employer Experience
- [ ] Employer dashboard
- [ ] Postings list
- [ ] Posting form
- [ ] Posting detail
- [ ] Applications list (employer)
- [ ] Application detail (employer)

### Phase 6: Officer Experience
- [ ] Officer dashboard
- [ ] Company list
- [ ] Company detail
- [ ] Postings list (officer)
- [ ] Postings detail (officer)
- [ ] Placement summary
- [ ] Audit log

### Phase 7: Notifications & Helper Components
- [ ] Notifications list
- [ ] Toast notifications
- [ ] Status badges
- [ ] Timeline/history components

## Files to Modify

### Templates (19 files)
1. templates/base.html
2. templates/home.html
3. templates/accounts/login.html
4. templates/accounts/register.html
5. templates/accounts/register_options.html
6. templates/accounts/employer_pending.html
7. templates/dashboards/student.html
8. templates/dashboards/employer.html
9. templates/dashboards/officer.html
10. templates/dashboards/placement.html
11. templates/postings/browse.html
12. templates/postings/student_detail.html
13. templates/postings/employer_list.html
14. templates/postings/employer_detail.html
15. templates/postings/officer_list.html
16. templates/postings/officer_detail.html
17. templates/postings/posting_form.html
18. templates/applications/student_list.html
19. templates/applications/student_detail.html
20. templates/applications/employer_list.html
21. templates/applications/employer_detail.html
22. templates/students/profile.html
23. templates/employers/company_form.html
24. templates/notifications/list.html
25. templates/audit/list.html
26. templates/errors/403.html
27. templates/errors/404.html
28. templates/errors/500.html

### Static Files (1 file)
1. static/css/theme.css (complete rewrite)

## Implementation Strategy

### Phase 1: Design System Foundation
1. Create CSS custom properties for colors
2. Define typography scale
3. Establish spacing system
4. Create reusable component classes
5. Set up font loading

### Phase 2: Layout & Navigation
1. Redesign header for all contexts
2. Create consistent page containers
3. Implement responsive navigation
4. Redesign footer

### Phase 3: Component Redesign
1. Status badges
2. Buttons and action states
3. Cards and surfaces
4. Forms and inputs
5. Tables and data displays
6. Timeline components

### Phase 4: Page-by-Page Redesign
1. Start with high-impact pages (dashboard, landing)
2. Ensure consistency across roles
3. Maintain all functionality
4. Test at each step

### Phase 5: Testing & Refinement
1. Run existing test suite
2. Verify all workflows
3. Responsive design check
4. Accessibility review

## Current Test Baseline

- **Total Tests**: 12
- **Status**: PASSING
- **Coverage**: ~97% of apps/

## Key Design Decisions

### Visual Identity
- Burgundy as primary color (premium, academic, mature)
- Ivory cream backgrounds (warm, approachable)
- Charcoal text (readable, professional)
- Subtle borders (Linear precision)

### Component Philosophy
- Cards with 1px borders (Linear)
- Generous padding (Notion warmth)
- Pill-shaped action buttons (Jobright)
- Structured data displays (Retool)

### Typography
- Inter for all text
- Consistent weights (400/500/600/700)
- Readable line lengths (60-75 chars)
- Appropriate spacing

### Spacing
- 4px base unit
- Consistent gaps (8px, 12px, 16px, 20px, 24px, 32px, 48px)
- Card padding (20px)
- Section spacing (48px)

## Anti-AI Slop Principles Applied

- No decorative gradients
- No glassmorphism
- No glowing effects
- No unnecessary shadows
- No excessive rounded corners
- No identical card layouts
- Purposeful whitespace
- Tight, precise alignment
- Meaningful data presentation
