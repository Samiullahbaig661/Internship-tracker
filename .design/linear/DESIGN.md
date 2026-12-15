# Linear Design System

Linear represents precision, efficiency, and structured workflow. It's designed for high-velocity teams who need to track and manage work without distraction.

## Design Principles

### 1. Precision and Clarity
- **1px borders** - Crisp, consistent borders that don't compete for attention
- **Tight alignment** - Elements aligned to a strict grid system
- **Information density** - Maximum useful information in minimum space
- **No decorative elements** - Every pixel serves a purpose

### 2. Efficient Navigation
- **Compact sidebar** - Minimal width, easy to toggle
- **Breadcrumbs** - Clear context and easy backtracking
- **Keyboard-first** - Designed for power users who prefer keyboard shortcuts
- **Contextual actions** - Actions appear where they're relevant

### 3. Structured Tracking
- **Progressive disclosure** - Show basic info, expand for details
- **Status indicators** - Clear, unambiguous visual states
- **Timeline views** - Chronological organization of events
- **Actionable data** - Numbers and metrics that drive decisions

### 4. Visual Hierarchy
- **Typography-driven** - Font size and weight establish hierarchy
- **Subtle borders** - Use space and borders to separate sections
- **Limited color palette** - Primary color for actions, grayscale for content
- **Consistent spacing** - Tight, intentional spacing between elements

## Component Patterns

### Navigation
- Sidebar with icon + text labels
- Compact, 32px tall items
- Active state with left border accent
- Collapsible sections with clear indicators

### Lists and Tables
- Compact rows, 36-40px height
- Icon + text alignment
- Status badges aligned right
- Hover state with subtle background change (10% opacity)
- 1px borders between rows

### Cards
- Minimal, 1px border
- 8px padding
- No shadow on cards
- Subtle elevation change on hover
- Header section for title, body for content

### Buttons
- Primary: Fill with brand color, white text
- Secondary: 1px border, transparent fill, text color
- Ghost: Transparent fill, text color, hover with 4px left border
- Small: 24px height, 8px horizontal padding
- Medium: 32px height, 12px horizontal padding
- Large: 40px height, 16px horizontal padding

### Status Badges
- Rounded pill shape
- Small font (12px)
- Color-coded: success, warning, error, neutral
- Subtle fill with opaque text
- No borders or shadows

### Forms
- Vertical layout, compact spacing
- 16px vertical spacing between fields
- 8px horizontal padding in inputs
- Inline validation messages
- Clear success/error states with icon

## Typography

- **Font family**: Inter or system sans-serif
- **Base size**: 14px or 15px
- **Line height**: 1.5 for body text
- **Weights**: 400 (body), 500 (labels), 600 (headings), 700 (primary headings)
- **Heading sizes**: H1: 24px, H2: 20px, H3: 18px, H4: 16px

## Spacing

- **Base unit**: 4px
- **Tight spacing**: 4px, 8px (within components)
- **Standard spacing**: 12px, 16px (between elements)
- **Large spacing**: 24px, 32px (between sections)
- **XL spacing**: 48px, 64px (page sections)

## Interaction States

### Hover
- Subtle background change (5-10% opacity)
- Slight lift effect (1px)
- Cursor: pointer

### Active/Selected
- Brand color background or left border
- Text color change
- No animation

### Focus
- 2px ring, 4px offset
- Brand color
- Visible on white and dark backgrounds

## Color System

- **Primary**: `#164E63` (Linear blue)
- **Background**: `#ffffff` (light), `#1c1c1e` (dark)
- **Surface**: `#f8f8f8` (light), `#2d2d30` (dark)
- **Border**: `#d0d7de` (light), `#3e3e42` (dark)
- **Text**: `#3c3c3c` (light), `#e5e5e5` (dark)

## Application Use Cases

- **Dashboard views** - Information-dense, actionable metrics
- **Lists and tables** - Project tracking, task management
- **Admin interfaces** - Structured data entry and review
- **Workflow interfaces** - Step-by-step processes with clear progress
- **Search and filter results** - Compact, scannable results

## What to Borrow for InternTrack

- Precise 1px borders and alignment
- Information-dense dashboard layouts
- Structured workflow and status tracking
- Efficient navigation with compact sidebars
- Crisp, professional aesthetic without decoration
- Timeline-based application status history
- Compact, functional forms
