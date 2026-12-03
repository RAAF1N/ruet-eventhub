import csv
import io
import json

REPORT_COLUMNS = ["event_id", "title", "status", "registered", "capacity", "remaining"]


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
        clean_fmt = (fmt or "csv").lower()
        if clean_fmt not in ("csv", "json"):
            raise ValueError(f"Unsupported export format: {fmt}")

        summary = self.build_summary(user)
        if clean_fmt == "json":
            return json.dumps(summary, indent=2), "application/json"

        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=REPORT_COLUMNS)
        writer.writeheader()
        writer.writerows(summary)
        return output.getvalue(), "text/csv"
