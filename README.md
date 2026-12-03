# RUET EventHub

![CI](https://github.com/RAAF1N/ruet-eventhub/actions/workflows/ci.yml/badge.svg)

A lightweight campus event management web app built for **CSE 3206 – Software Engineering Sessional (Lab 6)**.

## Overview
- **Organizers** create and cancel campus events and export attendance reports (CSV/JSON).
- **Students** register for events, cancel seats, and receive confirmation/cancellation notifications.
- **5 Functional Modules:** Auth & Users, Events, Registrations, Notifications, Reports.

## Tech Stack
- Python 3.11+ / Flask / SQLite (SQLAlchemy)
- `pytest` + `pytest-cov` + `unittest.mock`
- Selenium (headless Chrome E2E tests)
- Swagger / OpenAPI via `flasgger`
- GitHub Actions CI

## Setup & Run (Windows PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run.py
```
Then open `http://127.0.0.1:5000/health`.

## Run Tests & Coverage
```powershell
pytest --cov=app --cov-report=term-missing
```

## Architecture
Layered architecture separating responsibilities:
- `app/routes/` — HTTP handlers (HTML pages + JSON REST endpoints)
- `app/services/` — Business rules and design patterns
- `app/repositories/` — Database read/write queries (SQLAlchemy)
- `app/models/` — SQLite table definitions

## Design Patterns
*(To be completed in Phase 4: Factory Method, Adapter, Observer)*

## Documentation
- [Requirements, Process Model & Wireframes](docs/requirements.md)
