from app.extensions import db
from app.models.registration import Registration


class RegistrationRepository:
    """Data-access layer for Registration records."""

    def get_confirmed(self, user_id, event_id):
        return Registration.query.filter_by(
            user_id=user_id, event_id=event_id, status="confirmed"
        ).first()

    def count_confirmed_for_event(self, event_id):
        return Registration.query.filter_by(event_id=event_id, status="confirmed").count()

    def list_confirmed_user_ids_for_event(self, event_id):
        rows = Registration.query.filter_by(event_id=event_id, status="confirmed").all()
        return [row.user_id for row in rows]

    def list_confirmed_event_ids_for_user(self, user_id):
        rows = Registration.query.filter_by(user_id=user_id, status="confirmed").all()
        return {row.event_id for row in rows}

    def create(self, registration):
        db.session.add(registration)
        db.session.commit()
        return registration

    def save(self, registration):
        db.session.add(registration)
        db.session.commit()
        return registration
