from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.schemas.chat_reminder import ChatReminderResponse
from app.services.chat_reminder_service import build_reminders
from app.utils.dependencies import get_current_active_user

router = APIRouter(prefix="/chat/reminder", tags=["chat-reminder"])

@router.get("/", response_model=ChatReminderResponse, summary="Gợi ý/nhắc nhở thông minh")
def get_reminder(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    return {"reminders": build_reminders(db=db, user_id=current_user.user_id)}
