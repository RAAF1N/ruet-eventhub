def _login(client, email, role):
    client.post(
        "/register",
        data={"name": role.title(), "email": email, "password": "pw", "role": role},
    )
    client.post("/login", data={"email": email, "password": "pw"})


def test_organizer_can_view_and_export_reports(client):
    _login(client, "org@ruet.ac.bd", "organizer")
    client.post(
        "/events",
        data={
            "title": "Tech Fest",
            "event_date": "2026-12-29",
            "venue": "Auditorium",
            "capacity": "25",
        },
    )

    page_res = client.get("/reports")
    assert page_res.status_code == 200
    assert b"Tech Fest" in page_res.data

    csv_res = client.get("/reports/export?format=csv")
    assert csv_res.status_code == 200
    assert b"Tech Fest" in csv_res.data
    assert "text/csv" in csv_res.content_type

    json_res = client.get("/reports/export?format=json")
    assert json_res.status_code == 200
    assert b"Tech Fest" in json_res.data


def test_student_blocked_from_reports_page(client):
    _login(client, "stu@ruet.ac.bd", "student")
    res = client.get("/reports", follow_redirects=True)
    assert res.status_code == 200
    assert b"Only organizers" in res.data
