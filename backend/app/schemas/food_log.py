"""
Food Logging Schemas

Pydantic models for food logging requests and responses
"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional, Dict
from datetime import date, time, datetime
from uuid import UUID
from decimal import Decimal


# ==========================================
# FOOD LOG SCHEMAS
# ==========================================

class FoodLogCreate(BaseModel):
    """Schema for creating food log"""
    
    food_id: UUID
    serving_id: UUID
    meal_type: str = Field(
        ...,
        pattern="^(breakfast|lunch|dinner|snack)$"
    )
    meal_date: date
    quantity: Decimal = Field(default=1.0, gt=0)
    meal_time: Optional[time] = None
    notes: Optional[str] = None
    image_url: Optional[str] = None
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "food_id": "123e4567-e89b-12d3-a456-426614174000",
                "serving_id": "123e4567-e89b-12d3-a456-426614174001",
                "meal_type": "breakfast",
                "meal_date": "2024-12-22",
                "quantity": 1.0,
                "meal_time": "08:30:00",
                "notes": "Bữa sáng ngon"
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
    was_ai_recognized: bool
    ai_confidence: Optional[Decimal]
    created_at: datetime
    
    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "example": {
                "log_id": "123e4567-e89b-12d3-a456-426614174000",
                "food_name": "Cơm trắng",
                "serving_size_g": 200.0,
                "quantity": 1.0,
                "calories": 260.0,
                "protein_g": 5.4,
                "carbs_g": 56.4,
                "fat_g": 0.6,
                "meal_type": "breakfast",
                "meal_date": "2024-12-22",
                "meal_time": "08:30:00",
                "notes": "Bữa sáng ngon",
                "was_ai_recognized": False,
                "ai_confidence": None,
                "created_at": "2024-12-22T08:30:00"
            }
        }
    }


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
    weight_kg: Decimal
    measured_date: date
    notes: Optional[str]
    created_at: datetime
    
    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "example": {
                "weight_log_id": "123e4567-e89b-12d3-a456-426614174000",
                "weight_kg": 70.5,
                "measured_date": "2024-12-22",
                "notes": "Cân buổi sáng",
                "created_at": "2024-12-22T07:00:00"
            }
        }
    }