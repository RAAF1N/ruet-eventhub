from app.extensions import db
from app.models.notification import Notification


class NotificationRepository:
    """Data-access layer for Notification records."""

    def create(self, notification):
        db.session.add(notification)
        db.session.commit()
        return notification

    def list_by_user(self, user_id):
        return (
            Notification.query.filter_by(user_id=user_id)
            .order_by(Notification.id.desc())
            .all()
        )
