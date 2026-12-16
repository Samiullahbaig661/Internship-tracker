# Browser Testing Checklist

Use this checklist to verify the design system in a browser.

## Setup
1. Ensure Docker is running: `docker-compose up`
2. Access: http://localhost:8000/
3. Demo credentials in `OFFICER_CREDENTIALS.txt`

## Officer Workflow ✓

### Dashboard (officer@demo.interntrack.test)
- [ ] Burgundy sidebar visible on left
- [ ] "Placement overview" page title
- [ ] 4 metric cards showing numbers
- [ ] Placement percentage with progress bar
- [ ] Status overview grid (Companies/Postings/Applications)
- [ ] Recent activity feed with timestamps
- [ ] Icons render as SVGs (not boxes)
- [ ] Active "Overview" in sidebar

### Companies
- [ ] Tab navigation (All/Approved/Pending/Rejected)
- [ ] Company list in data table
- [ ] Status badges colored correctly
- [ ] "Review" button on each row
- [ ] Pagination if >15 companies

### Company Detail
- [ ] Back link to companies list
- [ ] Company information displayed
- [ ] Approval/rejection buttons visible
- [ ] Rejection reason form if rejecting

### Postings
- [ ] Tab navigation by status
- [ ] Posting list with company names
- [ ] Status badges
- [ ] "Review" button on each row
- [ ] Pagination if >15 postings

### Posting Detail
- [ ] Back link to postings
- [ ] Posting information displayed
- [ ] Required skills shown
- [ ] Approval/rejection actions

### Placement
- [ ] Stats summary at top
- [ ] Search and filter form
- [ ] Progress bars for fill rate
- [ ] Pagination

### Audit Log
- [ ] 5-field filter form
- [ ] Action icons colored
- [ ] Role badges
- [ ] Timestamps in monospace
- [ ] Pagination

## Student Workflow ✓

### Dashboard
- [ ] Welcome banner with gradient
- [ ] Profile completion alert (if incomplete)
- [ ] 2 quick action cards
- [ ] 4 application stat cards
- [ ] Upcoming interviews section
- [ ] Recent applications list
- [ ] Skill-matched recommendations

### Browse Internships
- [ ] Search box
- [ ] Skill filter chips
- [ ] Location filter
- [ ] Posting cards with company info
- [ ] "View details" links
- [ ] Pagination

### Posting Detail
- [ ] Company information
- [ ] Job description
- [ ] Required skills
- [ ] Application deadline
- [ ] "Apply" button (if eligible)
- [ ] Location and salary info

### My Applications
- [ ] Status filter tabs
- [ ] Application list with status badges
- [ ] Timeline/history visible
- [ ] "View details" links

### Application Detail
- [ ] Application status
- [ ] Interview information (if scheduled)
- [ ] History timeline
- [ ] Withdraw button (if applicable)

### Profile
- [ ] Personal information form
- [ ] Skills management
- [ ] CV upload
- [ ] Experience section
- [ ] "Save" button

## Employer Workflow ✓

### Dashboard
- [ ] Company name as title
- [ ] "New Posting" button
- [ ] 4 stat cards
- [ ] Posting list with applicant counts
- [ ] Recent applications

### My Postings
- [ ] Status tabs
- [ ] Posting list with applicant counts
- [ ] Edit/view actions
- [ ] "Create Posting" button

### Create/Edit Posting
- [ ] Form with all fields
- [ ] Skill selection
- [ ] Validation messages
- [ ] "Save" button

### Applicants
- [ ] Applicant list with status
- [ ] CV download links
- [ ] "Review" button
- [ ] Filter by status

### Review Application
- [ ] Student information
- [ ] CV download
- [ ] Accept/reject/interview buttons
- [ ] Interview scheduling form

## Shared Pages ✓

### Notifications
- [ ] All/Unread tabs
- [ ] Notification list
- [ ] "Mark all as read" button
- [ ] Timestamps
- [ ] Unread items highlighted

### Password Change
- [ ] Current password field
- [ ] New password field
- [ ] Confirm password field
- [ ] Validation
- [ ] "Change Password" button

## Cross-Page Checks ✓

### Sidebar (All Authenticated Pages)
- [ ] Burgundy background (#590D22)
- [ ] InternTrack branding at top
- [ ] Role-specific navigation items
- [ ] Active page highlighted
- [ ] User info at bottom
- [ ] Notification badge (if unread)
- [ ] Logout button

### Icons (All Pages)
- [ ] No rectangular boxes
- [ ] SVGs render properly
- [ ] Consistent size (20x20)
- [ ] Proper colors

### Typography (All Pages)
- [ ] Inter font family
- [ ] Consistent heading hierarchy
- [ ] Readable body text
- [ ] Proper line height

### Colors (All Pages)
- [ ] Burgundy for primary actions
- [ ] Ivory background
- [ ] Semantic status colors (green/yellow/red)
- [ ] Good contrast for text

### Tables (All Pages)
- [ ] Clean borders
- [ ] Hover states on rows
- [ ] Proper column alignment
- [ ] No overflow issues

### Forms (All Pages)
- [ ] Clear labels
- [ ] Proper field styling
- [ ] Error messages visible
- [ ] Submit buttons styled

### Mobile (All Pages)
- [ ] Sidebar toggleable
- [ ] Tables scroll horizontally
- [ ] Forms stack properly
- [ ] Buttons accessible

## Regression Checks ✓

### Functionality
- [ ] Login/logout works
- [ ] Forms submit correctly
- [ ] Pagination works
- [ ] Search/filters work
- [ ] File uploads work
- [ ] Status changes work
- [ ] Permissions enforced

### No Errors
- [ ] No console errors
- [ ] No 404s for static files
- [ ] No broken links
- [ ] No layout shifts

## Sign-off

Tested by: _______________  
Date: _______________  
Issues found: _______________

All checks passed: [ ] YES [ ] NO

Notes:
_______________________________
_______________________________
_______________________________
