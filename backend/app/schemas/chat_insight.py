from pydantic import BaseModel
from typing import List, Optional
from datetime import date

class ChatFrequency(BaseModel):
    date: date
    count: int

class KeywordStat(BaseModel):
    keyword: str
    count: int

class ChatInsightResponse(BaseModel):
    total_messages: int
    active_days: int
    chat_frequency: List[ChatFrequency]
    top_keywords: List[KeywordStat]
    topics: Optional[List[str]] = None
    milestones: Optional[List[str]] = None
