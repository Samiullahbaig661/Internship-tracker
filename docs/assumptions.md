# Working assumptions

- The socket programming requirement will use authenticated WebSockets through Django Channels. A raw Python socket client will demonstrate the connection.
- A withdrawn application cannot be resubmitted because the student/posting pair is unique across all statuses.
- Selected is terminal; students cannot withdraw after selection.
- After approval, substantive listing edits require a new officer review; the owning employer may still close a posting.
- A posting is open only when `status == APPROVED` and `now < deadline` (strict: at the deadline instant it is closed).
- Substantive posting fields are `title`, `description`, `work_mode`, `stipend`, `positions`, `deadline`, and `required_skills` (editing any of these on an `APPROVED` posting sends it back to `PENDING_APPROVAL`); `location` and `duration_weeks` are non-substantive, and the owning employer can always close a posting.
- Officer approval of a posting whose deadline has already passed is refused.
- Capacity rule (`positions` cannot drop below selected count) will be enforced once applications exist in Phase 5.

## Phase 5: applications

- One application per student per posting, across all statuses (DB unique constraint). Withdrawn applications cannot be resubmitted.
- The application stores an immutable snapshot of the profile and the exact CV version at apply time. Later profile or CV edits never change it.
- Statuses: SUBMITTED, UNDER_REVIEW, SHORTLISTED, INTERVIEW_SCHEDULED, SELECTED, REJECTED, WITHDRAWN. SELECTED, REJECTED and WITHDRAWN are terminal.
- Only the posting's employer moves an application forward. Only the student withdraws. INTERVIEW_SCHEDULED is reached only by scheduling an interview.
- Selection is capped at `posting.positions` under a PostgreSQL row lock. Lock order is always posting first, then application. When the last position is filled the posting auto-closes.
- Employers can review applicants even after a posting closes or its deadline passes.
- An employer can view a CV only through a non-withdrawn application to one of their postings.
