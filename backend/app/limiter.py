import ipaddress
import logging
from fastapi import Request
from slowapi import Limiter

from app.config import settings

logger = logging.getLogger(__name__)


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
    """Resolve real client IP safely behind a trusted reverse proxy (Nginx).

    Only reads X-Real-IP when the immediate peer IP is in TRUSTED_PROXY_IPS.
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


limiter = Limiter(
    key_func=get_client_ip,
    storage_uri=settings.REDIS_URL,
    in_memory_fallback_enabled=True,
    swallow_errors=True,
)
