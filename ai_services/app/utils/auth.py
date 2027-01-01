"""Authentication helper for AI Service.

Validates Bearer JWT tokens by calling the backend /api/v1/auth/me endpoint.
"""

from typing import Optional
import logging

import httpx
from fastapi import Header, HTTPException

from app.config import settings

logger = logging.getLogger(__name__)


def build_backend_api_base() -> str:
    base = settings.BACKEND_API_URL.rstrip("/")
    if base.endswith("/api/v1"):
        return base
    return f"{base}/api/v1"


async def resolve_authenticated_user_id(authorization: Optional[str]) -> str:
    """Resolve canonical user_id from backend using Bearer token.

    - Returns 401 only when token is missing/invalid format or /auth/me returns 401/403.
    - Returns 503 for timeouts, connection errors, or any other unexpected status code.
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Missing or invalid Authorization header",
        )

    token = authorization.replace("Bearer ", "", 1).strip()
    if not token:
        raise HTTPException(
            status_code=401,
            detail="Missing or invalid Authorization header",
        )

    url = f"{build_backend_api_base()}/auth/me"

    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            response = await client.get(url, headers={"Authorization": f"Bearer {token}"})
    except (httpx.TimeoutException, httpx.RequestError) as exc:
        logger.warning("Unable to reach backend auth service: %s", exc)
        raise HTTPException(
            status_code=503,
            detail="Unable to validate authentication token",
        ) from exc

    if response.status_code in (401, 403):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired authentication token",
        )

    if response.status_code != 200:
        logger.warning("Backend auth returned unexpected status %s", response.status_code)
        raise HTTPException(
            status_code=503,
            detail="Authentication service unavailable",
        )

    try:
        payload = response.json()
    except Exception as exc:
        logger.warning("Backend auth returned invalid JSON: %s", exc)
        raise HTTPException(
            status_code=503,
            detail="Authentication service unavailable",
        ) from exc

    user_id = payload.get("user_id")
    if not user_id:
        logger.warning("Backend auth response missing user_id")
        raise HTTPException(
            status_code=503,
            detail="Authentication service unavailable",
        )

    return str(user_id)


async def require_authenticated_user(
    authorization: Optional[str] = Header(None),
) -> str:
    """FastAPI dependency enforcing a valid Bearer JWT."""
    return await resolve_authenticated_user_id(authorization)
