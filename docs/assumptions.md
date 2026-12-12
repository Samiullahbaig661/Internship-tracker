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

## Phase 6: notifications and WebSockets

- A notification is saved first, then pushed to the user's open WebSocket after the database transaction commits. A failed push never rolls back the business action; the user still sees the notification on the next page load.
- One socket group per user (`user_<id>`). Only the owner can listen. Anonymous connections are rejected (close code 4401), and the origin header is validated.
- Notification links are stored only as internal paths (starting with `/`); anything else is dropped.
- The socket is server-to-client only. Marking as read happens over normal HTTP.

## Phase 7: dashboards, placement summary and audit viewer

- Dashboards are read-only summaries: they never change state, and every query is scoped to the acting user (a student sees only their own applications, an employer only their own company's postings).
- Fill rate is computed over postings that are APPROVED or CLOSED only: selected applicants on those postings divided by their total positions. Draft, pending and rejected postings are excluded so the rate can never pass 100%.
- Placed students is the number of distinct students with at least one SELECTED application, across all postings.
- The audit log viewer is officer-only and read-only. The AuditLog model already forbids edits and deletes.
- Dashboards use aggregate queries so the query count does not grow with the amount of data. Tests enforce this.

## Phase 8a: hardening, demo seed and security tests

- The Django cache is a shared Redis database (DB 1 by default via `CACHE_REDIS_URL`) separate from the Channels database (DB 0), so `cache.clear()` in tests and ops never touches live socket state. Tests override it with locmem so no Redis server is needed.
- `seed_demo` builds every record through the real service functions, so audit events, status history and notifications are genuine. It uses a published password (`InternTrack#Demo2026`) and refuses to run when `DEBUG` is off unless `--force` is passed; it is idempotent and does nothing if the demo officer already exists.
- Production HTTPS flags are env-driven (`DJANGO_HTTPS`) so the Docker demo can run prod settings over plain http://localhost; real deployments set `DJANGO_HTTPS=1`.
