import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.utils.dependencies import get_current_active_user

client = TestClient(app)

def test_insight_unauthenticated():
    response = client.get("/api/v1/chat/insights/")
    assert response.status_code == 401

def test_insight_authenticated(monkeypatch):
    # Giả lập user và service trả về dữ liệu mẫu
    class DummyUser:
        user_id = "00000000-0000-0000-0000-000000000001"

    def fake_get_current_active_user():
        return DummyUser()

    def fake_get_chat_insights(user_id, db):
        return {
            'total_messages': 10,
            'active_days': 2,
            'chat_frequency': [{'date': '2024-04-20', 'count': 5}, {'date': '2024-04-21', 'count': 5}],
            'top_keywords': [{'keyword': 'protein', 'count': 3}],
            'topics': None,
            'milestones': None
        }

    app.dependency_overrides[get_current_active_user] = fake_get_current_active_user
    monkeypatch.setattr("app.routes.chat_insight.get_chat_insights", fake_get_chat_insights)
    response = client.get("/api/v1/chat/insights/")

    app.dependency_overrides.clear()

    assert response.status_code == 200
    data = response.json()
    assert data['total_messages'] == 10
    assert data['active_days'] == 2
    assert data['top_keywords'][0]['keyword'] == 'protein'
