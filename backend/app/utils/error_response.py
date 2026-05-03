from typing import Any, Optional

from fastapi import Request
from fastapi.responses import JSONResponse


def build_error_payload(
    *,
    status_code: int,
    message: str,
    request: Request,
    error_code: str,
    details: Optional[Any] = None,
) -> dict:
    payload = {
        "detail": message,
        "error": {
            "code": error_code,
            "message": message,
            "path": request.url.path,
        },
    }
    if details is not None:
        payload["error"]["details"] = details
    return payload


def error_json_response(
    *,
    status_code: int,
    message: str,
    request: Request,
    error_code: str,
    details: Optional[Any] = None,
) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content=build_error_payload(
            status_code=status_code,
            message=message,
            request=request,
            error_code=error_code,
            details=details,
        ),
    )