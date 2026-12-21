"""
Integration tests for AI Chatbot & RAG API (Milestone M13).

Covers:
- Authentication enforcement (401 for unauthenticated requests)
- User data isolation (User A cannot view User B's chat history)
- GET /api/v1/chat/health
- GET /api/v1/chat/history (empty and with persisted data)
- GET /api/v1/chat/history/paginated
- GET /api/v1/chat/keywords
- POST /api/v1/chat/message (input validation and response structure)
"""

import pytest
from uuid import uuid4
from unittest.mock import AsyncMock, patch

from app.models.user import User
from app.models.chat_history import ChatHistory
from app.utils.security import create_access_token, get_password_hash


def _auth_header_for_user(user: User) -> dict:
    token = create_access_token(data={"sub": str(user.user_id), "email": user.email})
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def auth_headers(test_user):
    return _auth_header_for_user(test_user)


@pytest.fixture
def other_user(db_session):
    user = User(
        user_id=uuid4(),
        email="other_chat_user@example.com",
        password_hash=get_password_hash("OtherPass123"),
        is_active=True,
        is_admin=False,
    )
    db_session.add(user)
    db_session.commit()
    return user


@pytest.fixture
def other_headers(other_user):
    return _auth_header_for_user(other_user)


def test_chat_endpoints_require_auth(client):
    """All chat endpoints must reject unauthenticated requests with 401."""
    assert client.post("/api/v1/chat/message", json={"question": "Phở bò có bao nhiêu calo?"}).status_code == 401
    assert client.get("/api/v1/chat/history").status_code == 401
    assert client.get("/api/v1/chat/history/paginated").status_code == 401
    assert client.get("/api/v1/chat/keywords").status_code == 401
    assert client.get("/api/v1/chat/health").status_code == 401


def test_chat_health_endpoint(client, auth_headers):
    """GET /api/v1/chat/health returns chatbot service status."""
    res = client.get("/api/v1/chat/health", headers=auth_headers)
    assert res.status_code == 200
    data = res.json()
    assert "status" in data
    assert "ai_chatbot_status" in data


def test_chat_history_empty_for_new_user(client, auth_headers):
    """GET /api/v1/chat/history returns empty list for user with no chats."""
    res = client.get("/api/v1/chat/history", headers=auth_headers)
    assert res.status_code == 200
    assert res.json() == []


def test_chat_history_persistence_and_pagination(db_session, client, test_user, auth_headers):
    """ChatHistory persists in DB and returns properly in both list and paginated endpoints."""
    session_id = f"sess_{uuid4()}"
    h1 = ChatHistory(
        chat_id=uuid4(),
        user_id=test_user.user_id,
        session_id=session_id,
        message="Phở bò bao nhiêu calo?",
        response="Một tô phở bò có khoảng 450-550 kcal.",
        keywords=["phở", "bò", "calo"],
        ai_sources=[{"title": "Phở bò", "relevance_score": 0.85}],
        processing_time_ms=250,
    )
    h2 = ChatHistory(
        chat_id=uuid4(),
        user_id=test_user.user_id,
        session_id=session_id,
        message="Ức gà có bao nhiêu protein?",
        response="100g ức gà chứa khoảng 31g protein.",
        keywords=["ức gà", "protein"],
        ai_sources=[{"title": "Ức gà", "relevance_score": 0.90}],
        processing_time_ms=180,
    )
    db_session.add_all([h1, h2])
    db_session.commit()

    # List endpoint
    res = client.get("/api/v1/chat/history", headers=auth_headers)
    assert res.status_code == 200
    items = res.json()
    assert len(items) >= 2
    assert any(it["message"] == "Phở bò bao nhiêu calo?" for it in items)

    # Paginated endpoint
    res_page = client.get(f"/api/v1/chat/history/paginated?session_id={session_id}", headers=auth_headers)
    assert res_page.status_code == 200
    data = res_page.json()
    assert data["total"] == 2
    assert len(data["items"]) == 2


def test_chat_keywords_endpoint(db_session, client, test_user, auth_headers):
    """GET /api/v1/chat/keywords returns extracted keywords from chat history."""
    h = ChatHistory(
        chat_id=uuid4(),
        user_id=test_user.user_id,
        session_id="sess_kw",
        message="Giảm cân thì ăn gì?",
        response="Nên ăn thâm hụt calo và nhiều đạm.",
        keywords=["giảm cân", "đạm", "calo"],
        processing_time_ms=200,
    )
    db_session.add(h)
    db_session.commit()

    res = client.get("/api/v1/chat/keywords", headers=auth_headers)
    assert res.status_code == 200
    data = res.json()
    assert "keywords" in data
    kw_names = [k["keyword"] for k in data["keywords"]]
    assert any("giảm" in k or "đạm" in k or "calo" in k for k in kw_names)


def test_chat_user_isolation(db_session, client, test_user, other_user, auth_headers, other_headers):
    """User A's chat history is strictly isolated from User B."""
    h = ChatHistory(
        chat_id=uuid4(),
        user_id=test_user.user_id,
        session_id="sess_private",
        message="Bí mật của user A",
        response="Trả lời bí mật",
        keywords=["secret"],
        processing_time_ms=100,
    )
    db_session.add(h)
    db_session.commit()

    # User A sees 1 message
    res_a = client.get("/api/v1/chat/history", headers=auth_headers)
    assert len(res_a.json()) >= 1
    assert any(it["message"] == "Bí mật của user A" for it in res_a.json())

    # User B sees 0 messages
    res_b = client.get("/api/v1/chat/history", headers=other_headers)
    assert len(res_b.json()) == 0


def test_chat_message_validation(client, auth_headers):
    """POST /api/v1/chat/message rejects invalid questions."""
    # Empty question
    res = client.post("/api/v1/chat/message", json={"question": ""}, headers=auth_headers)
    assert res.status_code in [400, 422]

    # Missing question
    res = client.post("/api/v1/chat/message", json={}, headers=auth_headers)
    assert res.status_code == 422


@pytest.mark.asyncio
async def test_chat_message_success_flow(client, auth_headers):
    """POST /api/v1/chat/message successfully processes and stores a question."""
    from unittest.mock import MagicMock

    mock_ai_resp = MagicMock()
    mock_ai_resp.status_code = 200
    mock_ai_resp.json.return_value = {
        "answer": "Một tô phở bò (500g) có khoảng 450-550 kcal, giàu protein từ thịt bò.",
        "session_id": "test_session_abc",
        "sources": [{"title": "Phở bò dinh dưỡng", "relevance_score": 0.88}],
        "processing_time_ms": 150,
    }

    with patch("httpx.AsyncClient.post", new=AsyncMock(return_value=mock_ai_resp)):
        res = client.post(
            "/api/v1/chat/message",
            json={"question": "Phở bò có bao nhiêu calo?"},
            headers=auth_headers,
        )
        assert res.status_code == 201
        data = res.json()
        assert "answer" in data
        assert "phở bò" in data["answer"].lower()
        assert data["session_id"] == "test_session_abc"
        assert "keywords" in data
        assert "history_id" in data
