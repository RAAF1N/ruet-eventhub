# RUET EventHub

![CI](https://github.com/RAAF1N/ruet-eventhub/actions/workflows/ci.yml/badge.svg)

A lightweight campus event management web application built for **CSE 3206 – Software Engineering Sessional (Lab 6)**.

## Overview
- **Organizers** create, search, and cancel campus events and export attendance reports (CSV/JSON).
- **Students** browse/search events, book or cancel seats, and receive confirmation and cancellation notifications.
- **5 Functional Modules:** Auth & Users, Events, Registrations, Notifications, Reports.

## Tech Stack
- Python 3.11+ / Flask / SQLite (Flask-SQLAlchemy)
- `pytest` + `pytest-cov` + `unittest.mock` (**45 passing tests, 95% coverage**)
- Selenium (headless Chrome E2E tests)
- Swagger / OpenAPI via `flasgger` (`/apidocs/`) + `jsonschema` contract tests
- GitHub Actions CI

## Setup & Run (Windows PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run.py
```
Then open `http://127.0.0.1:5000/` (web UI) or `http://127.0.0.1:5000/apidocs/` (Swagger UI).

## Run Tests & Coverage
```powershell
pytest --cov=app --cov-report=term-missing
```

## Architecture
Layered architecture separating responsibilities:
- `app/routes/` — HTTP handlers (`web_routes.py` HTML pages + `api_routes.py` JSON REST endpoints)
- `app/services/` — Business rules and GoF design patterns (`app/services/patterns/`)
- `app/repositories/` — Database read/write queries (SQLAlchemy)
- `app/models/` — SQLite table definitions (`User`, `Event`, `Registration`, `Notification`)

## Design Patterns
- **Factory Method (Creational):** `ExporterFactory` (`app/services/patterns/exporter_factory.py`) creates `CsvReportExporter` or `JsonReportExporter` for `ReportService`.
- **Adapter (Structural):** `EmailGatewayAdapter` (`app/services/patterns/email_adapter.py`) adapts `ExternalMailerClient.dispatch()` to `EmailPort.send_email()`.
- **Observer (Behavioral):** `EventSubject` (`app/services/patterns/event_observer.py`) notifies `InAppAlertObserver` and `EmailAlertObserver` on registration and event cancellation.

## Documentation & Deliverables
- [Project Report (CSE 3206 Lab 6)](docs/report.md)
- [Requirements, Process Model & Wireframes](docs/requirements.md)
- [UML Class Diagram & Design Patterns](docs/uml_class_diagram.md)
- [New Tool Comparison: Swagger/OpenAPI vs Postman](docs/new_tool_comparison.md)
- [Git Workflow Evidence (PRs & Merge Conflict)](docs/git_workflow.md)
- [Learning Log Template & CO4 Reflection Outline](docs/learning_log_template.md)
- [5-Minute Demo Script & Viva Q&A](docs/viva_demo_script.md)
