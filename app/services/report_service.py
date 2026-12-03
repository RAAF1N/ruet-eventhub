from app.services.patterns.exporter_factory import ExporterFactory


class ReportService:
    """Business logic for organizer attendance summary and export."""

    def __init__(self, event_repo, registration_repo):
        self.event_repo = event_repo
        self.registration_repo = registration_repo

    def build_summary(self, user):
        if user is None or user.role != "organizer":
            raise PermissionError("Only organizers can view reports")

        rows = []
        for event in self.event_repo.list_all():
            booked = self.registration_repo.count_confirmed_for_event(event.id)
            rows.append(
                {
                    "event_id": event.id,
                    "title": event.title,
                    "status": event.status,
                    "registered": booked,
                    "capacity": event.capacity,
                    "remaining": max(event.capacity - booked, 0),
                }
            )
        return rows

    def export_report(self, user, fmt="csv"):
        exporter = ExporterFactory.create(fmt)
        summary = self.build_summary(user)
        return exporter.export(summary)
