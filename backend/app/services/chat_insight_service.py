from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy import func, cast, Date
from app.models.chat_history import ChatHistory

def get_chat_insights(user_id: UUID, db: Session):
    # Tổng số tin nhắn
    total_messages = db.query(func.count(ChatHistory.chat_id)).filter(ChatHistory.user_id == user_id).scalar()

    # Số ngày hoạt động
    active_days = db.query(func.count(func.distinct(cast(ChatHistory.created_at, Date)))).filter(ChatHistory.user_id == user_id).scalar()

    # Tần suất chat theo ngày (7 ngày gần nhất)
    day_col = cast(ChatHistory.created_at, Date)
    freq_query = db.query(
        day_col.label('date'),
        func.count(ChatHistory.chat_id).label('count')
    ).filter(
        ChatHistory.user_id == user_id
    ).group_by(day_col).order_by(day_col.desc()).limit(7)
    chat_frequency = [
        {'date': row.date, 'count': row.count}
        for row in freq_query
    ][::-1]  # đảo ngược cho đúng thứ tự thời gian

    # Thống kê từ khóa
    keyword_counter = {}
    keyword_rows = db.query(ChatHistory.keywords).filter(ChatHistory.user_id == user_id).all()
    for row in keyword_rows:
        if row.keywords:
            keywords = row.keywords if isinstance(row.keywords, list) else []
            for kw in keywords:
                keyword_counter[kw] = keyword_counter.get(kw, 0) + 1
    top_keywords = sorted([
        {'keyword': k, 'count': v} for k, v in keyword_counter.items()
    ], key=lambda x: x['count'], reverse=True)[:10]

    # Chủ đề, milestones (placeholder)
    topics = None
    milestones = None

    return {
        'total_messages': total_messages,
        'active_days': active_days,
        'chat_frequency': chat_frequency,
        'top_keywords': top_keywords,
        'topics': topics,
        'milestones': milestones
    }
