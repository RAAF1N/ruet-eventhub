# 5-Minute Demo Script & Master Viva Q&A

## Part A: 5-Minute Live Demo Script

### Minute 0:00 – 0:45 | Architecture & Repo Tour
- Show `README.md` and folder tree (`routes/`, `services/`, `repositories/`, `models/`, `tests/`).
- **Say:** *"RUET EventHub is a campus event booking app with 5 modules—Auth, Events, Registrations, Notifications, and Reports—built in a layered architecture so routes stay thin and services can be unit-tested with mocks."*

### Minute 0:45 – 2:00 | Live App Walkthrough (`python run.py`)
1. Open `http://127.0.0.1:5000/register` → create an **organizer** account, log in, go to `/events`, create `"AI Summit"` (capacity 2).
2. Log out, register/log in as a **student**, click **Register** on `"AI Summit"` → show seats change from `0 / 2 (2 left)` to `1 / 2 (1 left)`.
3. Open **Notifications** → show `"Registered for: AI Summit"`.
4. Log back in as organizer → open **Reports** → show live table and click **Export CSV / JSON** (mention `ExporterFactory`).

### Minute 2:00 – 3:00 | Swagger / OpenAPI Live Demo (`/apidocs/`)
- Open `http://127.0.0.1:5000/apidocs/` in the browser.
- Expand `GET /api/events` → click **Try it out** → **Execute** → show live JSON matching the `EventItem` schema.
- **Say:** *"Instead of static Postman docs that go stale, `flasgger` generates `/apispec_1.json` directly from our route code, and `test_openapi_contract.py` validates every response with `jsonschema`."*

### Minute 3:00 – 4:00 | Automated Tests, Mocks & Coverage
- Run in terminal: `.\.venv\Scripts\python.exe -m pytest --cov=app --cov-report=term-missing`
- Point out: **45 passed** (`unit` + `OpenAPI integration` + `headless Selenium E2E`), **95% total coverage**.
- Open `tests/unit/test_notification_service.py` to show `MagicMock` isolating both DB repo and email sender.

### Minute 4:00 – 5:00 | Git Workflow & CI Evidence
- Run `git log --oneline --graph -n 20` (highlight `test:` → `feat:` → `refactor:`, merge conflict commit `821233a`, and PR #2 revision `f287eff` → `92bd581`).
- Show GitHub Actions CI tab (green checks on `main` and PRs).

---

## Part B: Master Viva Q&A (Rapid Review)

1. **Q: Explain your layered architecture in one sentence.**
   **A:** `routes/` handles HTTP/HTML/JSON, `services/` enforces business rules and design patterns, `repositories/` executes SQLAlchemy queries, and `models/` defines SQLite tables.
2. **Q: How do we know you actually followed TDD?**
   **A:** Every module branch has separate sequential commits: `test:` (failing red test), `feat:` (minimal passing implementation), and `refactor:` (cleanup).
3. **Q: Why use `unittest.mock.MagicMock` in service tests?**
   **A:** Mocking repositories and the email adapter isolates business rules from SQLite and external mailers, making unit tests fast and deterministic.
4. **Q: Name your 3 design patterns and why none are forced.**
   **A:** `ExporterFactory` (Factory Method, Creational) separates CSV/JSON formatting from `ReportService`; `EmailGatewayAdapter` (Adapter, Structural) bridges our `EmailPort` to `ExternalMailerClient.dispatch()`; `EventSubject` (Observer, Behavioral) decouples event alerts across in-app DB and email channels.
5. **Q: How does Selenium differ from Flask `test_client()`?**
   **A:** `test_client()` simulates HTTP requests inside Python, while Selenium drives a real headless Chrome browser against a live threaded server to verify actual clicks, form inputs, redirects, and rendered page text.
6. **Q: What did `flasgger` give you over Postman collections?**
   **A:** Documentation stays synchronized inside `api_routes.py`, serves live interactive UI at `/apidocs/`, and lets `test_openapi_contract.py` catch schema regressions automatically in CI.
7. **Q: Summarize your Rejected/Revised PR and Merge Conflict.**
   **A:** PR #2 initially put duplicate-cancellation validation in `web_routes.py` without a unit test; after review feedback, I added a failing test (`f287eff`) and moved the rule into `EventService.cancel_event()` (`92bd581`). For the merge conflict, two branches edited line 3 of `home.html` differently; I resolved the `<<<<<<<`/`>>>>>>>` markers by combining both updates (`821233a`).
