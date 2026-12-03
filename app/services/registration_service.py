from app.models.registration import Registration


class RegistrationService:
    """Business logic for student seat bookings and cancellations."""

    def __init__(self, registration_repo, event_repo):
        self.registration_repo = registration_repo
        self.event_repo = event_repo

    @staticmethod
    def _require_student(user, message="Only students can manage registrations"):
        if user is None or user.role != "student":
            raise PermissionError(message)

    def remaining_seats(self, event):
        booked = self.registration_repo.count_confirmed_for_event(event.id)
        return max(event.capacity - booked, 0)

    def register_student(self, user, event_id):
        self._require_student(user, "Only students can register for events")

        event = self.event_repo.get_by_id(event_id)
        if event is None:
            raise ValueError("Event not found")
        if event.status != "active":
            raise ValueError("Event is not active")

        if self.registration_repo.get_confirmed(user.id, event_id) is not None:
            raise ValueError("Already registered for this event")

        if self.remaining_seats(event) <= 0:
            raise ValueError("Event is full")

        registration = Registration(user_id=user.id, event_id=event_id, status="confirmed")
        return self.registration_repo.create(registration)

    def cancel_registration(self, user, event_id):
        self._require_student(user, "Only students can cancel registrations")

        registration = self.registration_repo.get_confirmed(user.id, event_id)
        if registration is None:
            raise ValueError("No active registration found")

        registration.status = "cancelled"
        return self.registration_repo.save(registration)
