from app.extensions import db


class Event(db.Model):
    __tablename__ = "events"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    event_date = db.Column(db.String(30), nullable=False)
    venue = db.Column(db.String(120), nullable=False)
    capacity = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="active")
    organizer_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
