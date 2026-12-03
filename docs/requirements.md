# Requirements, Process Model, and UI Mock-ups — RUET EventHub

## 1. System Overview
**RUET EventHub** is a lightweight campus event management web application where **organizers** publish and manage events, **students** browse and book seats, **notifications** log confirmation/cancellation alerts, and **reports** summarize event capacity and export data.

---

## 2. Functional Requirements (FR)
- **FR1 (Auth & Roles):** Users can register with a name, email, password, and role (`student` or `organizer`), log in, and log out.
- **FR2 (Event Creation & Cancellation):** Authenticated organizers can create a new event (title, date, venue, seat capacity) and cancel an existing event.
- **FR3 (Event Browsing):** Any user can view the list of active/cancelled events and view remaining seats for a single event.
- **FR4 (Seat Registration & Cancellation):** Authenticated students can register for an active event (if seats remain and they are not already registered) and cancel their own registration.
- **FR5 (Notifications):** When a student registers or an organizer cancels an event, the system records an in-app notification in SQLite and dispatches an email alert through an email adapter.
- **FR6 (Reports & Export):** Authenticated organizers can view an event summary (total events, seats filled, remaining seats) and export the report as CSV or JSON.
- **FR7 (REST API & OpenAPI Docs):** Key event and report endpoints are exposed as JSON APIs documented with Swagger/OpenAPI at `/apidocs`.

---

## 3. Non-Functional Requirements (NFR)
- **NFR1 (Usability):** Core flows (login, create event, register for event) require at most 3 clicks in a simple server-rendered HTML UI.
- **NFR2 (Reliability & Data Integrity):** Seat capacity must never go negative; duplicate registrations for the same student and event are blocked.
- **NFR3 (Security):** Passwords must be stored as cryptographic hashes (never plaintext); organizer-only actions must reject `student` accounts with HTTP 403/redirect.
- **NFR4 (Maintainability & Testability):** Layered architecture (`routes -> services -> repositories -> models`) with at least 80% automated test coverage via `pytest`.
- **NFR5 (Portability):** Runs locally and in GitHub Actions CI using Python 3.11+ and SQLite with zero external database setup.

---

## 4. User Stories
1. **US1 (Auth):** *As a* student or organizer, *I want* to register and log in with my role, *so that* the app shows only actions allowed for my role.
2. **US2 (Create Event):** *As an* organizer, *I want* to create an event with a title, date, venue, and capacity, *so that* students can discover and book it.
3. **US3 (Book Seat):** *As a* student, *I want* to register for an open event, *so that* my seat is reserved and confirmed.
4. **US4 (Cancel Registration):** *As a* student, *I want* to cancel my registration before the event, *so that* my seat is freed for someone else.
5. **US5 (Notifications):** *As a* student, *I want* to receive a confirmation or event-cancellation notification, *so that* I stay updated on my bookings.
6. **US6 (Reports):** *As an* organizer, *I want* to view and export a summary of seats filled per event, *so that* I can track turnout.

---

## 5. Key Use Cases

### UC1: Student Registers for an Event
- **Primary Actor:** Student
- **Preconditions:** Student is logged in; event exists with status `active` and `registered_count < capacity`.
- **Main Flow:**
  1. Student opens the Events page and clicks **Register** on an event.
  2. `RegistrationService` checks that the event is active, seats are available, and the student has not already booked.
  3. System saves a new `Registration` row in SQLite.
  4. `Notification` observers record an in-app alert and send a confirmation email via the email adapter.
  5. UI redirects back with a `"Registration confirmed"` message and decrements remaining seats by 1.
- **Alternate / Error Flows:**
  - *Event is full:* System rejects the booking and shows `"Event is full"`.
  - *Already registered:* System rejects the booking and shows `"Already registered for this event"`.

### UC2: Organizer Cancels an Event and Exports Report
- **Primary Actor:** Organizer
- **Preconditions:** Organizer is logged in and owns/manages the event.
- **Main Flow:**
  1. Organizer clicks **Cancel Event** on the event card.
  2. `EventService` marks the event status as `cancelled`.
  3. Notification observers alert all currently registered students.
  4. Organizer opens **Reports** and clicks **Export CSV** or **Export JSON** to download the summary.
- **Alternate Flow:**
  - *Student attempts organizer action:* System denies access (HTTP 403 / flash error).

---

## 6. UI Prototype / Mock-ups (ASCII Wireframes)

### Screen 1: Login & Register (`/login`, `/register`)
```text
+----------------------------------------------------+
| RUET EventHub               [Events] [Login]       |
+----------------------------------------------------+
|  Login                                             |
|  Email:    [ rafin@student.ruet.ac.bd          ]   |
|  Password: [ ********                          ]   |
|            [ Login ]                               |
|                                                    |
|  New here? Register a new account                  |
+----------------------------------------------------+
```

### Screen 2: Events Dashboard (`/events`)
```text
+----------------------------------------------------+
| RUET EventHub   [Events] [My Notifications] [Out]  |
+----------------------------------------------------+
|  + Create Event (shown to organizers only)         |
|  Title: [ AI Workshop ]  Date: [ 2026-12-20 ]      |
|  Venue: [ CSE Seminar ]  Cap:  [ 50 ]  [ Create ]  |
+----------------------------------------------------+
|  Upcoming Campus Events                            |
|  +----------------------------------------------+  |
|  | AI Workshop | 2026-12-20 | CSE Seminar       |  |
|  | Seats: 12 / 50 (38 left) | Status: active    |  |
|  | [ Register ]   (or [ Cancel Seat ])          |  |
|  | (Organizer sees: [ Cancel Event ])           |  |
|  +----------------------------------------------+  |
+----------------------------------------------------+
```

### Screen 3: Notifications & Organizer Reports (`/notifications`, `/reports`)
```text
+----------------------------------------------------+
| My Notifications                                   |
| - [2026-12-03] Registered for: AI Workshop         |
+----------------------------------------------------+
| Organizer Report                                   |
| Event         | Status | Registered | Capacity     |
| AI Workshop   | active | 12         | 50           |
|                                                    |
| [ Export CSV ]   [ Export JSON ]                   |
+----------------------------------------------------+
```

---

## 7. Software Process Model

### Chosen Model: Agile / Scrum-lite (Incremental)
We split delivery into **3 short increments**:
- **Increment 1:** Auth + Events (core entities and login)
- **Increment 2:** Registrations + Notifications (booking rules + alerts)
- **Increment 3:** Reports + OpenAPI + Selenium E2E verification

**Why this fits RUET EventHub:**
1. Every module is built vertically with TDD (`test:` -> `feat:` -> `refactor:`) and produces a runnable, testable slice early.
2. When we discover edge cases (like duplicate registration or full capacity), we can refine them in the next short increment without rewriting the whole plan.
3. Matches GitHub flow cleanly: one short-lived feature branch and PR per module.

### Rejected Alternative: Waterfall Model
- **Why rejected:** Waterfall assumes all requirements, UI details, and API contracts are frozen upfront before any code or tests are written. In a single-developer/student sessional project where we integrate new tools (like `flasgger` OpenAPI validation) and refine UI selectors for Selenium, waiting until the end to test and integrate risks late integration bugs and leaves no room for TDD iteration.
