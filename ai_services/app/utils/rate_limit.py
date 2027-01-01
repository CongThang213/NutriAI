"""Redis-backed rate limiting and trusted-proxy IP resolution for AI Service.

Uses a synchronous Redis client, so FastAPI dependencies are declared as `def`
(never `async def`) to execute in the threadpool without blocking the event loop.
Fail-open: if Redis errors or times out, requests are allowed through and logged.
"""

import ipaddress
import logging
import time
from typing import Callable, Optional

import redis
from fastapi import Depends, HTTPException, Request

from app.config import settings
from app.utils.auth import require_authenticated_user

logger = logging.getLogger(__name__)

_redis_client: Optional[redis.Redis] = None


def _get_redis_client() -> redis.Redis:
    global _redis_client
    if _redis_client is None:
        _redis_client = redis.Redis.from_url(
            settings.REDIS_URL,
            decode_responses=True,
            socket_connect_timeout=1,
            socket_timeout=1,
        )
    return _redis_client


def _is_trusted_proxy(remote_ip: str, trusted_raw: str) -> bool:
    if not remote_ip:
        return False
    try:
        ip_obj = ipaddress.ip_address(remote_ip)
    except ValueError:
        return False

    for entry in (trusted_raw or "").split(","):
        candidate = entry.strip()
        if not candidate:
            continue
        try:
            if "/" in candidate:
                if ip_obj in ipaddress.ip_network(candidate, strict=False):
                    return True
            elif ip_obj == ipaddress.ip_address(candidate):
                return True
        except ValueError:
            continue
    return False


def get_client_ip(request: Request) -> str:
    """Resolve client IP safely behind a trusted reverse proxy (Nginx).

    Only reads X-Real-IP when request.client.host is in TRUSTED_PROXY_IPS.
    Never trusts the first element of X-Forwarded-For.
    """
    remote_ip = request.client.host if request.client else ""
    if _is_trusted_proxy(remote_ip, settings.TRUSTED_PROXY_IPS):
        real_ip = (request.headers.get("X-Real-IP") or "").strip()
        if real_ip:
            try:
                ipaddress.ip_address(real_ip)
                return real_ip
            except ValueError:
                logger.warning("Ignoring invalid X-Real-IP header from trusted proxy %s: %r", remote_ip, real_ip)
    return remote_ip or "127.0.0.1"


def check_rate_limit(scope: str, identifier: str, limit: int, window_seconds: int = 60) -> None:
    """Increment fixed-window counter in Redis; fail-open on Redis error."""
    window = int(time.time() // window_seconds)
    key = f"rl:{scope}:{identifier}:{window}"

    try:
        client = _get_redis_client()
        count = client.incr(key)
        if count == 1:
            client.expire(key, window_seconds)
    except Exception as exc:
        logger.warning("Rate limit Redis error (fail-open) for key=%s: %s", key, exc)
        return

    if count > limit:
        raise HTTPException(
            status_code=429,
            detail="Bạn gửi yêu cầu quá nhanh. Vui lòng đợi 1 phút và thử lại.",
        )


def make_user_rate_limiter(scope: str, limit: int, window_seconds: int = 60) -> Callable[..., str]:
    """Return a sync FastAPI dependency that enforces auth + per-user rate limit."""
    def _dependency(user_id: str = Depends(require_authenticated_user)) -> str:
        check_rate_limit(scope=scope, identifier=user_id, limit=limit, window_seconds=window_seconds)
        return user_id

    return _dependency


def make_ip_rate_limiter(scope: str, limit: int, window_seconds: int = 60) -> Callable[..., None]:
    """Return a sync FastAPI dependency that enforces per-IP rate limit."""
    def _dependency(request: Request) -> None:
        client_ip = get_client_ip(request)
        check_rate_limit(scope=scope, identifier=client_ip, limit=limit, window_seconds=window_seconds)

    return _dependency
