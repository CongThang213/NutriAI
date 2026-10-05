"""
Food Logging Schemas

Pydantic models for food logging requests and responses
"""

from pydantic import BaseModel, ConfigDict, Field, field_validator, field_serializer, model_validator
from typing import Literal, Optional, Dict
from datetime import date, time, datetime
from uuid import UUID
from decimal import Decimal


# ==========================================
# FOOD LOG SCHEMAS
# ==========================================

class FoodLogCreate(BaseModel):
    """Schema for creating food log"""
    
    item_id: Optional[UUID] = Field(None, description="Generic item UUID for either a food or a recipe")
    item_type: Optional[Literal["food", "recipe"]] = Field(None, description="Type for item_id")
    food_id: Optional[UUID] = Field(None, description="Food UUID (raw ingredient)")
    recipe_id: Optional[UUID] = Field(None, description="Recipe UUID (prepared dish)")
    serving_id: Optional[UUID] = Field(None, description="Serving size ID (optional, will use default if not provided)")
    portion_preset_id: Optional[UUID] = Field(None, description="Portion preset UUID from vision or UI selection")
    meal_type: str = Field(
        ...,
        pattern="^(breakfast|lunch|dinner|snack)$"
    )
    meal_date: date
    quantity: Decimal = Field(default=1.0, gt=0)
    serving_size_g: Optional[Decimal] = Field(None, gt=0, description="Manual serving size in grams (alternative to serving_id)")
    portion_grams: Optional[Decimal] = Field(None, gt=0, description="Canonical grams-per-portion for foods or recipes")
    meal_time: Optional[time] = None
    notes: Optional[str] = None
    image_url: Optional[str] = None
    ai_confidence: Optional[Decimal] = Field(None, ge=0, le=1)
    ai_prediction_correct: Optional[bool] = None
    was_ai_recognized: bool = Field(default=False)

    @field_validator("item_type", mode="before")
    @classmethod
    def normalize_item_type(cls, value: Optional[str]) -> Optional[str]:
        if value in ("", None):
            return None
        return str(value).strip().lower()

    @field_validator("notes", "image_url", mode="before")
    @classmethod
    def normalize_optional_strings(cls, value):
        if value in ("", None):
            return None
        return str(value).strip()

    @field_validator("portion_grams", "serving_size_g", "quantity", mode="before")
    @classmethod
    def normalize_decimal_inputs(cls, value):
        if value == "":
            return None
        return value

    @field_validator("food_id", "recipe_id", "item_id", "portion_preset_id", "serving_id", mode="before")
    @classmethod
    def normalize_uuid_inputs(cls, value):
        if value in ("", None):
            return None
        return value

    @field_validator("meal_type", mode="before")
    @classmethod
    def normalize_meal_type(cls, value: str) -> str:
        return value.strip().lower()

    @model_validator(mode="after")
    def resolve_item_identity(self) -> "FoodLogCreate":
        if self.food_id and self.item_type and self.item_type != "food":
            raise ValueError("food_id cannot be combined with item_type='recipe'")

        if self.recipe_id and self.item_type and self.item_type != "recipe":
            raise ValueError("recipe_id cannot be combined with item_type='food'")

        if self.food_id and not self.item_type:
            self.item_type = "food"
        if self.recipe_id and not self.item_type:
            self.item_type = "recipe"

        if self.item_id:
            if not self.item_type:
                raise ValueError("Must provide item_type together with item_id")
            if self.item_type == "food" and not self.food_id:
                self.food_id = self.item_id
            if self.item_type == "recipe" and not self.recipe_id:
                self.recipe_id = self.item_id

        if self.portion_grams is None and self.serving_size_g is not None:
            self.portion_grams = self.serving_size_g

        if self.serving_size_g is None and self.portion_grams is not None and self.item_type == "food":
            self.serving_size_g = self.portion_grams

        if not any([self.food_id, self.recipe_id, self.portion_preset_id]):
            raise ValueError(
                "Must provide one of: food_id, recipe_id, item_id + item_type, or portion_preset_id"
            )

        return self
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "recipe_id": "123e4567-e89b-12d3-a456-426614174000",
                "portion_preset_id": "123e4567-e89b-12d3-a456-426614174099",
                "meal_type": "lunch",
                "meal_date": "2026-03-24",
                "quantity": 1.0,
                "meal_time": "12:15:00",
                "notes": "Log từ Vision AI",
                "was_ai_recognized": True,
                "ai_confidence": 0.94
            }
        }
    }


