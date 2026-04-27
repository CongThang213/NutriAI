from datetime import date, timedelta
from uuid import UUID

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.chat_history import ChatHistory
from app.services.chat_service import get_user_keyword_summary
from app.services.user_memory_service import (
    get_health_status,
    get_water_summary,
    can_send_water_nudge_now,
    build_water_nudge_message,
    mark_water_nudge_sent,
)


def build_reminders(db: Session, user_id: UUID) -> list[str]:
    reminders: list[str] = []

    # Activity reminder from recent 7-day usage.
    seven_days_ago = date.today() - timedelta(days=7)
    weekly_count = (
        db.query(func.count(ChatHistory.chat_id))
        .filter(
            ChatHistory.user_id == user_id,
            ChatHistory.created_at >= seven_days_ago,
            ChatHistory.is_deleted == False,
        )
        .scalar()
        or 0
    )

    if weekly_count >= 7:
        reminders.append("Bạn đã duy trì thói quen chat rất tốt trong tuần này. Hãy tiếp tục nhé!")
    elif weekly_count >= 3:
        reminders.append("Bạn đang có nhịp theo dõi dinh dưỡng ổn định. Thử đặt thêm một mục tiêu nhỏ tuần này nhé!")
    else:
        reminders.append("Tuần này bạn chưa chat nhiều. Hãy cập nhật 1 bữa ăn mỗi ngày để chatbot cá nhân hóa tốt hơn.")

    # Keyword-based reminder from user behavior.
    top_keywords = get_user_keyword_summary(db=db, user_id=user_id, limit=3)
    if top_keywords:
        top_keyword = top_keywords[0]["keyword"]
        reminders.append(f"Chủ đề bạn hay hỏi gần đây là '{top_keyword}'. Mình có thể gợi ý kế hoạch cụ thể cho chủ đề này.")
    else:
        reminders.append("Bạn có thể bắt đầu bằng câu hỏi về mục tiêu calories hoặc meal plan để nhận gợi ý cá nhân hóa.")

    # Hydration reminder designed for low-friction users (internal water logs only).
    water_summary = get_water_summary(db=db, user_id=user_id)
    health_status = get_health_status(db=db, user_id=user_id)
    if can_send_water_nudge_now(
        db=db,
        user_id=user_id,
        health_status=health_status,
        water_summary=water_summary,
    ):
        reminders.append(build_water_nudge_message(health_status=health_status, water_summary=water_summary))
        mark_water_nudge_sent(db=db, user_id=user_id)

    return reminders
