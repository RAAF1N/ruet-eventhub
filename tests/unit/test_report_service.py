import json
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from app.models.event import Event
from app.services.report_service import ReportService


def _organizer():
    return SimpleNamespace(id=1, role="organizer")


def _student():
    return SimpleNamespace(id=2, role="student")


def test_build_summary_computes_registered_and_remaining_seats():
    event_repo = MagicMock()
    event_repo.list_all.return_value = [
        Event(
            id=1,
            title="AI Talk",
            event_date="2026-12-20",
            venue="CSE 301",
            capacity=50,
            status="active",
            organizer_id=1,
        )
    ]
    reg_repo = MagicMock()
    reg_repo.count_confirmed_for_event.return_value = 12

    service = ReportService(event_repo, reg_repo)
    summary = service.build_summary(_organizer())

    assert summary == [
        {
            "event_id": 1,
            "title": "AI Talk",
            "status": "active",
            "registered": 12,
            "capacity": 50,
            "remaining": 38,
        }
    ]


def test_student_cannot_view_reports():
    service = ReportService(MagicMock(), MagicMock())
    with pytest.raises(PermissionError, match="Only organizers"):
        service.build_summary(_student())


def test_export_report_supports_csv_and_json():
    event_repo = MagicMock()
    event_repo.list_all.return_value = [
        Event(
            id=1,
            title="AI Talk",
            event_date="2026-12-20",
            venue="CSE 301",
            capacity=10,
            status="active",
            organizer_id=1,
        )
    ]
    reg_repo = MagicMock()
    reg_repo.count_confirmed_for_event.return_value = 3

    service = ReportService(event_repo, reg_repo)

    csv_text, csv_mime = service.export_report(_organizer(), "csv")
    assert csv_mime == "text/csv"
    assert "event_id,title,status,registered,capacity,remaining" in csv_text
    assert "1,AI Talk,active,3,10,7" in csv_text

    json_text, json_mime = service.export_report(_organizer(), "json")
    assert json_mime == "application/json"
    parsed = json.loads(json_text)
    assert parsed[0]["remaining"] == 7
