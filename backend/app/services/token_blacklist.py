"""
Token Blacklist Service for Auth Security (Milestone M14).

Provides Redis-backed JWT token revocation with an in-memory fallback
for high availability and test isolation.
"""

import hashlib
import logging
import time
from typing import Optional
import redis

from app.config import settings

logger = logging.getLogger(__name__)

# In-memory fallback: {token_hash: expiry_epoch_timestamp}
_in_memory_blacklist: dict[str, float] = {}

_redis_client: Optional[redis.Redis] = None


def _get_redis() -> Optional[redis.Redis]:
    """Get or create singleton Redis client with fault tolerance."""
    global _redis_client
    if _redis_client is not None:
        return _redis_client

    try:
        url = settings.REDIS_URL or "redis://redis:6379/0"
        client = redis.Redis.from_url(
            url,
            socket_connect_timeout=2.0,
            socket_timeout=2.0,
            decode_responses=True,
        )
        client.ping()
        _redis_client = client
        return _redis_client
    except Exception as exc:
        logger.warning("⚠️ Redis connection failed for token blacklist (%s). Using in-memory fallback.", exc)
        return None


def _hash_token(token: str) -> str:
    """Hash token with SHA-256 to save memory and avoid storing sensitive raw JWTs."""
    return hashlib.sha256(token.strip().encode("utf-8")).hexdigest()


def blacklist_token(token: str, expires_in_seconds: int = 900) -> bool:
    """
    Revoke a JWT token by adding it to the blacklist with a TTL.

    Args:
        token: Raw JWT string
        expires_in_seconds: Time to live in seconds (default 15 minutes)

    Returns:
        True if successfully added to Redis or in-memory fallback.
    """
    if not token or not token.strip():
        return False

    token_hash = _hash_token(token)
    key = f"blacklist:{token_hash}"
    ttl = max(60, int(expires_in_seconds))

    # 1. Always record in local in-memory fallback
    now = time.time()
    _in_memory_blacklist[token_hash] = now + ttl

    # Clean up expired entries in-memory periodically
    if len(_in_memory_blacklist) > 500:
        expired = [k for k, exp in _in_memory_blacklist.items() if exp < now]
        for k in expired:
            _in_memory_blacklist.pop(k, None)

    # 2. Persist to Redis if available
    r = _get_redis()
    if r is not None:
        try:
            r.set(key, "revoked", ex=ttl)
            return True
        except Exception as exc:
            logger.warning("⚠️ Failed to write blacklist token to Redis: %s", exc)

    return True


def is_token_blacklisted(token: str) -> bool:
    """
    Check if a JWT token has been blacklisted / revoked.

    Args:
        token: Raw JWT string

    Returns:
        True if revoked, False otherwise.
    """
    if not token or not token.strip():
        return False

    token_hash = _hash_token(token)
    key = f"blacklist:{token_hash}"

    # 1. Check in-memory fallback first
    now = time.time()
    if token_hash in _in_memory_blacklist:
        if _in_memory_blacklist[token_hash] > now:
            return True
        else:
            _in_memory_blacklist.pop(token_hash, None)

    # 2. Check Redis
    r = _get_redis()
    if r is not None:
        try:
            exists = r.exists(key)
            return bool(exists)
        except Exception as exc:
            logger.warning("⚠️ Failed to check blacklist token in Redis: %s", exc)

    return False
