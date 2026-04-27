from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from uuid import UUID

class ChatHistoryItem(BaseModel):
    chat_id: UUID
    message: str
    response: str
    keywords: Optional[List[str]] = None
    created_at: datetime

class ChatHistorySearchResponse(BaseModel):
    total: int
    items: List[ChatHistoryItem]
