from app.models.event import Event


class EventService:
    """Business logic for creating, listing, and cancelling campus events."""

    def __init__(self, event_repo):
        self.event_repo = event_repo

    @staticmethod
    def _require_organizer(user, message="Only organizers can manage events"):
        if user is None or user.role != "organizer":
            raise PermissionError(message)

    def list_events(self, query=None):
        clean_query = (query or "").strip() or None
        return self.event_repo.list_all(query=clean_query)

    def get_event(self, event_id):
        return self.event_repo.get_by_id(event_id)

    def create_event(self, user, title, event_date, venue, capacity):
        self._require_organizer(user, "Only organizers can create events")

        clean_title = (title or "").strip()
        clean_date = (event_date or "").strip()
        clean_venue = (venue or "").strip()
        if not clean_title or not clean_date or not clean_venue:
            raise ValueError("Title, date, and venue are required")

        try:
            parsed_capacity = int(capacity)
        except (TypeError, ValueError) as exc:
            raise ValueError("Capacity must be a positive integer") from exc
        if parsed_capacity <= 0:
            raise ValueError("Capacity must be positive")

        event = Event(
            title=clean_title,
            event_date=clean_date,
            venue=clean_venue,
            capacity=parsed_capacity,
            status="active",
            organizer_id=user.id,
        )
        return self.event_repo.create(event)

    def cancel_event(self, user, event_id):
        self._require_organizer(user, "Only the event organizer can cancel this event")
        event = self.event_repo.get_by_id(event_id)
        if event is None:
            raise ValueError("Event not found")
        if event.organizer_id != user.id:
            raise PermissionError("Only the event organizer can cancel this event")
        if event.status == "cancelled":
            raise ValueError("Event is already cancelled")

        event.status = "cancelled"
        return self.event_repo.save(event)
