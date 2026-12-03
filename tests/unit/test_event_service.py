from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from app.models.event import Event
from app.services.event_service import EventService


def _organizer(user_id=1):
    return SimpleNamespace(id=user_id, role="organizer")


def _student(user_id=2):
    return SimpleNamespace(id=user_id, role="student")


def test_organizer_can_create_event():
    event_repo = MagicMock()
    event_repo.create.side_effect = lambda event: event

    service = EventService(event_repo)
    event = service.create_event(_organizer(), "AI Workshop", "2026-12-20", "CSE Seminar", 50)

    assert event.title == "AI Workshop"
    assert event.event_date == "2026-12-20"
    assert event.venue == "CSE Seminar"
    assert event.capacity == 50
    assert event.status == "active"
    assert event.organizer_id == 1
    event_repo.create.assert_called_once()


def test_student_cannot_create_event():
    event_repo = MagicMock()
    service = EventService(event_repo)

    with pytest.raises(PermissionError, match="Only organizers"):
        service.create_event(_student(), "AI Workshop", "2026-12-20", "CSE Seminar", 50)

    event_repo.create.assert_not_called()


def test_create_event_rejects_non_positive_capacity():
    event_repo = MagicMock()
    service = EventService(event_repo)

    with pytest.raises(ValueError, match="Capacity must be positive"):
        service.create_event(_organizer(), "AI Workshop", "2026-12-20", "CSE Seminar", 0)

    event_repo.create.assert_not_called()


def test_organizer_can_cancel_own_event():
    stored_event = Event(
        id=10,
        title="AI Workshop",
        event_date="2026-12-20",
        venue="CSE Seminar",
        capacity=50,
        status="active",
        organizer_id=1,
    )
    event_repo = MagicMock()
    event_repo.get_by_id.return_value = stored_event
    event_repo.save.side_effect = lambda event: event

    service = EventService(event_repo)
    updated = service.cancel_event(_organizer(1), 10)

    assert updated.status == "cancelled"
    event_repo.save.assert_called_once_with(stored_event)


def test_student_or_other_organizer_cannot_cancel_event():
    stored_event = Event(
        id=10,
        title="AI Workshop",
        event_date="2026-12-20",
        venue="CSE Seminar",
        capacity=50,
        status="active",
        organizer_id=1,
    )
    event_repo = MagicMock()
    event_repo.get_by_id.return_value = stored_event

    service = EventService(event_repo)
    with pytest.raises(PermissionError):
        service.cancel_event(_organizer(99), 10)

    event_repo.save.assert_not_called()


def test_list_events_returns_repo_results():
    event_repo = MagicMock()
    event_repo.list_all.return_value = ["e1", "e2"]

    service = EventService(event_repo)
    assert service.list_events() == ["e1", "e2"]


def test_cancel_already_cancelled_event_raises_error():
    cancelled_event = Event(
        id=10,
        title="AI Workshop",
        event_date="2026-12-20",
        venue="CSE Seminar",
        capacity=50,
        status="cancelled",
        organizer_id=1,
    )
    event_repo = MagicMock()
    event_repo.get_by_id.return_value = cancelled_event

    service = EventService(event_repo)
    with pytest.raises(ValueError, match="already cancelled"):
        service.cancel_event(_organizer(1), 10)

    event_repo.save.assert_not_called()
