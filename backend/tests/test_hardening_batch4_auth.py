"""Tests for users.token_version and atomic refresh token rotation (Redis SET NX + fallback)."""

from concurrent.futures import ThreadPoolExecutor
import threading
from uuid import uuid4

from app.services import token_blacklist
from app.utils.security import create_access_token, create_refresh_token


def test_legacy_token_without_tv_claim_is_accepted_when_version_is_zero(client, test_user):
    legacy_access = create_access_token({"sub": str(test_user.user_id), "email": test_user.email})
    legacy_refresh = create_refresh_token({"sub": str(test_user.user_id)})

    me_resp = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {legacy_access}"},
    )
    assert me_resp.status_code == 200, me_resp.text

    ref_resp = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": legacy_refresh},
    )
    assert ref_resp.status_code == 200, ref_resp.text
    assert "access_token" in ref_resp.json()


def test_change_password_bumps_token_version_and_invalidates_old_tokens(client, db_session, test_user):
    old_access_1 = create_access_token({"sub": str(test_user.user_id), "email": test_user.email, "tv": 0})
    old_access_2 = create_access_token({"sub": str(test_user.user_id), "email": test_user.email, "tv": 0})
    old_refresh = create_refresh_token({"sub": str(test_user.user_id), "tv": 0})

    resp = client.post(
        "/api/v1/auth/change-password",
        headers={"Authorization": f"Bearer {old_access_1}"},
        json={"current_password": "testpassword123", "new_password": "NewPassword456!"},
    )
    assert resp.status_code == 200, resp.text

    db_session.refresh(test_user)
    assert test_user.token_version == 1

    # Even the OTHER device's access token (not explicitly blacklisted) and old refresh token are rejected
    assert (
        client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {old_access_2}"}).status_code
        == 401
    )
    assert (
        client.post("/api/v1/auth/refresh", json={"refresh_token": old_refresh}).status_code
        == 401
    )

    # New login issues tokens with tv=1 which work normally
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": test_user.email, "password": "NewPassword456!"},
    )
    assert login_resp.status_code == 200, login_resp.text
    new_access = login_resp.json()["access_token"]
    assert (
        client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {new_access}"}).status_code
        == 200
    )


def test_concurrent_refresh_claim_only_one_succeeds_redis_and_fallback(monkeypatch):
    # 1. With Redis SET NX semantics
    store = {}
    lock = threading.Lock()

    class FakeRedis:
        def set(self, key, value, ex=None, nx=False):
            with lock:
                if nx and key in store:
                    return False
                store[key] = value
                return True

    fake_redis = FakeRedis()
    monkeypatch.setattr(token_blacklist, "_get_redis", lambda: fake_redis)

    token_a = f"refresh-token-redis-{uuid4()}"
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: token_blacklist.claim_refresh_token_once(token_a), range(2)))
    assert sorted(results) == [False, True]

    # 2. Fallback when Redis is down
    monkeypatch.setattr(token_blacklist, "_get_redis", lambda: None)
    token_b = f"refresh-token-mem-{uuid4()}"
    with ThreadPoolExecutor(max_workers=2) as pool:
        results_mem = list(pool.map(lambda _: token_blacklist.claim_refresh_token_once(token_b), range(2)))
    assert sorted(results_mem) == [False, True]
