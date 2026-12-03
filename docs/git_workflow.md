# Configuration Management & Git Workflow Evidence

## 1. Branching & Commit Conventions
- **Branches:** `feature/<name>`, `bugfix/<name>`, `docs/<name>`, `test/<name>`, `chore/<name>`
- **Conventional Commits:** `test:` (Red) → `feat:` (Green) → `refactor:` (Refactor), plus `fix:`, `docs:`, `chore:`

---

## 2. Deliberate Merge Conflict (Created & Resolved)
Two branches were created from the same base commit (`694c05d`) and both edited line 3 of `app/templates/home.html`:

1. **Branch A (`feature/banner-tagline`):**
   ```powershell
   git checkout -b feature/banner-tagline 694c05d
   # Edited app/templates/home.html line 3 to: <h2>Campus Events — Fall 2026</h2>
   git commit -am "feat: add Fall 2026 tagline to home heading"   # ef8f33b
   git checkout main
   git merge --no-ff feature/banner-tagline
   ```
2. **Branch B (`docs/banner-update`):**
   ```powershell
   git checkout -b docs/banner-update 694c05d
   # Edited app/templates/home.html line 3 to: <h2>Campus Events — RUET Portal</h2>
   git commit -am "docs: update home heading to RUET Portal"      # e47c4ba
   ```
3. **Triggering the Conflict on `main`:**
   ```powershell
   git checkout main
   git merge docs/banner-update
   # Output:
   # Auto-merging app/templates/home.html
   # CONFLICT (content): Merge conflict in app/templates/home.html
   # Automatic merge failed; fix conflicts and then commit the result.
   ```
4. **Conflict Markers Observed in `app/templates/home.html`:**
   ```html
   <<<<<<< HEAD
     <h2>Campus Events — Fall 2026</h2>
   =======
     <h2>Campus Events — RUET Portal</h2>
   >>>>>>> docs/banner-update
   ```
5. **Resolution (`821233a`):**
   Combined both intent changes into `<h2>Campus Events — RUET Portal (Fall 2026)</h2>`, removed the markers, ran `git add app/templates/home.html`, and committed `fix: resolve merge conflict in home.html heading`.

---

## 3. Pull Request #1 — Accepted PR (`feature/event-search` → `main`)
- **Commits:**
  - `7714fee`: `test: add failing tests for event keyword search`
  - `4ed33ab`: `feat: add keyword search to events list and repository`
- **Realistic Review Comment (Approved):**
  > *"Clean layered implementation: `web_routes.py` delegates query trimming to `EventService.list_events()`, `EventRepository.list_all()` uses parameterized `ilike` filtering (safe against SQL injection), and all 42 tests pass in GitHub Actions CI. Approved!"*

---

## 4. Pull Request #2 — Rejected / Revised PR (`bugfix/cancel-already-cancelled` → `main`)
- **Initial Commit (`8a3a691`):** `fix: guard against cancelling an already-cancelled event`
  - Placed the `if existing.status == "cancelled"` check directly inside `app/routes/web_routes.py` with no service-layer guard and no unit test.
- **Realistic Review Comment (Changes Requested / Rejected):**
  > *"Changes requested: This violates our layered architecture (`routes -> services -> repositories`). If someone calls `EventService.cancel_event()` from the REST API or another caller, it still allows re-cancelling a cancelled event. Also missing a regression unit test. Please move this check into `EventService.cancel_event()` and add a unit test in `tests/unit/test_event_service.py`."*
- **Revision:**
  Remove the route-level check from `web_routes.py`, raise `ValueError("Event is already cancelled")` inside `EventService.cancel_event()`, and add `test_cancel_already_cancelled_event_raises_error` in `tests/unit/test_event_service.py` (`test:` + `fix:`).
