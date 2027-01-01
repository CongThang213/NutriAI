from fastapi.testclient import TestClient

from app.main import app
from app.routes.chat import get_services, require_chat_user
from app.routes.vision import require_vision_user


class FailingChatService:
    async def answer_with_functions(self, query, user_context=None, user_id=None, user_token=None):
        raise RuntimeError("unexpected internal failure")


def test_error_contract_http_exception_shape():
    app.dependency_overrides[require_chat_user] = lambda: "test-user"
    app.dependency_overrides[get_services] = lambda: FailingChatService()
    client = TestClient(app)

    response = client.post(
        "/chat/function-calling",
        json={"query": "trigger failure"},
    )

    app.dependency_overrides.clear()

    assert response.status_code == 500
    payload = response.json()
    assert payload["detail"] == "Failed to process query"
    assert payload["error"]["code"] == "HTTP_500"
    assert payload["error"]["path"] == "/chat/function-calling"


def test_error_contract_validation_error_shape():
    app.dependency_overrides[require_vision_user] = lambda: "test-user"
    client = TestClient(app)
    response = client.post("/vision/analyze")
    app.dependency_overrides.clear()

    assert response.status_code == 422
    payload = response.json()
    assert payload["detail"] == "Invalid request payload or query parameters"
    assert payload["error"]["code"] == "REQUEST_VALIDATION_ERROR"
    assert payload["error"]["path"] == "/vision/analyze"
    assert isinstance(payload["error"]["details"], list)