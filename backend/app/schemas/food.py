"""
Food Schemas

Pydantic models for food-related requests and responses
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from uuid import UUID
from decimal import Decimal


# ==========================================
# FOOD SERVING SCHEMAS
# ==========================================

class FoodServingResponse(BaseModel):
    """Schema for food serving response"""
    
    serving_id: UUID
    food_id: UUID
    description: str
    serving_size_g: Decimal
    is_default: bool
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "serving_id": "123e4567-e89b-12d3-a456-426614174000",
                "food_id": "123e4567-e89b-12d3-a456-426614174001",
                "description": "1 bát",
                "serving_size_g": 200.0,
                "is_default": True
            }
        }


# ==========================================
# FOOD SCHEMAS
# ==========================================

class FoodResponse(BaseModel):
    """Schema for food response"""
    
    food_id: UUID
    name_vi: str
    name_en: Optional[str]
    category: str
    cuisine_type: Optional[str]
    calories_per_100g: Decimal
    protein_per_100g: Decimal
    carbs_per_100g: Decimal
    fat_per_100g: Decimal
    fiber_per_100g: Optional[Decimal]
    sugar_per_100g: Optional[Decimal]
    image_url: Optional[str]
    is_verified: bool
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "food_id": "123e4567-e89b-12d3-a456-426614174000",
                "name_vi": "Cơm trắng",
                "name_en": "White Rice",
                "category": "grains",
                "cuisine_type": "vietnamese",
                "calories_per_100g": 130.0,
                "protein_per_100g": 2.7,
                "carbs_per_100g": 28.2,
                "fat_per_100g": 0.3,
                "fiber_per_100g": 0.4,
                "sugar_per_100g": 0.0,
                "image_url": None,
                "is_verified": True
            }
        }


class FoodWithServings(FoodResponse):
    """Food response with servings included"""
    
    servings: List[FoodServingResponse] = []


class FoodSearchResponse(BaseModel):
    """Schema for food search results"""
    
    total: int
    foods: List[FoodResponse]
    page: int
    page_size: int
    
    class Config:
        json_schema_extra = {
            "example": {
                "total": 100,
                "foods": [],
                "page": 1,
                "page_size": 20
            }
        }


class FoodCreate(BaseModel):
    """Schema for creating food (admin only)"""
    
    name_vi: str = Field(..., max_length=255)
    name_en: Optional[str] = Field(None, max_length=255)
    category: str = Field(..., max_length=100)
    cuisine_type: Optional[str] = Field(None, max_length=50)
    calories_per_100g: Decimal = Field(..., ge=0)
    protein_per_100g: Decimal = Field(0, ge=0)
    carbs_per_100g: Decimal = Field(0, ge=0)
    fat_per_100g: Decimal = Field(0, ge=0)
    fiber_per_100g: Optional[Decimal] = Field(0, ge=0)
    sugar_per_100g: Optional[Decimal] = Field(0, ge=0)
    sodium_per_100g: Optional[Decimal] = Field(0, ge=0)
    barcode: Optional[str] = Field(None, max_length=50)
    image_url: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "name_vi": "Phở bò",
                "name_en": "Beef Pho",
                "category": "soup",
                "cuisine_type": "vietnamese",
                "calories_per_100g": 85.0,
                "protein_per_100g": 5.2,
                "carbs_per_100g": 11.0,
                "fat_per_100g": 2.5
            }
        }