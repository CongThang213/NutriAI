import inspect
from types import SimpleNamespace

import httpx
import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from app.main import app
from app.routes import nutrition as nutrition_routes
from app.utils import auth as auth_utils
from app.utils import rate_limit


client = TestClient(app)


@pytest.mark.parametrize(
    "path",
    [
        "/vision/analyze",
        "/vision/calculate-nutrition",
        "/chat/ask",
        "/chat/rag?question=test",
        "/chat/with-vision",
        "/chat/function-calling",
        "/analytics/weekly-insights",
        "/analytics/goal-insights",
        "/analytics/nutrition-trend-insights",
    ],
)
def test_protected_endpoints_reject_anonymous_with_401(path):
    response = client.post(path)
    assert response.status_code == 401, f"{path} returned {response.status_code}"


@pytest.mark.parametrize(
    "path",
    [
        "/health",
        "/vision/health",
        "/chat/health",
        "/nutrition/health",
        "/analytics/health",
    ],
)
def test_health_endpoints_stay_public(path, monkeypatch):
    if path == "/nutrition/health":
        async def mock_backend_request(method, backend_path):
            assert method == "GET"
            assert backend_path == "/api/v1/nutrition/health"
            return {"status": "healthy"}

        monkeypatch.setattr(nutrition_routes, "_proxy_backend_request", mock_backend_request)

    response = client.get(path)
    # /chat/health may return 503 in TestClient when startup lifespan hasn't initialized Qdrant
    if path == "/chat/health":
        assert response.status_code in (200, 503)
    else:
        assert response.status_code == 200


@pytest.mark.asyncio
@pytest.mark.parametrize("status_code,expected", [(401, 401), (403, 401), (500, 503), (502, 503)])
async def test_resolve_auth_status_mapping(monkeypatch, status_code, expected):
    class FakeResp:
        def __init__(self, code):
            self.status_code = code

        def json(self):
            return {"user_id": "u1"}

    class FakeClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, tb):
            return False

        async def get(self, *args, **kwargs):
            return FakeResp(status_code)

    monkeypatch.setattr(auth_utils.httpx, "AsyncClient", FakeClient)

    with pytest.raises(HTTPException) as exc_info:
        await auth_utils.resolve_authenticated_user_id("Bearer some.jwt.token")
    assert exc_info.value.status_code == expected


@pytest.mark.asyncio
async def test_resolve_auth_timeout_returns_503(monkeypatch):
    class TimeoutClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, tb):
            return False

        async def get(self, *args, **kwargs):
            raise httpx.TimeoutException("timeout")

    monkeypatch.setattr(auth_utils.httpx, "AsyncClient", TimeoutClient)

    with pytest.raises(HTTPException) as exc_info:
        await auth_utils.resolve_authenticated_user_id("Bearer some.jwt.token")
    assert exc_info.value.status_code == 503


def test_get_client_ip_rejects_spoofed_headers(monkeypatch):
    monkeypatch.setattr(rate_limit.settings, "TRUSTED_PROXY_IPS", "10.0.0.1")

    untrusted_req = SimpleNamespace(
        client=SimpleNamespace(host="203.0.113.50"),
        headers={"X-Real-IP": "1.2.3.4", "X-Forwarded-For": "5.6.7.8, 203.0.113.50"},
    )
    assert rate_limit.get_client_ip(untrusted_req) == "203.0.113.50"

    trusted_real_ip_req = SimpleNamespace(
        client=SimpleNamespace(host="10.0.0.1"),
        headers={"X-Real-IP": "198.51.100.7", "X-Forwarded-For": "5.6.7.8, 198.51.100.7"},
    )
    assert rate_limit.get_client_ip(trusted_real_ip_req) == "198.51.100.7"

    trusted_only_xff_req = SimpleNamespace(
        client=SimpleNamespace(host="10.0.0.1"),
        headers={"X-Forwarded-For": "5.6.7.8"},
    )
    assert rate_limit.get_client_ip(trusted_only_xff_req) == "10.0.0.1"


def test_rate_limit_dependency_is_sync_function():
    user_dep = rate_limit.make_user_rate_limiter("vision", limit=10)
    ip_dep = rate_limit.make_ip_rate_limiter("nutrition", limit=60)
    assert not inspect.iscoroutinefunction(user_dep)
    assert not inspect.iscoroutinefunction(ip_dep)


def test_check_rate_limit_blocks_over_limit_and_fails_open_on_redis_error(monkeypatch):
    class FakeRedis:
        def __init__(self):
            self.counts = {}

        def incr(self, key):
            self.counts[key] = self.counts.get(key, 0) + 1
            return self.counts[key]

        def expire(self, key, ttl):
            return True

    fake = FakeRedis()
    monkeypatch.setattr(rate_limit, "_get_redis_client", lambda: fake)

    rate_limit.check_rate_limit("vision", "u1", limit=2, window_seconds=60)
    rate_limit.check_rate_limit("vision", "u1", limit=2, window_seconds=60)
    with pytest.raises(HTTPException) as exc_info:
        rate_limit.check_rate_limit("vision", "u1", limit=2, window_seconds=60)
    assert exc_info.value.status_code == 429

    class BrokenRedis:
        def incr(self, key):
            raise ConnectionError("redis down")

    monkeypatch.setattr(rate_limit, "_get_redis_client", lambda: BrokenRedis())
    # Must fail-open (not raise)
    rate_limit.check_rate_limit("vision", "u1", limit=1, window_seconds=60)
