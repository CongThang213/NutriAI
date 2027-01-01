"""
Chat service for per-user personalized chatbot history.
"""

from datetime import date
from typing import Any, Optional
from uuid import UUID

import httpx
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.config import settings
from app.models.chat_history import ChatHistory
from app.models.food_log import FoodLog
from app.models.user_memory import UserMemory
from app.models.user import User, UserGoal
from app.utils.keyword_extractor import extract_keywords, summarize_keywords
from app.services.user_memory_service import (
    get_health_status,
    get_water_summary,
    can_send_water_nudge_now,
    mark_water_nudge_sent,
    build_water_nudge_message,
)


class RateLimitExceededError(Exception):
    """Raised when downstream AI chatbot returns HTTP 429."""


def _build_ai_chat_url(path: str) -> str:
    """Build AI chatbot endpoint URL from configurable base URL.

    Supports both:
    - http://ai_service:8001
    - http://ai_service:8001/chat
    """
    base = (settings.AI_CHATBOT_SERVICE_URL or "").rstrip("/")
    clean_path = path.lstrip("/")

    if base and base not in {"http://localhost:8002", "http://127.0.0.1:8002"}:
        if base.endswith("/chat"):
            return f"{base}/{clean_path}"
        return f"{base}/chat/{clean_path}"

    fallback_base = (getattr(settings, "AI_SERVICE_URL", "") or "").rstrip("/")
    if fallback_base:
        return f"{fallback_base}/chat/{clean_path}"

    return f"{base}/chat/{clean_path}"


def _get_active_goal(db: Session, user_id: UUID) -> Optional[UserGoal]:
    return (
        db.query(UserGoal)
        .filter(
            UserGoal.user_id == user_id,
            UserGoal.is_active == True,
            UserGoal.is_deleted == False,
        )
        .order_by(UserGoal.created_at.desc())
        .first()
    )


def _get_consumed_today(db: Session, user_id: UUID) -> int:
    total = (
        db.query(func.coalesce(func.sum(FoodLog.calories), 0))
        .filter(
            FoodLog.user_id == user_id,
            FoodLog.meal_date == date.today(),
            FoodLog.is_deleted == False,
        )
        .scalar()
    )
    return int(float(total or 0))


def _build_user_context(db: Session, user: User) -> dict[str, Any]:
    active_goal = _get_active_goal(db, user.user_id)
    memory = db.query(UserMemory).filter(UserMemory.user_id == user.user_id).first()
    health_status = get_health_status(db, user.user_id)
    water_summary = get_water_summary(db, user.user_id)

    context: dict[str, Any] = {
        "user_id": str(user.user_id),
        "health_status": health_status,
        "recovery_mode": health_status in {"sick_light", "sick_moderate", "recovery"},
        "water_tracking": {
            "date": water_summary["date"].isoformat(),
            "total_water_ml": water_summary["total_water_ml"],
            "daily_target_ml": water_summary["daily_target_ml"],
            "completion_percent": water_summary["completion_percent"],
            "remaining_ml": water_summary["remaining_ml"],
            "status": water_summary["status"],
        },
    }

    if active_goal is not None:
        context["goal_type"] = active_goal.goal_type
        if active_goal.daily_calorie_target is not None:
            context["daily_target"] = int(active_goal.daily_calorie_target)

    consumed_today = _get_consumed_today(db, user.user_id)
    context["consumed_today"] = consumed_today

    if active_goal is not None and active_goal.current_weight_kg is not None:
        context["current_weight"] = float(active_goal.current_weight_kg)

    if memory is not None:
        if memory.knowledge:
            context["user_memory"] = memory.knowledge
        if memory.notes:
            context["user_notes"] = memory.notes

    return context


