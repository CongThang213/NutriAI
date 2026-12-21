"""Production hardening: CORS config and CORS preflight behaviour."""
import pytest
from pydantic import ValidationError

from app.config import Settings

BASE = dict(
    DATABASE_URL="postgresql://u:p@localhost:5432/db",
    JWT_SECRET_KEY="x" * 40,
)


def test_production_rejects_wildcard_cors():
    with pytest.raises(ValidationError):
        Settings(ENVIRONMENT="production", CORS_ORIGINS="*", **BASE)


def test_production_accepts_explicit_origins():
    s = Settings(ENVIRONMENT="production", CORS_ORIGINS="https://app.example.com", **BASE)
    assert s.CORS_ORIGINS_LIST == ["https://app.example.com"]


def test_debug_defaults_to_false(monkeypatch):
    monkeypatch.delenv("DEBUG", raising=False)
    assert Settings(_env_file=None, **BASE).DEBUG is False


def test_cors_preflight_allows_auth_header_but_not_arbitrary_ones(client):
    origin = "http://localhost:5173"
    ok = client.options(
        "/api/v1/foods",
        headers={"Origin": origin, "Access-Control-Request-Method": "GET",
                 "Access-Control-Request-Headers": "authorization"},
    )
    assert ok.status_code == 200
    bad = client.options(
        "/api/v1/foods",
        headers={"Origin": origin, "Access-Control-Request-Method": "GET",
                 "Access-Control-Request-Headers": "x-evil-header"},
    )
    assert bad.status_code == 400
