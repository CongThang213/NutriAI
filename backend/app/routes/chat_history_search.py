from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from typing import Optional
from datetime import date
from app.database import get_db
from app.models.user import User
from app.schemas.chat_history_search import ChatHistorySearchResponse, ChatHistoryItem
from app.services.chat_history_search_service import search_chat_history
from app.utils.dependencies import get_current_active_user

router = APIRouter(prefix="/chat/history/search", tags=["chat-history-search"])

@router.get("/", response_model=ChatHistorySearchResponse)
def search_history(
    keyword: Optional[str] = Query(None, description="Từ khóa tìm kiếm"),
    start_date: Optional[date] = Query(None, description="YYYY-MM-DD"),
    end_date: Optional[date] = Query(None, description="YYYY-MM-DD"),
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    try:
        total, items = search_chat_history(
            current_user.user_id,
            db,
            keyword,
            start_date.isoformat() if start_date else None,
            end_date.isoformat() if end_date else None,
            skip,
            limit,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=f"Invalid date format: {exc}") from exc
    return ChatHistorySearchResponse(
        total=total,
        items=[ChatHistoryItem(
            chat_id=it.chat_id,
            message=it.message,
            response=it.response,
            keywords=it.keywords,
            created_at=it.created_at
        ) for it in items]
    )
