"""Tests for trusted proxy IP resolution, SlowAPI fallback, and 429 forwarding from AI chat."""

from types import SimpleNamespace

import pytest

from app import limiter as limiter_mod
from app.services import chat_service
from app.utils.security import create_access_token


def test_backend_get_client_ip_rejects_spoofed_headers(monkeypatch):
    monkeypatch.setattr(limiter_mod.settings, "TRUSTED_PROXY_IPS", "10.0.0.1")

    untrusted_req = SimpleNamespace(
        client=SimpleNamespace(host="203.0.113.50"),
        headers={"X-Real-IP": "1.2.3.4", "X-Forwarded-For": "5.6.7.8, 203.0.113.50"},
    )
    assert limiter_mod.get_client_ip(untrusted_req) == "203.0.113.50"

    trusted_real_ip_req = SimpleNamespace(
        client=SimpleNamespace(host="10.0.0.1"),
        headers={"X-Real-IP": "198.51.100.7", "X-Forwarded-For": "5.6.7.8, 198.51.100.7"},
    )
    assert limiter_mod.get_client_ip(trusted_real_ip_req) == "198.51.100.7"

    trusted_only_xff_req = SimpleNamespace(
        client=SimpleNamespace(host="10.0.0.1"),
        headers={"X-Forwarded-For": "5.6.7.8"},
    )
    assert limiter_mod.get_client_ip(trusted_only_xff_req) == "10.0.0.1"


def test_slowapi_has_in_memory_fallback_enabled():
    assert limiter_mod.limiter._in_memory_fallback_enabled is True


def test_chat_message_forwards_429_from_ai_service(client, test_user, monkeypatch):
    class Fake429Response:
        status_code = 429

        def json(self):
            return {"detail": "Bạn gửi tin nhắn quá nhanh. Vui lòng đợi 1 phút và thử lại."}

    class FakeAsyncClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, tb):
            return False

        async def post(self, *args, **kwargs):
            return Fake429Response()

    monkeypatch.setattr(chat_service.httpx, "AsyncClient", FakeAsyncClient)

    token = create_access_token({"sub": str(test_user.user_id)})
    resp = client.post(
        "/api/v1/chat/message",
        headers={"Authorization": f"Bearer {token}"},
        json={"question": "Phở bò có bao nhiêu calo?"},
    )
    assert resp.status_code == 429
    assert "quá nhanh" in resp.json()["detail"].lower()


def test_db_info_requires_admin(client, test_user, test_superuser):
    assert client.get("/db/info").status_code == 401

    user_token = create_access_token({"sub": str(test_user.user_id)})
    assert (
        client.get("/db/info", headers={"Authorization": f"Bearer {user_token}"}).status_code
        == 403
    )

    admin_token = create_access_token({"sub": str(test_superuser.user_id)})
    assert (
        client.get("/db/info", headers={"Authorization": f"Bearer {admin_token}"}).status_code
        == 200
    )
