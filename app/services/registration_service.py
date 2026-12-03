from app.models.registration import Registration


class RegistrationService:
    """Business logic for student seat bookings and cancellations."""

    def __init__(self, registration_repo, event_repo):
        self.registration_repo = registration_repo
        self.event_repo = event_repo

    def register_student(self, user, event_id):
        if user is None or user.role != "student":
            raise PermissionError("Only students can register for events")

        event = self.event_repo.get_by_id(event_id)
        if event is None:
            raise ValueError("Event not found")
        if event.status != "active":
            raise ValueError("Event is not active")

        if self.registration_repo.get_confirmed(user.id, event_id) is not None:
            raise ValueError("Already registered for this event")

        booked = self.registration_repo.count_confirmed_for_event(event_id)
        if booked >= event.capacity:
            raise ValueError("Event is full")

        registration = Registration(user_id=user.id, event_id=event_id, status="confirmed")
        return self.registration_repo.create(registration)

    def cancel_registration(self, user, event_id):
        if user is None or user.role != "student":
            raise PermissionError("Only students can cancel registrations")

        registration = self.registration_repo.get_confirmed(user.id, event_id)
        if registration is None:
            raise ValueError("No active registration found")

        registration.status = "cancelled"
        return self.registration_repo.save(registration)
