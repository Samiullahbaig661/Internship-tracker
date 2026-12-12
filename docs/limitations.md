# Known limitations

- The Dockerfile installs `requirements/dev.txt` into the runtime image for demo and test convenience. A production image would install `requirements/base.txt` only.
- Application immutability is enforced in `Application.save()`. Raw `QuerySet.update()` or SQL bypasses it; the ORM path is the only one used by the application.
- If a transaction rolls back after a CV file is written, an orphan file can remain on disk.
- Notifications are persisted and pushed best-effort; there is no retry queue for offline WebSocket clients beyond reading persisted notifications.
- Login lockout counters use per-process memory cache; with multiple server processes they would need a shared Redis cache.
- Notifications are not replayed over the socket after a disconnect; they are always available from the notifications page.
