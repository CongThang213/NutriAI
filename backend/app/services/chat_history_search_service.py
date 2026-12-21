from sqlalchemy.orm import Session
from sqlalchemy import or_
from datetime import datetime, timedelta
from uuid import UUID
from app.models.chat_history import ChatHistory


def _parse_date_start(value: str) -> datetime | None:
    if not value:
        return None
    return datetime.strptime(value, "%Y-%m-%d")


def _parse_date_end(value: str) -> datetime | None:
    if not value:
        return None
    return datetime.strptime(value, "%Y-%m-%d") + timedelta(days=1)


def search_chat_history(
    user_id: UUID,
    db: Session,
    keyword: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    skip: int = 0,
    limit: int = 20,
):
    query = db.query(ChatHistory).filter(ChatHistory.user_id == user_id)

    if keyword:
        query = query.filter(
            or_(
                ChatHistory.message.ilike(f"%{keyword}%"),
                ChatHistory.response.ilike(f"%{keyword}%"),
            )
        )

    parsed_start = _parse_date_start(start_date) if start_date else None
    parsed_end = _parse_date_end(end_date) if end_date else None

    if parsed_start:
        query = query.filter(ChatHistory.created_at >= parsed_start)
    if parsed_end:
        query = query.filter(ChatHistory.created_at < parsed_end)

    total = query.count()
    items = query.order_by(ChatHistory.created_at.desc()).offset(skip).limit(limit).all()
    return total, items
