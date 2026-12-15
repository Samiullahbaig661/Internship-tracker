# Retool Design System

Retool represents enterprise-grade admin tools - functional, data-rich interfaces designed for operational efficiency and decision-making. It's about getting work done with clear data presentation and actionable controls.

## Design Principles

### 1. Enterprise Grade Organization
- **Structured layouts** - Grid systems, consistent spacing
- **Data density** - Maximum information per screen
- **Clear hierarchy** - Primary, secondary, tertiary actions
- **Operational focus** - Designed for daily use by professionals

### 2. Practical Data Presentation
- **Metrics and KPIs** - Key numbers at a glance
- **Structured tables** - Sortable, filterable data
- **Progress indicators** - Visual status of ongoing work
- **Aggregate statistics** - Summary metrics and totals

### 3. Functional Controls
- **Action buttons** - Primary, secondary, destructive clearly differentiated
- **Form validation** - Clear feedback on input errors
- **Batch operations** - Select and act on multiple items
- **Export and import** - Data management controls

### 4. Professional Administrative Interfaces
- **Clean, professional aesthetic** - No decoration, pure function
- **Accessible navigation** - Clear menus and breadcrumbs
- **Status indicators** - Visual feedback on state changes
- **Help and guidance** - Tooltips, documentation links

## Component Patterns

### Dashboard Cards
- **Metric cards** - Large number + label + comparison
- **List cards** - Vertical scroll, clear sections
- **Chart cards** - Simple visualizations
- **Action cards** - Quick controls and buttons
- **Consistent spacing** - All cards same padding, margins

### Tables and Lists
- **Structured columns** - Clear headers
- **Sortable headers** - Click to sort
- **Filterable columns** - Dropdown or text filter
- **Pagination** - Bottom or top, consistent
- **Bulk actions** - Select checkboxes, bulk dropdown

### Forms
- **Label + input** - Clear association
- **Inline validation** - Error messages below field
- **Required indicators** - Asterisk or text
- **Help text** - Secondary information below input
- **Submit + cancel** - Clear action buttons

### Navigation
- **Sidebar navigation** - Icon + text
- **Top navigation** - Breadcrumbs
- **Context menus** - Right-click or dropdown
- **Quick actions** - Floating action button

## Typography System

### Font Families
- **Headings**: System sans-serif (Inter, -apple-system)
- **Body**: System sans-serif (Inter, -apple-system)
- **Code/Monospace**: For technical content

### Size Scale
- **H1**: 28px-32px (page titles)
- **H2**: 22px-24px (section titles)
- **H3**: 18px-20px (subsections)
- **H4**: 16px (card titles)
- **Body**: 14px-15px
- **Small**: 12px-13px
- **Caption**: 11px-12px

### Line Height
- **Headings**: 1.2-1.3
- **Body**: 1.4-1.5
- **Captions**: 1.3

### Font Weights
- **Headings**: 600-700
- **Body**: 400-500
- **Bold**: 600-700
- **Labels**: 500-600
- **Table headers**: 600

## Spacing System

- **Base**: 4px
- **Tight**: 8px (within buttons, badges)
- **Standard**: 12px, 16px (fields, margins)
- **Large**: 24px, 32px (sections)
- **XL**: 48px, 64px (page sections)
- **Card padding**: 16px-20px

## Color System

- **Primary**: `#2563eb` (retail blue)
- **Success**: `#16a34a` (green)
- **Warning**: `#d97706` (amber)
- **Error**: `#dc2626` (red)
- **Background**: `#ffffff` (white), `#f9fafb` (subtle)
- **Surface**: `#f3f4f6` (light gray)
- **Border**: `#e5e7eb` (subtle)
- **Text**: `#111827` (dark), `#6b7280` (secondary), `#9ca3af` (tertiary)

## Dashboard Components

### Metric Cards
- **Large number** - 32px-40px font
- **Label** - 14px-16px, secondary text
- **Comparison** - Up/down arrow with percentage
- **Context** - Time period or reference
- **Card padding** - 20px-24px

### Tables
- **Header row** - 40px height, fixed
- **Data rows** - 36px height
- **Column spacing** - 16px horizontal padding
- **Sort indicators** - Small arrows in header
- **Pagination** - Bottom, right-aligned

### Filter Controls
- **Chip-based** - Applied filters as chips
- **Filter panel** - Collapsible or drawer
- **Clear all** - Reset button
- **Apply button** - Confirm changes
- **Save preset** - Save common filters

## Navigation Architecture

### Sidebar Navigation
```
[Brand Logo]
[Navigation Items]
[Bottom Actions]
```

### Top Navigation
```
[Breadcrumbs]
[Search]
[Notifications]
[User Menu]
```

### Layout Grid
```
[Sidebar] [Main Content]
[Main Content]
[Grid Layout]
```

## What to Borrow for InternTrack

- Enterprise-grade dashboard organization
- Practical data presentation for administrators
- Functional, clean administrative interfaces
- Clear action hierarchy (primary, secondary, destructive)
- Structured tables for data-heavy views
- Metric cards for placement summaries
- Batch operations for admin tasks
- Professional, no-frills aesthetic

## Application Use Cases

- **Placement officer dashboard** - Enterprise-grade overview
- **Company approval workflow** - Structured admin interface
- **Posting management** - Structured tables and filters
- **Audit log** - Detailed data presentation
- **Placement statistics** - Metric cards and summaries
- **Bulk operations** - Select multiple items, batch actions

## Specific Patterns for Admin Interfaces

### Action Buttons
- **Primary** - Brand color, most important action
- **Secondary** - Outline or ghost, less important
- **Destructive** - Red, highest clarity for delete/reject
- **Icon + text** - Clear purpose
- **Disabled states** - Clear visual feedback

### Status Indicators
- **Color-coded** - Consistent meanings across app
- **Badge system** - Small, pill-shaped
- **Text labels** - Clear, not just icons
- **Hover tooltips** - Additional context
- **Animation** - Subtle for loading states

### Loading States
- **Skeleton screens** - Content-shaped placeholders
- **Spinners** - For ongoing processes
- **Progress bars** - For multi-step operations
- **Empty states** - Helpful guidance
