from app.extensions import db
from app.models.event import Event


class EventRepository:
    """Data-access layer for Event records."""

    def list_all(self, query=None):
        stmt = Event.query
        if query:
            stmt = stmt.filter(Event.title.ilike(f"%{query}%"))
        return stmt.order_by(Event.id.desc()).all()

    def get_by_id(self, event_id):
        return db.session.get(Event, event_id)

    def create(self, event):
        db.session.add(event)
        db.session.commit()
        return event

    def save(self, event):
        db.session.add(event)
        db.session.commit()
        return event
