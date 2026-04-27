from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.schemas.chat_insight import ChatInsightResponse
from app.services.chat_insight_service import get_chat_insights
from app.utils.dependencies import get_current_active_user

router = APIRouter(prefix="/chat/insights", tags=["chat-insights"])

@router.get("/", response_model=ChatInsightResponse)
def chat_insights(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    data = get_chat_insights(current_user.user_id, db)
    if not data:
        raise HTTPException(status_code=404, detail="No chat data found")
    return data
