# JobRight Design System

JobRight represents career-focused professional platforms. It's designed around the journey from student to professional, with emphasis on opportunity discovery, career progression, and meaningful connections.

## Design Principles

### 1. Career-Focused Experience
- **Opportunity-first** - Highlight available positions prominently
- **Progression tracking** - Show application history and career growth
- **Professional context** - Company information, team details, growth paths
- **Meaningful actions** - Application, save, share, follow

### 2. Structured Listings
- **Card-based layouts** - Each opportunity as a distinct unit
- **Key information first** - Title, company, location, compensation
- **Quick filters** - Field, location, work mode, salary range
- **Comparison-ready** - Easy to compare opportunities side by side

### 3. Intuitive Application Flow
- **Clear call-to-action** - Apply button prominent and accessible
- **Step-by-step process** - Application form as guided experience
- **Status transparency** - Current state and next steps
- **Timeline visualization** - Application history with milestones

### 4. Purposeful Pill Buttons
- **Action-oriented** - Pill shapes for actionable items
- **Status indicators** - Pill badges for application states
- **Interactive elements** - Save, share, apply, follow
- **Visual feedback** - Hover and active states

## Component Patterns

### Job Opportunity Cards
- **Card structure** - White background, subtle shadow
- **Company branding** - Logo, name, industry
- **Position information** - Title, location, work mode
- **Key details** - Salary range, application deadline
- **Action buttons** - Apply, Save, Share
- **Tag system** - Skills, experience level, time commitment

### Search and Filter Controls
- **Persistent filters** - Always accessible
- **Tag-based filtering** - Apply/remove filters easily
- **Responsive grid** - Results adapt to filters
- **Sort controls** - Most relevant, newest, salary
- **Results counter** - Number of matching opportunities

### Application Timeline
- **Vertical timeline** - Clear progression
- **Milestone markers** - Each status as a point
- **Date information** - When each status was reached
- **Status badges** - Current state at top
- **Interactive timeline** - Click for details

### Employer Listings
- **Company profile** - Name, description, industry
- **Posting count** - Number of open positions
- **Application stats** - Total, active, filled
- **Contact information** - HR contact details
- **Approval status** - Verified, pending, rejected

## Typography System

### Font Families
- **Headings**: System sans-serif (Inter, -apple-system)
- **Body**: System sans-serif (Inter, -apple-system)
- **Monospace**: Code font for special cases

### Size Scale
- **H1**: 32px-40px (hero)
- **H2**: 24px-28px (section)
- **H3**: 18px-20px (subsections)
- **H4**: 16px (card titles)
- **Body**: 15px-16px
- **Small**: 13px-14px
- **Caption**: 12px

### Line Height
- **Headings**: 1.2-1.3
- **Body**: 1.5-1.6
- **Captions**: 1.4

### Font Weights
- **Headings**: 600-700
- **Body**: 400-500
- **Bold**: 600-700
- **Labels**: 500-600

## Spacing System

- **Base**: 4px or 8px
- **Tight**: 8px (within tags, badges)
- **Standard**: 16px, 20px, 24px (between elements)
- **Large**: 32px, 40px (between sections)
- **XL**: 48px, 64px (hero sections)
- **Card padding**: 20px-24px

## Color System

- **Primary**: `#0d6efd` (career blue) or `#0a2540` (deep navy)
- **Success**: `#198754` (green for confirmed)
- **Warning**: `#ffc107` (yellow for pending)
- **Error**: `#dc3545` (red for rejected)
- **Background**: `#ffffff` (white), `#f8f9fa` (subtle)
- **Surface**: `#f8f9fa` (light gray)
- **Border**: `#dee2e6` (subtle)
- **Text**: `#212529` (dark), `#6c757d` (secondary)

## Pill Buttons and Badges

### Pill Buttons
- **Height**: 32px-40px
- **Padding**: 12px-16px horizontal
- **Border radius**: 20px-24px
- **Primary**: Brand color, white text
- **Secondary**: White fill, brand border, brand text
- **Ghost**: Transparent, brand text

### Status Badges
- **Height**: 24px-28px
- **Padding**: 6px-10px
- **Border radius**: 12px-14px
- **Inline**: 12px font
- **Color-coded**: Success, warning, error, neutral
- **Bold text**: Clear status reading

## Application Flow Components

### Application Form
- **Multi-step wizard** - Progress indicator at top
- **Section headers** - Clear organization
- **Field groups** - Logical grouping
- **Help text** - Inline guidance
- **Real-time validation** - Immediate feedback

### Application Status
- **Current status badge** - Prominent display
- **Timeline history** - All status changes
- **Next steps** - Clear guidance
- **Action buttons** - Relevant to current state

### Interview Scheduling
- **Calendar widget** - Easy date selection
- **Time slots** - Available slots clearly marked
- **Confirmation flow** - Clear confirmation and reschedule

## Layout Architecture

### Opportunity Listing Page
```
[Search and Filters]
[Results Header]
[Grid of Opportunity Cards]
[Pagination]
```

### Opportunity Details
```
[Company Header]
[Position Details]
[Requirements Section]
[Application Form]
[Timeline History]
```

### Application Timeline
```
[Current Status]
[Timeline Line]
[Milestone Points]
[Status Details]
```

## What to Borrow for InternTrack

- Career-focused opportunity presentation
- Structured, scannable internship listings
- Prominent application CTA
- Timeline-based status tracking
- Purposeful pill-shaped UI elements
- Status badges with color coding
- Professional employer branding
- Clear application flow and progress

## Application Use Cases

- **Internship discovery** - Jobright inspired listings
- **Application tracking** - Timeline-based progression
- **Student profile** - Career-focused presentation
- **Employer posting** - Professional presentation
- **Status tracking** - Clear state indicators
