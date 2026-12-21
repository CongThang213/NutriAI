"""
Meal Plan Schemas
"""

from pydantic import BaseModel, Field, ConfigDict, field_serializer, model_validator
from typing import Optional, List, Dict
from datetime import date, datetime
from uuid import UUID
from decimal import Decimal


class MealPlanItemCreate(BaseModel):
    """Schema for adding a meal item to a plan (Food or Recipe)"""
    food_id: Optional[UUID] = None
    recipe_id: Optional[UUID] = None
    day_date: date
    meal_type: str = Field(..., pattern="^(breakfast|lunch|dinner|snack)$")
    serving_size_g: Optional[Decimal] = Field(default=None, gt=0)
    quantity: Decimal = Field(default=Decimal("1.0"), gt=0)
    unit: Optional[str] = "serving"
    notes: Optional[str] = None
    order_index: Optional[int] = Field(0, ge=0)

    # Optional snapshot overrides if pre-calculated
    calories: Optional[Decimal] = Field(None, ge=0)
    protein_g: Optional[Decimal] = Field(None, ge=0)
    carbs_g: Optional[Decimal] = Field(None, ge=0)
    fat_g: Optional[Decimal] = Field(None, ge=0)

    @model_validator(mode="after")
    def validate_food_or_recipe(self):
        has_food = self.food_id is not None
        has_recipe = self.recipe_id is not None
        if not (has_food ^ has_recipe):
            raise ValueError(
                "Phải cung cấp chính xác một trong hai: food_id hoặc recipe_id (không được cung cấp cả hai hoặc để trống cả hai)."
            )
        return self


class MealPlanItemUpdate(BaseModel):
    """Schema for updating an existing meal plan item"""
    day_date: Optional[date] = None
    meal_type: Optional[str] = Field(None, pattern="^(breakfast|lunch|dinner|snack)$")
    serving_size_g: Optional[Decimal] = Field(None, gt=0)
    quantity: Optional[Decimal] = Field(None, gt=0)
    unit: Optional[str] = None
    notes: Optional[str] = None
    order_index: Optional[int] = Field(None, ge=0)


class MealPlanItemResponse(BaseModel):
    """Schema phản hồi thông tin bữa ăn (đã lưu snapshot)"""
    item_id: UUID
    meal_plan_id: UUID
    food_id: Optional[UUID] = None
    recipe_id: Optional[UUID] = None
    day_date: date
    meal_type: str
    serving_size_g: Decimal
    quantity: Decimal
    unit: Optional[str] = "serving"
    calories: Optional[Decimal] = None
    protein_g: Optional[Decimal] = None
    carbs_g: Optional[Decimal] = None
    fat_g: Optional[Decimal] = None
    notes: Optional[str] = None
    order_index: Optional[int] = 0
    item_name: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)

    @field_serializer("serving_size_g", "quantity", "calories", "protein_g", "carbs_g", "fat_g")
    def serialize_decimal(self, value: Optional[Decimal], _info):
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
    is_active: bool = True

    @model_validator(mode="after")
    def validate_dates(self):
        if self.end_date < self.start_date:
            raise ValueError("End date must be after or equal to start date")
        duration = (self.end_date - self.start_date).days + 1
        if duration > 90:
            raise ValueError("Meal plan cannot exceed 90 days")
        return self

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "plan_name": "Healthy Week Plan",
                "start_date": "2024-12-27",
                "end_date": "2025-01-03",
                "servings": 1,
                "difficulty_level": "easy",
                "is_active": True
            }
        }
    )


class MealPlanUpdate(BaseModel):
    """Schema for updating meal plan metadata and dates"""
    plan_name: Optional[str] = Field(None, min_length=1, max_length=255)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    prep_time_minutes: Optional[int] = Field(None, ge=0)
    cook_time_minutes: Optional[int] = Field(None, ge=0)
    servings: Optional[int] = Field(None, ge=1)
    difficulty_level: Optional[str] = Field(None, pattern="^(easy|medium|hard)$")
    preferences: Optional[dict] = None
    is_active: Optional[bool] = None
    is_completed: Optional[bool] = None

    @model_validator(mode="after")
    def validate_dates(self):
        if self.start_date is not None and self.end_date is not None:
            if self.end_date < self.start_date:
                raise ValueError("End date must be after or equal to start date")
            duration = (self.end_date - self.start_date).days + 1
            if duration > 90:
                raise ValueError("Meal plan cannot exceed 90 days")
        return self


class MealPlanResponse(BaseModel):
    """Schema for meal plan response"""
    plan_id: UUID
    user_id: UUID
    plan_name: str
    start_date: date
    end_date: date
    prep_time_minutes: Optional[int] = None
    cook_time_minutes: Optional[int] = None
    servings: int
    difficulty_level: Optional[str] = None
    preferences: dict = Field(default_factory=dict)
    is_active: bool
    is_completed: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class MealPlanWithItems(MealPlanResponse):
    """Schema for meal plan with items"""
    items: List[MealPlanItemResponse] = []


class ShoppingListItemDetail(BaseModel):
    """Detailed shopping list item with category, recipe links, and key"""
    item_key: str
    name: str
    quantity: float
    unit: str
    category: str
    recipes: List[str] = Field(default_factory=list)
    food_id: Optional[str] = None


class MealPlanShoppingListResponse(BaseModel):
    """Aggregated shopping list response for a meal plan"""
    plan_id: Optional[UUID] = None
    plan_name: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    shopping_list: Dict[str, List[ShoppingListItemDetail]] = Field(default_factory=dict)
    total_items: int = 0