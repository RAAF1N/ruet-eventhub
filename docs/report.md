# CSE 3206 – Software Engineering Sessional (Lab 6)
# Project Report: RUET EventHub (Campus Event Management System)

- **Course:** CSE 3206 – Software Engineering Sessional
- **Lab:** Lab 6 (CO4 Reflection & Capstone Sessional Project)
- **Student Name / Roll:** `[Your Name]` (`[Your RUET Roll]`)
- **GitHub Repository:** `https://github.com/RAAF1N/ruet-eventhub`
- **Tech Stack:** Python 3.11+ (verified locally on Python 3.13.14 & CI on Python 3.11), Flask, SQLite (Flask-SQLAlchemy), `pytest`, `pytest-cov`, `unittest.mock`, Selenium, `flasgger` (Swagger/OpenAPI), GitHub Actions

---

## 1. Project Overview & Functional Modules
**RUET EventHub** is a lightweight campus event management web application with both a server-rendered HTML interface (tested end-to-end with Selenium) and a documented JSON REST API.

| # | Module | Key Capabilities |
|---|---|---|
| 1 | **Auth & Users** | Register, login, logout, hashed passwords (`werkzeug.security`), role-based access (`student` vs `organizer`) |
| 2 | **Events** | Create, list, keyword search (`?q=`), and cancel campus events (organizer-only ownership checks) |
| 3 | **Registrations** | Student seat booking & cancellation, duplicate-booking prevention, active-status and capacity enforcement |
| 4 | **Notifications** | In-app SQLite notifications + email alert dispatch on registration and event cancellation |
| 5 | **Reports** | Organizer attendance/seat summary table with CSV and JSON file export |

---

## 2. Requirements, Wireframes & Software Process Model
Full details, user stories, use cases, and ASCII wireframes are documented in [requirements.md](requirements.md).

- **Functional Requirements:** FR1 (Auth & Roles), FR2 (Event Creation & Cancellation), FR3 (Event Browsing & Search), FR4 (Seat Registration & Cancellation), FR5 (Notifications), FR6 (Reports & CSV/JSON Export), FR7 (OpenAPI-documented REST API).
- **Non-Functional Requirements:** NFR1 (≤ 3-click core flows), NFR2 (no negative seat counts or duplicate bookings), NFR3 (hashed passwords + server-side role enforcement), NFR4 (layered architecture with ≥ 80% test coverage), NFR5 (zero-config SQLite portability locally and in CI).
- **Process Model — Agile / Scrum-Lite (3 Short Increments):**
  - *Increment 1:* Auth + Events
  - *Increment 2:* Registrations + Notifications
  - *Increment 3:* Reports + OpenAPI + Selenium E2E
  - *Justification:* Fits vertical TDD slices (`test:` → `feat:` → `refactor:`) and early integration in GitHub Actions.
  - *Rejected Alternative:* **Waterfall Model** — rejected because freezing all UI selectors and API contracts upfront prevents iterative TDD and delays integration feedback until the end.

---

## 3. System Architecture & Design Patterns

### 3.1 Layered Architecture
`routes/` (HTTP HTML & REST JSON) → `services/` (business rules & patterns) → `repositories/` (SQLAlchemy queries) → `models/` + SQLite DB.

### 3.2 Design Patterns (3 Patterns Across 3 Categories)
Full justifications and UML source are in [uml_class_diagram.md](uml_class_diagram.md).

| Pattern (Category) | File / Classes | Problem Solved in Code | Rejected Alternative & Why |
|---|---|---|---|
| **Factory Method** *(Creational)* | `app/services/patterns/exporter_factory.py` (`ExporterFactory`, `ReportExporter`, `CsvReportExporter`, `JsonReportExporter`) | Removes format-specific `if/else` serialization from `ReportService.export_report()`, keeping report aggregation separate from CSV/JSON formatting. | `if/elif/else` chain inside `ReportService` — violates Open/Closed Principle as formats grow. |
| **Adapter** *(Structural)* | `app/services/patterns/email_adapter.py` (`EmailPort`, `EmailGatewayAdapter`, `ExternalMailerClient`) | Translates `EmailPort.send_email(recipient_email, subject, body)` to third-party `ExternalMailerClient.dispatch(to_addr, header, content)`. | Calling `ExternalMailerClient.dispatch()` directly in `NotificationService` — couples domain logic to one vendor's signature. |
| **Observer** *(Behavioral)* | `app/services/patterns/event_observer.py` (`EventSubject`, `EventObserver`, `InAppAlertObserver`, `EmailAlertObserver`) | Decouples `NotificationService` triggers from multiple independent alert channels (SQLite log + email adapter). | Hardcoding DB save + email calls sequentially in routes/services — requires editing core code for every new channel. |

### 3.3 UML Class Diagram
![UML Class Diagram](uml_class_diagram.svg)

*(Mermaid source: [uml_class_diagram.md](uml_class_diagram.md))*

---

## 4. Testing Strategy, Test Report & Coverage Summary

### 4.1 Testing Techniques Used
- **Test-Driven Development (TDD):** Every feature branch follows separate `test:` (Red) → `feat:` (Green) → `refactor:` (Refactor) commits.
- **Mocking (`unittest.mock.MagicMock`):** Service unit tests isolate business logic from SQLite repositories (`UserRepository`, `EventRepository`, `RegistrationRepository`, `NotificationRepository`) and external mail dispatchers.
- **OpenAPI Contract Integration Tests:** `tests/integration/test_openapi_contract.py` fetches `/apispec_1.json` and validates live JSON responses against the OpenAPI schema with `jsonschema`.
- **Selenium End-to-End Tests:** `tests/e2e/test_user_flows.py` runs headless Chrome against a live threaded Flask server (`make_server(..., threaded=True)`) for two full flows: (1) Organizer registers, logs in, creates event, verifies report; (2) Student registers, books seat, verifies notification, cancels seat.

