
import pytest
import app as arena


@pytest.fixture
def client(tmp_path, monkeypatch):
    db_path = tmp_path / "test_arena.db"
    monkeypatch.setattr(arena, "DATABASE_PATH", str(db_path))
    arena.init_db()

    arena.app.config["TESTING"] = True

    with arena.app.test_client() as client:
        yield client


def register_user(client, email="test@example.com"):
    return client.post("/api/auth/register", json={
        "name": "Test User",
        "email": email,
        "password": "Test12345"
    })


def test_health_api(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json["status"] == "ok"


def test_register_user(client):
    response = register_user(client)
    assert response.status_code == 201
    assert response.json["user"]["email"] == "test@example.com"


def test_duplicate_registration(client):
    register_user(client)
    response = register_user(client)
    assert response.status_code == 409


def test_login_user(client):
    register_user(client)
    client.post("/api/auth/logout")

    response = client.post("/api/auth/login", json={
        "email": "test@example.com",
        "password": "Test12345"
    })

    assert response.status_code == 200


def test_current_user_requires_login(client):
    response = client.get("/api/auth/me")
    assert response.status_code == 401


def test_get_courts(client):
    response = client.get("/api/courts")
    assert response.status_code == 200
    assert response.json["count"] == 5


def test_inactive_court_not_found(client):
    response = client.get("/api/courts/6")
    assert response.status_code == 404


def test_logout(client):
    register_user(client)
    response = client.post("/api/auth/logout")
    assert response.status_code == 200
    assert client.get("/api/auth/me").status_code == 401

def test_quote_api(client):
    response = client.get(
        "/api/quote?court_id=1&date=2026-12-12&start_hour=18&hours=2"
    )

   

    assert response.status_code == 200
    data = response.json

    assert data["court_id"] == 1
    assert data["start_hour"] == 18
    assert data["hours"] == 2
    assert data["lines"] == [
        {"hour": 18, "rate": 1600},
        {"hour": 19, "rate": 1600}
    ]
    assert data["subtotal"] == 3200
    assert data["gst"] == 576
    assert data["total"] == 3776

def test_booking_ending_at_10_pm_is_allowed(client):
    register_user(client)

    response = client.post("/api/bookings", json={
        "court_id": 1,
        "date": "2026-12-14",
        "start_hour": 21,
        "hours": 1
    })

    assert response.status_code == 201


def test_cricket_net_gst_rounds_to_68(client):
    response = client.get(
        "/api/quote?court_id=5&date=2026-12-14&start_hour=19&hours=1"
    )
    assert response.status_code == 200
    assert response.json["gst"] == 68
