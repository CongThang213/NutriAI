"""
Meal Plan Schemas
"""

from pydantic import BaseModel, Field, ConfigDict, field_serializer
from typing import Optional, List
from datetime import date, datetime
from uuid import UUID
from decimal import Decimal

class MealPlanItemCreate(BaseModel):
    """Schema cho việc thêm món ăn vào kế hoạch"""
    food_id: Optional[UUID] = None  # Chuyển thành Optional vì có thể là Recipe
    day_date: date
    meal_type: str = Field(..., pattern="^(breakfast|lunch|dinner|snack)$")
    serving_size_g: Decimal = Field(default=Decimal("100.0"), gt=0)
    quantity: Decimal = Field(default=Decimal("1.0"), gt=0)
    unit: str = "serving"
    notes: Optional[str] = None
    order_index: Optional[int] = Field(0, ge=0)
    # Thêm các trường này để nhận dữ liệu snapshot nếu cần
    calories: Optional[Decimal] = None
    protein_g: Optional[Decimal] = None
    carbs_g: Optional[Decimal] = None
    fat_g: Optional[Decimal] = None

class MealPlanItemResponse(BaseModel):
    """Schema phản hồi thông tin bữa ăn (đã lưu snapshot)"""
    item_id: UUID
    meal_plan_id: UUID
    food_id: Optional[UUID]  # Có thể là None nếu là món ăn từ Recipe
    day_date: date
    meal_type: str
    serving_size_g: Decimal
    quantity: Decimal
    unit: str
    calories: Optional[Decimal]
    protein_g: Optional[Decimal]
    carbs_g: Optional[Decimal]
    fat_g: Optional[Decimal]
    notes: Optional[str]
    order_index: Optional[int]
    
    model_config = ConfigDict(from_attributes=True)
    
    @field_serializer("serving_size_g", "quantity", "calories", "protein_g", "carbs_g", "fat_g")
    def serialize_decimal(self, value: Decimal, _info):
        return float(value) if value is not None else 0.0

class MealPlanCreate(BaseModel):
    """Schema for creating meal plan"""
    plan_name: str = Field(..., min_length=1, max_length=255)
    start_date: date
    end_date: date
    prep_time_minutes: Optional[int] = Field(None, ge=0)
    cook_time_minutes: Optional[int] = Field(None, ge=0)
    servings: int = Field(default=1, ge=1)
    difficulty_level: Optional[str] = Field(None, pattern="^(easy|medium|hard)$")
    preferences: Optional[dict] = Field(default_factory=dict)
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "plan_name": "Healthy Week Plan",
                "start_date": "2024-12-27",
                "end_date": "2025-01-03",
                "servings": 1,
                "difficulty_level": "easy"
            }
        }
    )

class MealPlanResponse(BaseModel):
    """Schema for meal plan response"""
    plan_id: UUID
    user_id: UUID
    plan_name: str
    start_date: date
    end_date: date
    prep_time_minutes: Optional[int]
    cook_time_minutes: Optional[int]
    servings: int
    difficulty_level: Optional[str]
    preferences: dict
    is_active: bool
    is_completed: bool
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

class MealPlanWithItems(MealPlanResponse):
    """Schema for meal plan with items"""
    items: List[MealPlanItemResponse] = []

class MealPlanGenerateRequest(BaseModel):
    """Schema dành riêng cho API gọi AI tạo thực đơn"""
    plan_name: str = Field(..., min_length=1, max_length=255)
    days: int = Field(default=7, ge=1, le=30) # Nhận tham số days từ Flutter
    preferences: Optional[dict] = Field(default_factory=dict)
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "plan_name": "Kế hoạch 7 ngày của tôi",
                "days": 7,
                "preferences": {
                    "tags": ["Việt Nam", "Dễ nấu"],
                    "max_cook_time": 45,
                    "budget": 150000,
                    "use_available_ingredients": True
                }
            }
        }
    )