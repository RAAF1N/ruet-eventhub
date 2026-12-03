from app.models.event import Event


class EventService:
    """Business logic for creating, listing, and cancelling campus events."""

    def __init__(self, event_repo):
        self.event_repo = event_repo

    def list_events(self):
        return self.event_repo.list_all()

    def get_event(self, event_id):
        return self.event_repo.get_by_id(event_id)

    def create_event(self, user, title, event_date, venue, capacity):
        if user is None or user.role != "organizer":
            raise PermissionError("Only organizers can create events")
        if int(capacity) <= 0:
            raise ValueError("Capacity must be positive")

        event = Event(
            title=title.strip(),
            event_date=event_date.strip(),
            venue=venue.strip(),
            capacity=int(capacity),
            status="active",
            organizer_id=user.id,
        )
        return self.event_repo.create(event)

    def cancel_event(self, user, event_id):
        event = self.event_repo.get_by_id(event_id)
        if event is None:
            raise ValueError("Event not found")
        if user is None or user.role != "organizer" or event.organizer_id != user.id:
            raise PermissionError("Only the event organizer can cancel this event")

        event.status = "cancelled"
        return self.event_repo.save(event)
