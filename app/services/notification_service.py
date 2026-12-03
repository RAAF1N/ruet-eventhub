from app.models.notification import Notification


class NotificationService:
    """Business logic for storing in-app notifications and sending email alerts."""

    def __init__(self, notification_repo, email_sender=None):
        self.notification_repo = notification_repo
        self.email_sender = email_sender

    def notify_user(self, user, message, subject="RUET EventHub Alert"):
        notification = Notification(user_id=user.id, message=message)
        saved = self.notification_repo.create(notification)
        if self.email_sender is not None:
            self.email_sender.send_email(user.email, subject, message)
        return saved

    def notify_users(self, users, message, subject="RUET EventHub Alert"):
        return [self.notify_user(user, message, subject=subject) for user in users]

    def notify_event_cancelled(self, event, registration_repo, user_repo):
        user_ids = registration_repo.list_confirmed_user_ids_for_event(event.id)
        users = [u for u in (user_repo.get_by_id(uid) for uid in user_ids) if u is not None]
        return self.notify_users(users, f"Event cancelled: {event.title}")

    def list_for_user(self, user_id):
        return self.notification_repo.list_by_user(user_id)
