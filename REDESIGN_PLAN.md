# InternTrack Complete Redesign Plan

## Critical Issues Identified

1. **Broken Icons**: Bootstrap Icons font path misconfiguration causing rectangular boxes
2. **Missing Data**: Dashboard metrics showing no numerical values
3. **Superficial Styling**: Just recolored Bootstrap, not a structural redesign
4. **Generic Layout**: Horizontal nav instead of modern sidebar shell
5. **Poor Information Density**: Oversized empty cards

## Redesign Approach

### Phase 1: Foundation (CURRENT)
- Replace Bootstrap Icons with Lucide SVG icon system
- Build modern sidebar application shell
- Establish proper CSS architecture with design tokens
- Fix all broken functionality

### Phase 2: Officer Dashboard Redesign
- Compact KPI metrics with actual data
- Grouped status overview
- Polished activity feed with human-readable labels
- Verify in browser, iterate until professional quality

### Phase 3: Global Rollout
- Apply design system to all 20+ pages
- Maintain role-specific layouts
- Verify functionality on every page

### Phase 4: Verification
- Run full test suite
- Manual testing of all roles
- Browser inspection
- Screenshot documentation

## Design Principles Applied

**Linear**: Dark sidebar, refined typography, subtle states, operational focus
**Notion**: Warm ivory workspace, minimal chrome, readable content
**Jobright**: Internship discovery patterns, student-first language
**Retool**: Admin power, dense tables, structured data presentation

## Color Palette

```css
--brand-burgundy: #590D22;
--brand-deep: #3B0817;
--brand-active: #800020;
--ivory-cream: #F8F3E7;
--ivory-elevated: #FFFDF8;
--text-primary: #292326;
--text-secondary: #706364;
--border-subtle: #E3D8CC;
```

## Implementation Strategy

1. Create icon sprite system
2. Build new base layout with sidebar
3. Redesign officer dashboard completely
4. Browser verify and refine 3x
5. Propagate to all pages
6. Test everything
7. Document and report
