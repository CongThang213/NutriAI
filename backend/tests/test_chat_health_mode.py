from datetime import date

from fastapi.testclient import TestClient

from app.main import app
from app.utils.dependencies import get_current_active_user
from app.database import get_db


client = TestClient(app)


class DummyUser:
    user_id = "00000000-0000-0000-0000-000000000001"


def override_current_user():
    return DummyUser()


def override_get_db():
    yield object()


def setup_module(module):
    app.dependency_overrides[get_current_active_user] = override_current_user
    app.dependency_overrides[get_db] = override_get_db


def teardown_module(module):
    app.dependency_overrides.clear()


def test_update_health_status(monkeypatch):
    monkeypatch.setattr("app.routes.chat.set_user_health_status", lambda db, user_id, health_status: health_status)

    response = client.patch(
        "/api/v1/chat/health-status",
        json={"health_status": "recovery"},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["health_status"] == "recovery"


def test_water_summary(monkeypatch):
    monkeypatch.setattr(
        "app.routes.chat.get_water_summary",
        lambda db, user_id: {
            "date": date(2026, 4, 26),
            "total_water_ml": 1200,
            "daily_target_ml": 2000,
            "completion_percent": 60.0,
            "remaining_ml": 800,
            "status": "on_track",
            "notes": ["Keep sipping water"],
        },
    )

    response = client.get("/api/v1/chat/water-summary")

    assert response.status_code == 200
    data = response.json()
    assert data["total_water_ml"] == 1200
    assert data["status"] == "on_track"


def test_water_log_and_meal_suggestions(monkeypatch):
    monkeypatch.setattr(
        "app.routes.chat.add_water_log",
        lambda db, user_id, amount_ml, logged_at: {
            "success": True,
            "total_water_ml": 1400,
            "daily_target_ml": 2000,
            "remaining_ml": 600,
            "message": "Logged",
        },
    )
    monkeypatch.setattr(
        "app.routes.chat.get_health_meal_suggestions",
        lambda db, user_id: {
            "health_status": "recovery",
            "priority": "gentle",
            "meals": ["cháo", "súp"],
            "notes": ["Ăn nhẹ, chia nhỏ bữa"],
        },
    )

    water_response = client.post(
        "/api/v1/chat/water-log",
        json={"amount_ml": 200},
    )
    meal_response = client.get("/api/v1/chat/health-meal-suggestions")

    assert water_response.status_code == 200
    assert water_response.json()["total_water_ml"] == 1400

    assert meal_response.status_code == 200
    assert meal_response.json()["priority"] == "gentle"