### 4.2 Observed Test Execution Summary
Command executed on `main` after all merges:
```powershell
.\.venv\Scripts\python.exe -m pytest --cov=app --cov-report=term-missing
```
- **Result:** **45 passed, 0 failed** in `15.80s`
  - Unit tests (`tests/unit/`): 40 passed
  - Integration / OpenAPI contract tests (`tests/integration/`): 3 passed
  - Selenium E2E tests (`tests/e2e/`): 2 passed
- **Total Coverage:** **95%** (**513** statements, **24** missed — target ≥ 80%)

| Module / Layer | Statements | Missed | Coverage |
|---|---:|---:|---:|
| `app/__init__.py` & `app/extensions.py` | 27 | 0 | 100% |
| `app/models/*` (4 models + `__init__`) | 43 | 0 | 100% |
| `app/repositories/*` (4 repositories) | 74 | 0 | 100% |
| `app/services/patterns/*` (3 pattern modules + `__init__`) | 72 | 0 | 100% |
| `app/services/notification_service.py` & `report_service.py` | 37 | 0 | 100% |
| `app/services/auth_service.py` | 26 | 1 | 96% |
| `app/services/registration_service.py` | 32 | 2 | 94% |
| `app/services/event_service.py` | 39 | 4 | 90% |
| `app/routes/web_routes.py` | 138 | 13 | 91% |
| `app/routes/api_routes.py` | 40 | 4 | 90% |
| **TOTAL** | **513** | **24** | **95%** |

---

## 5. Configuration Management & Git Workflow Evidence
Full commands, conflict markers, and PR review scripts are documented in [git_workflow.md](git_workflow.md).

- **Branch Naming:** `feature/<name>`, `bugfix/<name>`, `docs/<name>`, `test/<name>`, `chore/<name>`.
- **Conventional Commits:** `test:`, `feat:`, `refactor:`, `fix:`, `docs:`, `chore:`.
- **Accepted PR:** `feature/event-search` → `main` (`7714fee` `test:`, `4ed33ab` `feat:`).
- **Rejected / Revised PR:** `bugfix/cancel-already-cancelled` → `main` — initial commit `8a3a691` placed validation inside `web_routes.py` without unit tests; after review critique, revised with failing test (`f287eff` `test:`) and moved validation into `EventService.cancel_event()` (`92bd581` `fix:`).
- **Deliberate Merge Conflict:** `feature/banner-tagline` (`ef8f33b`) and `docs/banner-update` (`e47c4ba`) modified line 3 of `app/templates/home.html` from base `694c05d`, triggering `CONFLICT (content)` upon merge; resolved manually in `821233a` by combining both headings.
- **GitHub Actions CI:** `.github/workflows/ci.yml` runs `pytest --cov=app --cov-report=term-missing` on every push/PR to `main`.

---

## 6. Self-Directed New Tool: Swagger / OpenAPI (`flasgger`)
Full comparison documented in [new_tool_comparison.md](new_tool_comparison.md).

- **Real Project Usage:** Documents `GET /api/events`, `POST /api/events`, and `GET /api/reports/summary` at `/apidocs/` and `/apispec_1.json`, validated continuously in `tests/integration/test_openapi_contract.py` via `jsonschema`.
- **Comparison Summary (`flasgger` vs Postman Collections / Manual Docs):**
  - *Setup Effort:* Low (`Swagger(app)` + YAML docstrings) vs Moderate (external GUI + JSON export).
  - *Learning Curve:* Low-to-moderate (YAML/JSON Schema) vs Low (GUI).
  - *Maintenance:* High reliability (auto-checked in CI) vs Drift-prone when code changes.
  - *Fit:* Serves live docs directly from Flask with zero external tools needed during CI or viva.

---

## 7. Git & CI Screenshots Checklist (Attach Before Exporting PDF/DOCX)
- [ ] **Screenshot 1:** GitHub repository overview showing `README.md`, CI badge, and folder structure.
- [ ] **Screenshot 2:** `git log --oneline --graph -n 25` showing `test:` → `feat:` → `refactor:` commit sequences and merge commits.
- [ ] **Screenshot 3:** Accepted Pull Request (`feature/event-search` → `main`) with approval comment and green CI check.
- [ ] **Screenshot 4:** Rejected / Revised Pull Request (`bugfix/cancel-already-cancelled` → `main`) showing "Changes requested" review comment followed by commits `f287eff` & `92bd581`.
- [ ] **Screenshot 5:** Terminal / GitHub view of the merge conflict resolution (`821233a` in `app/templates/home.html`).
- [ ] **Screenshot 6:** GitHub Actions CI run passing (`45 passed`, `95%` coverage).
- [ ] **Screenshot 7:** Live `/apidocs/` Swagger UI showing `GET /api/events` execution.

---

## 8. Learning Log & CO4 Reflection Essay
Use the structured prompts in [learning_log_template.md](learning_log_template.md) to fill in your own authentic 500–700 word reflection essay and self-directed learning log here before final submission.

---

## 9. AI-Usage Statement
> *AI assistance (an LLM pair-programming assistant) was used during this project for scaffolding boilerplate templates, reviewing design pattern trade-offs, drafting initial test structures, and organizing report outlines. All generated code, design decisions, test assertions, Git commits, merge conflict resolutions, and documentation were reviewed, executed, verified, and fully understood by me (`[Your Name]`), and I take complete responsibility for every part of the submitted system during the viva.*
