from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from app.models.event import Event
from app.models.registration import Registration
from app.services.registration_service import RegistrationService


def _student(user_id=2):
    return SimpleNamespace(id=user_id, role="student")


def _organizer(user_id=1):
    return SimpleNamespace(id=user_id, role="organizer")


def _active_event(event_id=10, capacity=2):
    return Event(
        id=event_id,
        title="AI Seminar",
        event_date="2026-12-22",
        venue="CSE 301",
        capacity=capacity,
        status="active",
        organizer_id=1,
    )


def test_student_can_register_when_seats_available():
    reg_repo = MagicMock()
    reg_repo.get_confirmed.return_value = None
    reg_repo.count_confirmed_for_event.return_value = 1
    reg_repo.create.side_effect = lambda reg: reg

    event_repo = MagicMock()
    event_repo.get_by_id.return_value = _active_event(capacity=2)

    service = RegistrationService(reg_repo, event_repo)
    reg = service.register_student(_student(), 10)

    assert reg.user_id == 2
    assert reg.event_id == 10
    assert reg.status == "confirmed"
    reg_repo.create.assert_called_once()


def test_organizer_cannot_register_as_student():
    service = RegistrationService(MagicMock(), MagicMock())
    with pytest.raises(PermissionError, match="Only students"):
        service.register_student(_organizer(), 10)


def test_register_fails_when_event_is_full():
    reg_repo = MagicMock()
    reg_repo.get_confirmed.return_value = None
    reg_repo.count_confirmed_for_event.return_value = 2

    event_repo = MagicMock()
    event_repo.get_by_id.return_value = _active_event(capacity=2)

    service = RegistrationService(reg_repo, event_repo)
    with pytest.raises(ValueError, match="Event is full"):
        service.register_student(_student(), 10)

    reg_repo.create.assert_not_called()


def test_register_blocks_duplicate_booking():
    reg_repo = MagicMock()
    reg_repo.get_confirmed.return_value = Registration(user_id=2, event_id=10, status="confirmed")

    event_repo = MagicMock()
    event_repo.get_by_id.return_value = _active_event(capacity=5)

    service = RegistrationService(reg_repo, event_repo)
    with pytest.raises(ValueError, match="Already registered"):
        service.register_student(_student(), 10)

    reg_repo.create.assert_not_called()


def test_register_rejects_cancelled_event():
    cancelled = _active_event(capacity=5)
    cancelled.status = "cancelled"

    event_repo = MagicMock()
    event_repo.get_by_id.return_value = cancelled

    service = RegistrationService(MagicMock(), event_repo)
    with pytest.raises(ValueError, match="Event is not active"):
        service.register_student(_student(), 10)


def test_student_can_cancel_confirmed_registration():
    existing = Registration(id=5, user_id=2, event_id=10, status="confirmed")
    reg_repo = MagicMock()
    reg_repo.get_confirmed.return_value = existing
    reg_repo.save.side_effect = lambda reg: reg

    service = RegistrationService(reg_repo, MagicMock())
    cancelled = service.cancel_registration(_student(), 10)

    assert cancelled.status == "cancelled"
    reg_repo.save.assert_called_once_with(existing)
