# UML Class Diagram & Design Patterns — RUET EventHub

## 1. UML Class Diagram (Mermaid Source)

```mermaid
classDiagram
    class User {
        +int id
        +str name
        +str email
        +str password_hash
        +str role
        +set_password(raw_password)
        +check_password(raw_password) bool
    }

    class Event {
        +int id
        +str title
        +str event_date
        +str venue
        +int capacity
        +str status
        +int organizer_id
    }

    class Registration {
        +int id
        +int user_id
        +int event_id
        +str status
    }

    class Notification {
        +int id
        +int user_id
        +str message
        +str created_at
    }

    class ReportService {
        -event_repo
        -registration_repo
        +build_summary(user) list
        +export_report(user, fmt) tuple
    }

    class ExporterFactory {
        +create(fmt) ReportExporter
    }

    class ReportExporter {
        <<abstract>>
        +export(rows)* tuple
    }

    class CsvReportExporter {
        +export(rows) tuple
    }

    class JsonReportExporter {
        +export(rows) tuple
    }

    class NotificationService {
        -notification_repo
        -email_sender
        -subject EventSubject
        +notify_user(user, message, subject)
        +notify_event_cancelled(event, reg_repo, user_repo)
    }

    class EventSubject {
        -list _observers
        +attach(observer)
        +notify(user, message, subject)
    }

    class EventObserver {
        <<abstract>>
        +update(user, message, subject)*
    }

    class InAppAlertObserver {
        -notification_repo
        +update(user, message, subject)
    }

    class EmailAlertObserver {
        -email_port
        +update(user, message, subject)
    }

    class EmailPort {
        <<abstract>>
        +send_email(recipient_email, subject, body)*
    }

    class EmailGatewayAdapter {
        -external_client
        +send_email(recipient_email, subject, body)
    }

    class ExternalMailerClient {
        +dispatch(to_addr, header, content)
    }

    User "1" --> "*" Event : organizes
    User "1" --> "*" Registration : books
    Event "1" --> "*" Registration : has
    User "1" --> "*" Notification : receives

    ReportService ..> ExporterFactory : uses
    ExporterFactory ..> ReportExporter : creates
    ReportExporter <|-- CsvReportExporter
    ReportExporter <|-- JsonReportExporter

    NotificationService *-- EventSubject : owns
    EventSubject o-- EventObserver : notifies
    EventObserver <|-- InAppAlertObserver
    EventObserver <|-- EmailAlertObserver
    EmailAlertObserver --> EmailPort : uses
    EmailPort <|-- EmailGatewayAdapter
    EmailGatewayAdapter --> ExternalMailerClient : adapts
```

Exported diagram image: ![UML Class Diagram](uml_class_diagram.svg)

---

## 2. Design Patterns Justification

### 1) Factory Method (Creational)
- **Where it lives:** `ExporterFactory`, `ReportExporter`, `CsvReportExporter`, `JsonReportExporter` in `app/services/patterns/exporter_factory.py` (used by `ReportService.export_report()` in `app/services/report_service.py`).
- **Problem it solves in our code:** Previously, `ReportService.export_report()` contained format-specific `if/else` serialization logic (`csv.DictWriter` vs `json.dumps`). Extracting creation into `ExporterFactory.create(fmt)` keeps `ReportService` focused on gathering report data and lets us add a new format (e.g., Markdown or PDF) by adding one subclass without modifying `ReportService`.
- **Rejected alternative:** Keeping an `if/elif/else` chain directly inside `ReportService.export_report()`. Rejected because it mixes report aggregation with file-format serialization and violates the Open/Closed Principle as formats grow.

### 2) Adapter (Structural)
- **Where it lives:** `EmailPort`, `ExternalMailerClient`, and `EmailGatewayAdapter` in `app/services/patterns/email_adapter.py` (wired in `app/routes/web_routes.py`).
- **Problem it solves in our code:** Our notification layer expects `send_email(recipient_email, subject, body)`, whereas an external mailer client (`ExternalMailerClient`) exposes `dispatch(to_addr, header, content)`. `EmailGatewayAdapter` bridges that signature mismatch so `NotificationService` and `EmailAlertObserver` never depend on third-party SDK parameter names.
- **Rejected alternative:** Calling `ExternalMailerClient.dispatch(...)` directly inside `NotificationService`. Rejected because changing mail providers (e.g., to SMTP or SendGrid) would require editing business logic and rewriting service unit tests.

### 3) Observer (Behavioral)
- **Where it lives:** `EventSubject`, `EventObserver`, `InAppAlertObserver`, and `EmailAlertObserver` in `app/services/patterns/event_observer.py` (used by `NotificationService` in `app/services/notification_service.py`).
- **Problem it solves in our code:** Registration and event cancellation need to trigger multiple independent side-effects (saving an in-app SQLite notification AND sending an email alert). `EventSubject` broadcasts updates to attached observers so new channels (like SMS or webhook alerts) can be attached without touching `NotificationService.notify_user()`.
- **Rejected alternative:** Hardcoding every delivery channel sequentially inside `NotificationService.notify_user()` or `web_routes.py`. Rejected because each new notification channel would force edits to core service/route code.