class FoodLogUpdate(BaseModel):
    """Schema for updating an existing food log entry (partial updates supported)"""

    quantity: Optional[Decimal] = Field(None, gt=0, description="Quantity multiplier (> 0)")
    serving_size_g: Optional[Decimal] = Field(None, gt=0, description="Serving size in grams (> 0)")
    portion_grams: Optional[Decimal] = Field(None, gt=0, description="Canonical grams-per-portion alias (> 0)")
    meal_type: Optional[str] = Field(
        None,
        pattern="^(breakfast|lunch|dinner|snack)$",
        description="Meal type (breakfast, lunch, dinner, snack)"
    )
    meal_time: Optional[time] = Field(None, description="Time of meal (optional)")
    notes: Optional[str] = Field(None, description="User notes about this meal")

    @field_validator("notes", mode="before")
    @classmethod
    def normalize_optional_strings(cls, value):
        if value in ("", None):
            return None
        return str(value).strip()

    @field_validator("portion_grams", "serving_size_g", "quantity", mode="before")
    @classmethod
    def normalize_decimal_inputs(cls, value):
        if value == "":
            return None
        return value

    @field_validator("meal_type", mode="before")
    @classmethod
    def normalize_meal_type(cls, value: Optional[str]) -> Optional[str]:
        if value in ("", None):
            return None
        return str(value).strip().lower()

    @model_validator(mode="after")
    def resolve_portion_fields(self) -> "FoodLogUpdate":
        if self.portion_grams is None and self.serving_size_g is not None:
            self.portion_grams = self.serving_size_g
        elif self.serving_size_g is None and self.portion_grams is not None:
            self.serving_size_g = self.portion_grams
        return self

    model_config = {
        "json_schema_extra": {
            "example": {
                "quantity": 1.5,
                "serving_size_g": 150.0,
                "meal_type": "lunch",
                "meal_time": "12:30:00",
                "notes": "Cập nhật khẩu phần"
            }
        }
    }



class FoodLogResponse(BaseModel):
    """Schema for food log response"""
    
    log_id: UUID
    food_name: str
    serving_size_g: Decimal
    quantity: Decimal
    calories: Decimal
    protein_g: Decimal
    carbs_g: Decimal
    fat_g: Decimal
    meal_type: str
    meal_date: date
    meal_time: Optional[time]
    notes: Optional[str]
    ai_prediction_correct: Optional[bool]
    was_ai_recognized: bool
    ai_confidence: Optional[Decimal]
    created_at: datetime
    
    
    @field_serializer(
        'serving_size_g', 'quantity', 'calories', 
        'protein_g', 'carbs_g', 'fat_g', 'ai_confidence'
    )
    def serialize_decimal(self, value: Decimal) -> Optional[float]:
        return float(value) if value is not None else 0.0
    
    model_config = ConfigDict(from_attributes=True)


class DailySummaryResponse(BaseModel):
    """Schema for daily nutrition summary"""
    
    date: date
    total_calories: float
    total_protein_g: float
    total_carbs_g: float
    total_fat_g: float
    meal_count: int
    meals_breakdown: Dict[str, float]
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "date": "2024-12-22",
                "total_calories": 1850.5,
                "total_protein_g": 92.3,
                "total_carbs_g": 215.7,
                "total_fat_g": 58.2,
                "meal_count": 4,
                "meals_breakdown": {
                    "breakfast": 450.0,
                    "lunch": 700.0,
                    "dinner": 600.0,
                    "snack": 100.5
                }
            }
        }
    }


# ==========================================
# WEIGHT LOG SCHEMAS
# ==========================================

class WeightLogCreate(BaseModel):
    """Schema for creating weight log"""
    
    weight_kg: Decimal = Field(..., gt=0, le=300)
    measured_date: date
    notes: Optional[str] = None
    
    @field_validator('weight_kg')
    @classmethod
    def validate_weight(cls, v):
        """Validate weight is reasonable"""
        if v < 20 or v > 300:
            raise ValueError('Weight must be between 20 and 300 kg')
        return v
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "weight_kg": 70.5,
                "measured_date": "2024-12-22",
                "notes": "Cân buổi sáng"
            }
        }
    }


class WeightLogResponse(BaseModel):
    """Schema for weight log response"""
    
    weight_log_id: UUID
    user_id: UUID
    weight_kg: Decimal
    measured_date: date
    notes: Optional[str]
    created_at: datetime
    
    @field_serializer('weight_kg')
    def serialize_weight(self, value: Decimal) -> float:
        return float(value) if value is not None else 0.0
    
    model_config = ConfigDict(from_attributes=True)
