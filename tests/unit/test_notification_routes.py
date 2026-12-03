def _login(client, email, role):
    client.post(
        "/register",
        data={"name": role.title(), "email": email, "password": "pw", "role": role},
    )
    client.post("/login", data={"email": email, "password": "pw"})


def test_student_receives_notification_on_registration_and_cancellation(client):
    _login(client, "org@ruet.ac.bd", "organizer")
    client.post(
        "/events",
        data={
            "title": "Cloud Talk",
            "event_date": "2026-12-26",
            "venue": "Room 202",
            "capacity": "20",
        },
    )
    client.post("/logout")

    _login(client, "stu@ruet.ac.bd", "student")
    client.post("/events/1/register")

    notif_res = client.get("/notifications")
    assert notif_res.status_code == 200
    assert b"Registered for: Cloud Talk" in notif_res.data
    client.post("/logout")

    # Organizer cancels event -> student gets cancellation notification
    client.post("/login", data={"email": "org@ruet.ac.bd", "password": "pw"})
    client.post("/events/1/cancel")
    client.post("/logout")

    client.post("/login", data={"email": "stu@ruet.ac.bd", "password": "pw"})
    notif_res2 = client.get("/notifications")
    assert b"Event cancelled: Cloud Talk" in notif_res2.data
