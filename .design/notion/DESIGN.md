# Notion Design System

Notion exemplifies warm minimalism - an interface that feels approachable, readable, and distraction-free. It's designed for personal knowledge management where content is the primary focus.

## Design Principles

### 1. Warm Minimalism
- **Approachable tone** - Friendly but not playful
- **Minimal decoration** - Content is the hero
- **White space as breathing room** - Generous but purposeful
- **Natural rhythms** - Content flows naturally

### 2. Readable Typography
- **Editorial serif for headings** - Creates visual interest
- **Sans-serif for body** - Maximum legibility
- **Large line heights** - 1.6-1.8 for comfortable reading
- **Generous line lengths** - 60-75 characters
- **Clear text hierarchy** - Font size establishes importance

### 3. Distraction-Free Layout
- **Full-width content** - No unnecessary constraints
- **Horizontal centering** - Content centered in viewport
- **Minimal sidebars** - Only essential navigation
- **Clean page structure** - Header, body, footer

### 4. Thoughtful Whitespace
- ** generous margins** - Content doesn't touch edges
- **Consistent spacing** - 24px, 32px, 48px intervals
- **Visual breathing room** - Sections separated clearly
- **Intentional empty states** - Not just leftover space

## Component Patterns

### Navigation
- Minimal top bar with logo
- Simple dropdown menus
- Page-level navigation in sidebar
- Active page highlighted clearly
- Collapsible sections for organization

### Content Blocks
- Horizontal centering with max-width (740px)
- Clear visual separation between blocks
- Hover states for interactive elements
- Consistent spacing between blocks
- Simple, clean borders

### Cards and Surfaces
- White background with subtle shadow
- Generous padding (24px+)
- Soft, rounded corners (4px)
- Clean separation from surroundings
- Hover lift effect

### Typography Components
- **Headings**: Editorial serif, 28px-40px
- **Subheadings**: Sans-serif, 18px-24px
- **Body text**: Sans-serif, 16px-17px
- **Meta text**: Sans-serif, 14px, gray
- **Captions**: Sans-serif, 13px, italic

### Forms
- Clean, centered layout
- Generous field spacing
- Clear labels above inputs
- Simple validation indicators
- Helpful placeholder text

## Typography System

### Font Families
- **Headings**: Georgia, Palatino, or editorial serif
- **Body**: System sans-serif (Inter, -apple-system, BlinkMacSystemFont)
- **Code**: Monospace (Menlo, Courier New)

### Size Scale
- **H1**: 32px-40px (editorial serif)
- **H2**: 24px-28px (editorial serif)
- **H3**: 20px-22px (sans-serif)
- **H4**: 18px (sans-serif)
- **Body**: 16px-17px (sans-serif)
- **Small**: 14px (sans-serif)
- **Caption**: 13px (sans-serif)

### Line Height
- **Headings**: 1.1-1.2
- **Body**: 1.6-1.8
- **Captions**: 1.4

### Font Weights
- **Headings**: 400-600 (editorial fonts often look good at 400)
- **Body**: 400
- **Bold**: 600
- **Labels**: 500

## Spacing System

- **Base**: 4px or 8px
- **Tight**: 8px (within components)
- **Standard**: 16px, 24px (between elements)
- **Large**: 32px, 48px (between sections)
- **XL**: 64px, 96px (hero sections)
- **Page margins**: 24px-48px on sides

## Color System

- **Background**: `#ffffff` (white), `#f9f9f9` (subtle)
- **Surface**: `#f8f8f8` (light gray)
- **Border**: `#e5e5e5` (subtle gray)
- **Text**: `#242424` (dark charcoal), `#585858` (secondary)
- **Muted**: `#a0a0a0` (tertiary)
- **Link**: `#2680b8` (soft blue)

## Interactive States

### Hover
- Background change: 5% darker
- Text color slight shift
- Cursor: pointer

### Focus
- Outline: 2px solid brand color
- 4px offset
- Inset or outset depending on element

### Active
- 10% background darkening
- No animation

## Layout Architecture

### Full-Width Layout
```
[Navigation Bar]
[Page Header]
[Content Area - Centered, Max-Width]
[Footer]
```

### Sidebar Layout
```
[Navigation Sidebar] [Main Content]
```

### Dashboard Layout
```
[Page Header]
[Dashboard Grid - 2-4 columns]
[Content Sections]
```

## What to Borrow for InternTrack

- Warm, approachable typography
- Readable line lengths and spacing
- Distraction-free reading experience
- Generous whitespace for clarity
- Soft, rounded corners and gentle transitions
- Content-first approach for internship details
- Editorial feel for landing pages
- Clean, centered forms

## Application Use Cases

- **Landing page** - Warm, approachable introduction
- **Internship details** - Readable, focused presentation
- **Student profiles** - Clean, professional resume-like layout
- **Application history** - Timeline with breathing room
- **Success states** - Warm, encouraging feedback
