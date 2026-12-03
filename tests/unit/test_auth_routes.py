def test_register_and_login_flow(client):
    reg_res = client.post(
        "/register",
        data={
            "name": "Rafin",
            "email": "rafin@ruet.ac.bd",
            "password": "mypassword",
            "role": "student",
        },
        follow_redirects=True,
    )
    assert reg_res.status_code == 200
    assert b"Registration successful" in reg_res.data

    login_res = client.post(
        "/login",
        data={"email": "rafin@ruet.ac.bd", "password": "mypassword"},
        follow_redirects=True,
    )
    assert login_res.status_code == 200
    assert b"Rafin" in login_res.data


def test_login_fails_with_wrong_password(client):
    client.post(
        "/register",
        data={
            "name": "Rafin",
            "email": "rafin@ruet.ac.bd",
            "password": "mypassword",
            "role": "student",
        },
    )

    res = client.post(
        "/login",
        data={"email": "rafin@ruet.ac.bd", "password": "wrong"},
        follow_redirects=True,
    )
    assert res.status_code == 200
    assert b"Invalid email or password" in res.data


def test_logout_clears_session(client):
    client.post(
        "/register",
        data={
            "name": "Rafin",
            "email": "rafin@ruet.ac.bd",
            "password": "mypassword",
            "role": "organizer",
        },
    )
    client.post(
        "/login",
        data={"email": "rafin@ruet.ac.bd", "password": "mypassword"},
    )

    logout_res = client.post("/logout", follow_redirects=True)
    assert logout_res.status_code == 200
    assert b"Logged out" in logout_res.data
