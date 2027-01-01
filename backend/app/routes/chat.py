"""
Chat routes for user-personalized chatbot history.
"""

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.chat import (
    ChatHealthResponse,
    ChatHistoryItemResponse,
    ChatHistoryListResponse,
    ChatKeywordSummaryResponse,
    ChatMessageRequest,
    ChatMessageResponse,
    HealthMealSuggestionsResponse,
    HealthStatusUpdateRequest,
    HealthStatusUpdateResponse,
    WaterNudgeSettingsResponse,
    WaterNudgeSettingsUpdateRequest,
    WaterLogRequest,
    WaterLogResponse,
    WaterSummaryResponse,
)
from app.services import chat_service as service
from app.services.user_memory_service import (
    add_water_log,
    get_water_nudge_config,
    get_health_meal_suggestions,
    get_water_summary,
    set_user_health_status,
    update_water_nudge_settings,
)
from app.utils.dependencies import get_current_active_user


router = APIRouter(prefix="/chat", tags=["Chatbot"])


@router.post("/message", response_model=ChatMessageResponse, status_code=status.HTTP_201_CREATED)
async def send_message(
    payload: ChatMessageRequest,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Send a message to AI chatbot and persist turn-level chat history."""
    try:
        return await service.process_user_message(
            db=db,
            user=current_user,
            question=payload.question,
            session_id=payload.session_id,
            top_k=payload.top_k,
            score_threshold=payload.score_threshold,
            authorization_header=request.headers.get("Authorization"),
        )
    except service.RateLimitExceededError as exc:
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc


@router.get("/history", response_model=list[ChatHistoryItemResponse])
def get_history(
    limit: int = Query(20, ge=1, le=50),
    offset: int = Query(0, ge=0),
    session_id: str | None = Query(None, max_length=100),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Get chat history for current authenticated user."""
    return service.get_user_chat_history(
        db=db,
        user_id=current_user.user_id,
        limit=limit,
        offset=offset,
        session_id=session_id,
    )


@router.get("/history/paginated", response_model=ChatHistoryListResponse)
def get_history_paginated(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    session_id: str | None = Query(None, max_length=100),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    items = service.get_user_chat_history(
        db=db,
        user_id=current_user.user_id,
        limit=limit,
        offset=offset,
        session_id=session_id,
    )
    total = service.get_user_chat_history_total(
        db=db,
        user_id=current_user.user_id,
        session_id=session_id,
    )
    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "items": items,
    }


@router.get("/keywords", response_model=ChatKeywordSummaryResponse)
def get_keywords(
    limit: int = Query(20, ge=1, le=50),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Get top extracted keywords for current authenticated user."""
    keywords = service.get_user_keyword_summary(
        db=db,
        user_id=current_user.user_id,
        limit=limit,
    )
    return {"keywords": keywords}


@router.get("/health", response_model=ChatHealthResponse)
async def chatbot_health(
    current_user: User = Depends(get_current_active_user),
):
    return await service.check_chatbot_health()


@router.patch("/health-status", response_model=HealthStatusUpdateResponse)
def update_health_status(
    payload: HealthStatusUpdateRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    health_status = set_user_health_status(db, current_user.user_id, payload.health_status)
    return {
        "success": True,
        "health_status": health_status,
        "message": "Health status updated",
    }


@router.get("/health-meal-suggestions", response_model=HealthMealSuggestionsResponse)
def health_meal_suggestions(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    return get_health_meal_suggestions(db, current_user.user_id)


@router.post("/water-log", response_model=WaterLogResponse)
def water_log(
    payload: WaterLogRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    return add_water_log(db, current_user.user_id, payload.amount_ml, payload.logged_at)


@router.get("/water-summary", response_model=WaterSummaryResponse)
def water_summary(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    return get_water_summary(db, current_user.user_id)


@router.get("/water-nudge-settings", response_model=WaterNudgeSettingsResponse)
def get_water_nudge_settings(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    config = get_water_nudge_config(db, current_user.user_id)
    return {
        "enabled": config["enabled"],
        "timezone": config["timezone"],
        "max_daily": config["max_daily"],
    }


@router.patch("/water-nudge-settings", response_model=WaterNudgeSettingsResponse)
def patch_water_nudge_settings(
    payload: WaterNudgeSettingsUpdateRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    try:
        updated = update_water_nudge_settings(
            db=db,
            user_id=current_user.user_id,
            enabled=payload.enabled,
            timezone_name=payload.timezone,
            max_daily=payload.max_daily,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    return {
        "enabled": updated["enabled"],
        "timezone": updated["timezone"],
        "max_daily": updated["max_daily"],
    }
