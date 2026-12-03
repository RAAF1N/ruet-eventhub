from types import SimpleNamespace
from unittest.mock import MagicMock

from app.models.notification import Notification
from app.services.notification_service import NotificationService


def test_notify_user_saves_in_app_alert_and_calls_email_sender():
    notif_repo = MagicMock()
    notif_repo.create.side_effect = lambda item: item
    email_sender = MagicMock()
    user = SimpleNamespace(id=3, email="rafin@ruet.ac.bd")

    service = NotificationService(notif_repo, email_sender=email_sender)
    result = service.notify_user(user, "Registered for: AI Workshop")

    assert isinstance(result, Notification)
    assert result.user_id == 3
    assert result.message == "Registered for: AI Workshop"
    notif_repo.create.assert_called_once()
    email_sender.send_email.assert_called_once_with(
        "rafin@ruet.ac.bd",
        "RUET EventHub Alert",
        "Registered for: AI Workshop",
    )


def test_notify_many_notifies_each_user_with_mocked_repo():
    notif_repo = MagicMock()
    notif_repo.create.side_effect = lambda item: item
    email_sender = MagicMock()
    users = [
        SimpleNamespace(id=1, email="a@ruet.ac.bd"),
        SimpleNamespace(id=2, email="b@ruet.ac.bd"),
    ]

    service = NotificationService(notif_repo, email_sender=email_sender)
    results = service.notify_users(users, "Event cancelled: AI Workshop")

    assert len(results) == 2
    assert notif_repo.create.call_count == 2
    assert email_sender.send_email.call_count == 2


def test_list_for_user_delegates_to_repository():
    notif_repo = MagicMock()
    notif_repo.list_by_user.return_value = ["n1"]

    service = NotificationService(notif_repo)
    assert service.list_for_user(3) == ["n1"]
    notif_repo.list_by_user.assert_called_once_with(3)
