"""
Chat schemas for personalized chatbot endpoints.
"""

from datetime import date, datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class SourceDocument(BaseModel):
    title: str = Field(..., description="Source document title")
    relevance_score: float = Field(..., description="Relevance score from AI service")


class ChatMessageRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=500)
    session_id: Optional[str] = Field(default=None, max_length=100)
    top_k: int = Field(default=3, ge=1, le=10)
    score_threshold: float = Field(default=0.35, ge=0.0, le=1.0)


class ChatMessageResponse(BaseModel):
    history_id: UUID
    answer: str
    session_id: str
    keywords: List[str]
    sources: List[SourceDocument] = Field(default_factory=list)
    processing_time_ms: int = 0
    created_at: datetime


class ChatHistoryItemResponse(BaseModel):
    chat_id: UUID
    session_id: Optional[str]
    message: str
    response: str
    keywords: List[str] = Field(default_factory=list)
    processing_time_ms: Optional[int]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ChatHistoryListResponse(BaseModel):
    total: int
    limit: int
    offset: int
    items: List[ChatHistoryItemResponse]


class ChatHealthResponse(BaseModel):
    status: str
    ai_chatbot_status: str
    ai_chatbot_detail: Optional[str] = None


class HealthStatusUpdateRequest(BaseModel):
    health_status: str = Field(..., description="normal | sick_light | sick_moderate | recovery")


class HealthStatusUpdateResponse(BaseModel):
    success: bool
    health_status: str
    message: str


class HealthMealSuggestionsResponse(BaseModel):
    health_status: str
    priority: str
    meals: List[str]
    notes: List[str]
    scenarios: List[dict] = Field(default_factory=list)


class WaterLogRequest(BaseModel):
    amount_ml: int = Field(..., gt=0, description="Lượng nước uống vào (ml)")
    logged_at: Optional[datetime] = Field(default=None, description="Thời điểm ghi nhận")


class WaterLogResponse(BaseModel):
    success: bool
    total_water_ml: int
    daily_target_ml: int
    remaining_ml: int
    message: str


class WaterSummaryResponse(BaseModel):
    date: date
    total_water_ml: int
    daily_target_ml: int
    completion_percent: float
    remaining_ml: int
    status: str
    notes: List[str]


class WaterNudgeSettingsResponse(BaseModel):
    enabled: bool
    timezone: str
    max_daily: int


class WaterNudgeSettingsUpdateRequest(BaseModel):
    enabled: Optional[bool] = None
    timezone: Optional[str] = None
    max_daily: Optional[int] = Field(default=None, ge=1, le=10)


class ChatKeywordItem(BaseModel):
    keyword: str
    count: int


class ChatKeywordSummaryResponse(BaseModel):
    keywords: List[ChatKeywordItem]
