from sqlalchemy import select

from app.models.researcher import Researcher


def test_register_hashes_password_and_returns_jwt(client, db_session):
    payload = {
        "fullName": "Dr. Ananya Rao",
        "email": "Ananya.Rao@University.edu",
        "institutionName": "State Institute of Technology",
        "department": "Computer Science",
        "researchArea": "Natural Language Processing",
        "password": "StrongPassword123!",
        "confirmPassword": "StrongPassword123!",
    }
    resp = client.post("/api/auth/researcher/register", json=payload)
    assert resp.status_code == 201
    data = resp.json()
    assert data["token"]
    assert data["user"]["email"] == "ananya.rao@university.edu"
    assert data["isMock"] is False

    # Verify plain-text password is never stored.
    stored = db_session.scalar(select(Researcher).where(Researcher.email == "ananya.rao@university.edu"))
    assert stored is not None
    assert stored.password_hash != payload["password"]
    assert stored.password_hash.startswith("$2")


def test_register_duplicate_email_returns_409(client):
    payload = {
        "fullName": "Dr. One",
        "email": "dup@university.edu",
        "institutionName": "Uni A",
        "department": "CS",
        "researchArea": "AI",
        "password": "StrongPassword123!",
        "confirmPassword": "StrongPassword123!",
    }
    assert client.post("/api/auth/researcher/register", json=payload).status_code == 201
    resp2 = client.post("/api/auth/researcher/register", json=payload)
    assert resp2.status_code == 409


def test_register_validation_errors(client):
    mismatch = {
        "fullName": "Dr. Two",
        "email": "two@university.edu",
        "institutionName": "Uni B",
        "department": "CS",
        "researchArea": "AI",
        "password": "StrongPassword123!",
        "confirmPassword": "DifferentPassword123!",
    }
    assert client.post("/api/auth/researcher/register", json=mismatch).status_code == 422


def test_login_valid_and_invalid_credentials(client):
    client.post(
        "/api/auth/researcher/register",
        json={
            "fullName": "Dr. Login",
            "email": "login@university.edu",
            "institutionName": "Uni C",
            "department": "Data Science",
            "researchArea": "IR",
            "password": "CorrectPassword99!",
            "confirmPassword": "CorrectPassword99!",
        },
    )

    ok = client.post(
        "/api/auth/researcher/login",
        json={"email": "login@university.edu", "password": "CorrectPassword99!"},
    )
    assert ok.status_code == 200
    assert ok.json()["token"]

    bad_pw = client.post(
        "/api/auth/researcher/login",
        json={"email": "login@university.edu", "password": "WrongPassword"},
    )
    assert bad_pw.status_code == 401

    bad_email = client.post(
        "/api/auth/researcher/login",
        json={"email": "missing@university.edu", "password": "CorrectPassword99!"},
    )
    assert bad_email.status_code == 401


def test_logout_revokes_token_and_blocks_protected_routes(client):
    reg = client.post(
        "/api/auth/researcher/register",
        json={
            "fullName": "Dr. Logout",
            "email": "logout@university.edu",
            "institutionName": "Uni D",
            "department": "AI",
            "researchArea": "ML",
            "password": "StrongPassword123!",
            "confirmPassword": "StrongPassword123!",
        },
    )
    headers = {"Authorization": f"Bearer {reg.json()['token']}"}

    assert client.get("/api/auth/researcher/me", headers=headers).status_code == 200
    assert client.post("/api/auth/researcher/logout", headers=headers).status_code == 200
    assert client.get("/api/auth/researcher/me", headers=headers).status_code == 401
