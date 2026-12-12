# Working assumptions

- The socket programming requirement will use authenticated WebSockets through Django Channels. A raw Python socket client will demonstrate the connection.
- A withdrawn application cannot be resubmitted because the student/posting pair is unique across all statuses.
- Selected is terminal; students cannot withdraw after selection.
- After approval, substantive listing edits require a new officer review; the owning employer may still close a posting.
- A posting is open only when `status == APPROVED` and `now < deadline` (strict: at the deadline instant it is closed).
- Substantive posting fields are `title`, `description`, `work_mode`, `stipend`, `positions`, `deadline`, and `required_skills` (editing any of these on an `APPROVED` posting sends it back to `PENDING_APPROVAL`); `location` and `duration_weeks` are non-substantive, and the owning employer can always close a posting.
- Officer approval of a posting whose deadline has already passed is refused.
- Capacity rule (`positions` cannot drop below selected count) will be enforced once applications exist in Phase 5.
