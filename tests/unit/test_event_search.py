from unittest.mock import MagicMock

from app.services.event_service import EventService


def test_list_events_passes_trimmed_query_to_repository():
    event_repo = MagicMock()
    event_repo.list_all.return_value = []

    service = EventService(event_repo)
    service.list_events(query="  robotics  ")

    event_repo.list_all.assert_called_once_with(query="robotics")


def test_events_page_filters_by_query_string(client):
    client.post(
        "/register",
        data={
            "name": "Org",
            "email": "search_org@ruet.ac.bd",
            "password": "pw",
            "role": "organizer",
        },
    )
    client.post(
        "/login",
        data={"email": "search_org@ruet.ac.bd", "password": "pw"},
    )
    client.post(
        "/events",
        data={
            "title": "Robotics Fair",
            "event_date": "2026-12-20",
            "venue": "Lawn",
            "capacity": "20",
        },
    )
    client.post(
        "/events",
        data={
            "title": "Poetry Night",
            "event_date": "2026-12-21",
            "venue": "Hall",
            "capacity": "30",
        },
    )

    res = client.get("/events?q=robot")
    assert res.status_code == 200
    assert b"Robotics Fair" in res.data
    assert b"Poetry Night" not in res.data
