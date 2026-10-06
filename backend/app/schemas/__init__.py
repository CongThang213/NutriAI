"""
Pydantic Schemas Package

Schemas for request/response validation and serialization
"""

from app.schemas.user import (
    UserCreate, UserLogin, UserResponse, UserProfileResponse,
    UserGoalCreate, UserGoalResponse
)
from app.schemas.food import (
    FoodResponse, FoodServingResponse, FoodSearchResponse
)
from app.schemas.food_log import (
    FoodLogCreate, FoodLogUpdate, FoodLogResponse, DailySummaryResponse,
    WeightLogCreate, WeightLogResponse
)
from app.schemas.chat import (
    ChatHealthResponse,
    ChatHistoryListResponse,
    HealthMealSuggestionsResponse,
    HealthStatusUpdateRequest,
    HealthStatusUpdateResponse,
    ChatMessageRequest,
    ChatMessageResponse,
    ChatHistoryItemResponse,
    ChatKeywordSummaryResponse,
    WaterLogRequest,
    WaterLogResponse,
    WaterSummaryResponse,
)
from app.schemas.chat_reminder import ChatReminderResponse
from app.schemas.meal_plan import (
    MealPlanCreate, MealPlanUpdate, MealPlanResponse, MealPlanWithItems,
    MealPlanItemCreate, MealPlanItemUpdate, MealPlanItemResponse
)

__all__ = [
    # User schemas
    "UserCreate",
    "UserLogin",
    "UserResponse",
    "UserProfileResponse",
    "UserGoalCreate",
    "UserGoalResponse",
    
    # Food schemas
    "FoodResponse",
    "FoodServingResponse",
    "FoodSearchResponse",
    
    # Food logging schemas
    "FoodLogCreate",
    "FoodLogUpdate",
    "FoodLogResponse",
    "DailySummaryResponse",
    "WeightLogCreate",
    "WeightLogResponse",

    # Chat schemas
    "ChatMessageRequest",
    "ChatMessageResponse",
    "ChatHistoryItemResponse",
    "ChatHistoryListResponse",
    "ChatHealthResponse",
    "HealthStatusUpdateRequest",
    "HealthStatusUpdateResponse",
    "HealthMealSuggestionsResponse",
    "ChatKeywordSummaryResponse",
    "WaterLogRequest",
    "WaterLogResponse",
    "WaterSummaryResponse",
    "ChatReminderResponse",

    # Meal plan schemas
    "MealPlanCreate",
    "MealPlanUpdate",
    "MealPlanResponse",
    "MealPlanWithItems",
    "MealPlanItemCreate",
    "MealPlanItemUpdate",
    "MealPlanItemResponse",
]