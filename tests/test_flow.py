
import pytest
import app as arena


@pytest.fixture
def client(tmp_path, monkeypatch):
    db_path = tmp_path / "flow_test.db"
    monkeypatch.setattr(arena, "DATABASE_PATH", str(db_path))
    arena.init_db()
    arena.app.config["TESTING"] = True

    with arena.app.test_client() as client:
        yield client


def register(client, email):
    return client.post("/api/auth/register", json={
        "name": "Test User",
        "email": email,
        "password": "Test12345"
    })


def test_complete_booking_journey(client):
    # Register and check login
    response = register(client, "flow@example.com")
    assert response.status_code == 201
    assert client.get("/api/auth/me").status_code == 200

    # Check available slots
    date = "2026-12-20"
    response = client.get(f"/api/courts/1/slots?date={date}")
    assert response.status_code == 200

    # Book a slot
    response = client.post("/api/bookings", json={
        "court_id": 1,
        "date": date,
        "start_hour": 10,
        "hours": 1
    })
    assert response.status_code == 201
    booking_id = response.json["id"]

    # Confirm slot is unavailable
    response = client.get(f"/api/courts/1/slots?date={date}")
    slot = next(s for s in response.json["slots"] if s["hour"] == 10)
    assert slot["available"] is False

    # Check my bookings
    response = client.get("/api/bookings/mine")
    assert response.status_code == 200
    assert response.json["count"] == 1

    # Cancel booking
    response = client.post(f"/api/bookings/{booking_id}/cancel")
    assert response.status_code == 200
    assert response.json["status"] == "cancelled"

    # Confirm slot is available again
    response = client.get(f"/api/courts/1/slots?date={date}")
    slot = next(s for s in response.json["slots"] if s["hour"] == 10)
    assert slot["available"] is True

    # Logout and check access is denied
    assert client.post("/api/auth/logout").status_code == 200
    assert client.get("/api/bookings/mine").status_code == 401


def test_customer_cannot_cancel_another_users_booking(client):
    date = "2026-12-21"

    register(client, "owner@example.com")

    response = client.post("/api/bookings", json={
        "court_id": 1,
        "date": date,
        "start_hour": 10,
        "hours": 1
    })
    assert response.status_code == 201
    booking_id = response.json["id"]

    # Log in as another customer
    client.post("/api/auth/logout")
    register(client, "other@example.com")

    response = client.post(f"/api/bookings/{booking_id}/cancel")
    assert response.status_code == 403
