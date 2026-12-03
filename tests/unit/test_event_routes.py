def _register_and_login(client, email, role):
    client.post(
        "/register",
        data={"name": "Test User", "email": email, "password": "pw", "role": role},
    )
    client.post("/login", data={"email": email, "password": "pw"})


def test_organizer_creates_and_cancels_event_via_web(client):
    _register_and_login(client, "org@ruet.ac.bd", "organizer")

    create_res = client.post(
        "/events",
        data={
            "title": "Robotics Fair",
            "event_date": "2026-12-25",
            "venue": "Central Auditorium",
            "capacity": "100",
        },
        follow_redirects=True,
    )
    assert create_res.status_code == 200
    assert b"Robotics Fair" in create_res.data
    assert b"active" in create_res.data

    cancel_res = client.post("/events/1/cancel", follow_redirects=True)
    assert cancel_res.status_code == 200
    assert b"cancelled" in cancel_res.data


def test_student_cannot_create_event_via_web(client):
    _register_and_login(client, "stu@ruet.ac.bd", "student")

    res = client.post(
        "/events",
        data={
            "title": "Hackathon",
            "event_date": "2026-12-28",
            "venue": "Auditorium",
            "capacity": "40",
        },
        follow_redirects=True,
    )
    assert res.status_code == 200
    assert b"Only organizers" in res.data
    assert b"Hackathon" not in res.data
