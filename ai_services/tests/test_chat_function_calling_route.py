from fastapi.testclient import TestClient

from app.main import app
from app.routes import chat as chat_routes
from app.routes.chat import get_services


class DummyChatService:
    async def answer_with_functions(self, query, user_context=None, user_id=None, user_token=None):
        return {
            "answer": "ok",
            "function_called": "get_progress_insight",
            "function_result": {
                "success": True,
                "token_seen": user_token,
                "user_id_seen": user_id,
                "user_context_user_id": (user_context or {}).get("user_id"),
            },
            "processing_time_ms": 12,
        }


class FailingChatService:
    async def answer_with_functions(self, query, user_context=None, user_id=None, user_token=None):
        raise RuntimeError("internal stack trace should not leak")


def test_function_calling_passes_bearer_token_to_service():
    async def fake_resolve_user_id(authorization):
        return "server-user-123" if authorization else None

    original_resolver = chat_routes._resolve_authenticated_user_id
    chat_routes._resolve_authenticated_user_id = fake_resolve_user_id
    app.dependency_overrides[get_services] = lambda: DummyChatService()
    client = TestClient(app)

    response = client.post(
        "/chat/function-calling",
        headers={"Authorization": "Bearer abc.def.ghi"},
        json={
            "query": "How is my progress this week?",
            "user_id": "spoofed-client-user",
            "user_context": {"user_id": "spoofed-context-user"},
        },
    )

    app.dependency_overrides.clear()
    chat_routes._resolve_authenticated_user_id = original_resolver

    assert response.status_code == 200
    payload = response.json()
    assert payload["function_called"] == "get_progress_insight"
    assert payload["function_result"]["token_seen"] == "abc.def.ghi"
    assert payload["function_result"]["user_id_seen"] == "server-user-123"
    assert payload["function_result"]["user_context_user_id"] == "server-user-123"


def test_function_calling_sanitizes_internal_errors():
    app.dependency_overrides[get_services] = lambda: FailingChatService()
    client = TestClient(app)

    response = client.post(
        "/chat/function-calling",
        json={"query": "Please help"},
    )

    app.dependency_overrides.clear()

    assert response.status_code == 500
    payload = response.json()
    assert payload["detail"] == "Failed to process query"
    assert "stack trace" not in payload["detail"].lower()


def test_chat_ask_rejects_whitespace_question():
    app.dependency_overrides[get_services] = lambda: DummyChatService()
    client = TestClient(app)

    response = client.post(
        "/chat/ask",
        json={"question": "   "},
    )

    app.dependency_overrides.clear()

    assert response.status_code == 400
    payload = response.json()
    assert payload["detail"] == "Question cannot be empty"