async def process_user_message(
    db: Session,
    user: User,
    question: str,
    session_id: Optional[str] = None,
    top_k: int = 3,
    score_threshold: float = 0.35,
    authorization_header: Optional[str] = None,
) -> dict[str, Any]:
    """Send message to AI chatbot service and persist response history."""

    payload = {
        "question": question,
        "session_id": session_id,
        "top_k": top_k,
        "score_threshold": score_threshold,
        "user_context": _build_user_context(db, user),
    }

    headers = {}
    if authorization_header:
        headers["Authorization"] = authorization_header

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(_build_ai_chat_url("ask"), json=payload, headers=headers)
    except httpx.RequestError as exc:
        raise RuntimeError("AI chatbot service is unavailable") from exc

    if resp.status_code == 429:
        detail = "Bạn gửi tin nhắn quá nhanh. Vui lòng đợi 1 phút và thử lại."
        try:
            body = resp.json()
            detail = body.get("detail") or body.get("message") or detail
        except ValueError:
            pass
        raise RateLimitExceededError(detail)

    if resp.status_code >= 400:
        detail = "AI chatbot service returned an error"
        try:
            body = resp.json()
            detail = body.get("detail") or body.get("message") or detail
        except ValueError:
            pass
        raise ValueError(detail)

    try:
        data = resp.json()
    except ValueError as exc:
        raise RuntimeError("AI chatbot returned invalid response format") from exc

    answer = (data.get("answer") or "").strip()
    if not answer:
        raise RuntimeError("AI chatbot returned empty answer")

    resolved_session_id = (data.get("session_id") or session_id or "").strip()
    if not resolved_session_id:
        raise RuntimeError("AI chatbot response missing session_id")

    sources = data.get("sources") or []
    processing_time_ms = int(data.get("processing_time_ms") or 0)

    health_status = get_health_status(db, user.user_id)
    water_summary = get_water_summary(db, user.user_id)
    if can_send_water_nudge_now(
        db=db,
        user_id=user.user_id,
        health_status=health_status,
        water_summary=water_summary,
        require_time_window=False,
    ):
        nudge_text = build_water_nudge_message(health_status=health_status, water_summary=water_summary)
        if nudge_text:
            answer = f"{answer}\n\n{nudge_text}"
            mark_water_nudge_sent(db=db, user_id=user.user_id, commit=False)

    keywords = extract_keywords(question, answer)

    history = ChatHistory(
        user_id=user.user_id,
        session_id=resolved_session_id,
        message=question,
        response=answer,
        keywords=keywords,
        ai_sources=sources,
        processing_time_ms=processing_time_ms,
    )

    db.add(history)
    db.commit()
    db.refresh(history)

    return {
        "history_id": history.chat_id,
        "answer": answer,
        "session_id": resolved_session_id,
        "keywords": keywords,
        "sources": sources,
        "processing_time_ms": processing_time_ms,
        "created_at": history.created_at,
    }


def get_user_chat_history(
    db: Session,
    user_id: UUID,
    limit: int = 20,
    offset: int = 0,
    session_id: Optional[str] = None,
) -> list[ChatHistory]:
    """Fetch chat history rows for a user."""
    query = db.query(ChatHistory).filter(
        ChatHistory.user_id == user_id,
        ChatHistory.is_deleted == False,
    )

    if session_id:
        query = query.filter(ChatHistory.session_id == session_id)

    return (
        query.order_by(ChatHistory.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )


def get_user_chat_history_total(
    db: Session,
    user_id: UUID,
    session_id: Optional[str] = None,
) -> int:
    query = db.query(func.count(ChatHistory.chat_id)).filter(
        ChatHistory.user_id == user_id,
        ChatHistory.is_deleted == False,
    )

    if session_id:
        query = query.filter(ChatHistory.session_id == session_id)

    return int(query.scalar() or 0)


def get_user_keyword_summary(
    db: Session,
    user_id: UUID,
    limit: int = 20,
    sample_size: int = 200,
) -> list[dict[str, int | str]]:
    """Aggregate frequently used keywords for one user."""
    rows = (
        db.query(ChatHistory.keywords)
        .filter(
            ChatHistory.user_id == user_id,
            ChatHistory.is_deleted == False,
        )
        .order_by(ChatHistory.created_at.desc())
        .limit(sample_size)
        .all()
    )

    keyword_lists = [row[0] for row in rows]
    return summarize_keywords(keyword_lists, limit=limit)


async def check_chatbot_health() -> dict[str, str]:
    health_url = _build_ai_chat_url("health")
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(health_url)

        if response.status_code >= 400:
            return {
                "status": "degraded",
                "ai_chatbot_status": "unavailable",
                "ai_chatbot_detail": f"HTTP {response.status_code}",
            }

        return {
            "status": "healthy",
            "ai_chatbot_status": "available",
            "ai_chatbot_detail": None,
        }
    except httpx.RequestError:
        return {
            "status": "degraded",
            "ai_chatbot_status": "unreachable",
            "ai_chatbot_detail": "Could not reach AI chatbot service",
        }
