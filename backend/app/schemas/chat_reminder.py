from pydantic import BaseModel, Field


class ChatReminderResponse(BaseModel):
    reminders: list[str] = Field(default_factory=list)
