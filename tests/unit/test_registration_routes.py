def _login_as(client, email, role):
    client.post(
        "/register",
        data={"name": role.title(), "email": email, "password": "pw", "role": role},
    )
    client.post("/login", data={"email": email, "password": "pw"})


def test_student_registers_and_cancels_seat_via_web(client):
    _login_as(client, "org@ruet.ac.bd", "organizer")
    client.post(
        "/events",
        data={
            "title": "Code Jam",
            "event_date": "2026-12-21",
            "venue": "Lab 1",
            "capacity": "2",
        },
    )
    client.post("/logout")

    _login_as(client, "s1@ruet.ac.bd", "student")
    book_res = client.post("/events/1/register", follow_redirects=True)
    assert book_res.status_code == 200
    assert b"Registration confirmed" in book_res.data
    assert b"1 / 2" in book_res.data

    cancel_res = client.post("/events/1/unregister", follow_redirects=True)
    assert cancel_res.status_code == 200
    assert b"Registration cancelled" in cancel_res.data
    assert b"0 / 2" in cancel_res.data
