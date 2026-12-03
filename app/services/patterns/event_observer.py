from abc import ABC, abstractmethod

from app.models.notification import Notification


class EventObserver(ABC):
    """Observer interface notified when a campus event action occurs."""

    @abstractmethod
    def update(self, user, message, subject="RUET EventHub Alert"):
        """Handle a notification event for a single user."""


class InAppAlertObserver(EventObserver):
    """Persists an in-app notification record into SQLite."""

    def __init__(self, notification_repo):
        self.notification_repo = notification_repo

    def update(self, user, message, subject="RUET EventHub Alert"):
        notification = Notification(user_id=user.id, message=message)
        return self.notification_repo.create(notification)


class EmailAlertObserver(EventObserver):
    """Dispatches an email alert through an EmailPort / adapter."""

    def __init__(self, email_port):
        self.email_port = email_port

    def update(self, user, message, subject="RUET EventHub Alert"):
        self.email_port.send_email(user.email, subject, message)
        return None


class EventSubject:
    """Subject maintaining observers and broadcasting event alerts."""

    def __init__(self):
        self._observers = []

    def attach(self, observer):
        self._observers.append(observer)

    def notify(self, user, message, subject="RUET EventHub Alert"):
        results = []
        for observer in self._observers:
            results.append(observer.update(user, message, subject=subject))
        return results
