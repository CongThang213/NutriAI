from pydantic import BaseModel, Field, HttpUrl, validator
from typing import List, Optional
from uuid import UUID
from datetime import datetime
from decimal import Decimal

# ==========================================
# INGREDIENT SCHEMAS
# ==========================================

class RecipeIngredientBase(BaseModel):
    ingredient_name: str = Field(..., min_length=1, max_length=255)
    quantity: Decimal = Field(..., gt=0, decimal_places=2)
    unit: str = Field(..., min_length=1, max_length=50)
    notes: Optional[str] = None
    food_id: Optional[UUID] = None
    order_index: Optional[int] = Field(0, ge=0)
class RecipeIngredientCreate(RecipeIngredientBase):
    pass

class RecipeIngredientResponse(RecipeIngredientBase):
    ingredient_id: UUID

    class Config:
        from_attributes = True

# ==========================================
# RECIPE SCHEMAS
# ==========================================

class RecipeBase(BaseModel):
    name_vi: str = Field(..., min_length=2, max_length=255)
    name_en: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    category: str = Field(..., min_length=2, max_length=100)
    cuisine_type: Optional[str] = None
    prep_time_minutes: Optional[int] = Field(None, ge=0)
    cook_time_minutes: Optional[int] = Field(None, ge=0)
    servings: int = Field(..., gt=0)
    difficulty_level: Optional[str] = Field(None, pattern="^(easy|medium|hard)$")
    instructions: Optional[str] = None
    instructions_steps: Optional[List[str]] = None
    image_url: Optional[str] = None
    video_url: Optional[str] = None
    is_public: bool = True
    tags: Optional[List[str]] = []

class RecipeCreate(RecipeBase):
    ingredients: List[RecipeIngredientCreate] = Field(..., min_items=1)

class RecipeUpdate(BaseModel):
    name_vi: Optional[str] = None
    category: Optional[str] = None
    servings: Optional[int] = None
    ingredients: Optional[List[RecipeIngredientCreate]] = None
    # Thêm các trường khác tùy nhu cầu

class RecipeResponse(RecipeBase):
    recipe_id: UUID
    calories_per_serving: Optional[Decimal] = None
    protein_per_serving: Optional[Decimal] = None
    carbs_per_serving: Optional[Decimal] = None
    fat_per_serving: Optional[Decimal] = None
    fiber_per_serving: Optional[Decimal] = None
    view_count: int
    favorite_count: int
    is_verified: bool
    created_by: Optional[UUID]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class RecipeDetailResponse(RecipeResponse):
    ingredients: List[RecipeIngredientResponse]
    is_favorited: bool = False # Field động từ Service

# ==========================================
# FAVORITE SCHEMAS
# ==========================================

class RecipeFavoriteCreate(BaseModel):
    notes: Optional[str] = None

class RecipeFavoriteResponse(BaseModel):
    favorite_id: UUID
    user_id: UUID
    recipe_id: UUID
    notes: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True