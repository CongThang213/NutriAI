"""
Meal Planning Models

Tables:
- meal_plans: User meal plans with settings
- meal_plan_items: Individual meals in the plan
"""

from sqlalchemy import (
    Column, String, Boolean, Date, Integer, Text,
    DECIMAL, ForeignKey, CheckConstraint, Index, text
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
import uuid

from app.database import Base
from app.models.base import TimestampMixin, SoftDeleteMixin


# ==========================================
# 1. MEAL PLAN MODEL
# ==========================================

class MealPlan(Base, TimestampMixin, SoftDeleteMixin):
    """
    Meal plan for multiple days
    
    Features:
    - Soft delete support
    - JSONB for flexible preferences
    - Date range validation
    - Tracks completion status
    
    Relationships:
    - Many-to-1 with User
    - 1-to-many with MealPlanItem
    """
    
    __tablename__ = "meal_plans"
    
    # ============ PRIMARY KEY ============
    plan_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Unique meal plan identifier"
    )
    
    # ============ FOREIGN KEY ============
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.user_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="User who owns this plan"
    )
    
    # ============ BASIC INFO ============
    plan_name = Column(
        String(255),
        nullable=False,
        comment="Name of the meal plan (e.g., 'My Week', 'Healthy January')"
    )
    
    start_date = Column(
        Date,
        nullable=False,
        comment="Plan start date"
    )
    
    end_date = Column(
        Date,
        nullable=False,
        comment="Plan end date"
    )
    
    # ============ MEAL PLAN SETTINGS ============
    prep_time_minutes = Column(
        Integer,
        nullable=True,
        comment="Average prep time per meal (optional)"
    )
    
    cook_time_minutes = Column(
        Integer,
        nullable=True,
        comment="Average cook time per meal (optional)"
    )
    
    servings = Column(
        Integer,
        default=1,
        nullable=False,
        comment="Default servings per meal"
    )
    
    difficulty_level = Column(
        String(50),
        nullable=True,
        comment="Difficulty level (easy, medium, hard)"
    )
    
    # ============ PREFERENCES (JSONB) ============
    preferences = Column(
        JSONB,
        default={},
        nullable=False,
        comment="Flexible preferences storage (categories, tags, dietary restrictions)"
    )
    
    # Example preferences structure:
    # {
    #   "categories": ["Soup", "Main dish"],
    #   "tags": ["vegetarian", "low-carb"],
    #   "max_cook_time": 45,
    #   "exclude_ingredients": ["peanuts", "shellfish"],
    #   "dietary_restrictions": ["gluten-free"]
    # }
    
    # ============ STATUS ============
    is_active = Column(
        Boolean,
        default=True,
        nullable=False,
        index=True,
        comment="Is this plan currently active?"
    )
    
    is_completed = Column(
        Boolean,
        default=False,
        nullable=False,
        comment="Has user completed this plan?"
    )
    
    # ============ RELATIONSHIPS ============
    user = relationship(
        "User",
        back_populates="meal_plans",
        foreign_keys=[user_id]
    )
    
    items = relationship(
        "MealPlanItem",
        back_populates="meal_plan",
        cascade="all, delete-orphan",
        order_by="MealPlanItem.day_date, MealPlanItem.order_index"
    )
    
    # ============ CONSTRAINTS ============
    __table_args__ = (
        CheckConstraint(
            "end_date >= start_date",
            name="valid_date_range"
        ),
        CheckConstraint(
            "prep_time_minutes >= 0",
            name="valid_meal_plan_prep_time"
        ),
        CheckConstraint(
            "cook_time_minutes >= 0",
            name="valid_meal_plan_cook_time"
        ),
        CheckConstraint(
            "servings > 0",
            name="valid_meal_plan_servings"
        ),
        CheckConstraint(
            "difficulty_level IN ('easy', 'medium', 'hard')",
            name="valid_meal_plan_difficulty"
        ),
        Index(
            "one_active_meal_plan_per_user_idx",
            "user_id",
            unique=True,
            postgresql_where=text("is_active IS TRUE AND is_deleted IS FALSE")
        ),
    )
    
    # ============ METHODS ============
    def __repr__(self):
        return f"<MealPlan(plan_id={self.plan_id}, name={self.plan_name})>"
    
    @property
    def duration_days(self) -> int:
        """Calculate plan duration in days"""
        return (self.end_date - self.start_date).days + 1
    
    @property
    def total_meals(self) -> int:
        """Get total number of meals in plan"""
        return len(self.items)
    
    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            "plan_id": str(self.plan_id),
            "user_id": str(self.user_id),
            "plan_name": self.plan_name,
            "start_date": self.start_date.isoformat(),
            "end_date": self.end_date.isoformat(),
            "duration_days": self.duration_days,
            "prep_time_minutes": self.prep_time_minutes,
            "cook_time_minutes": self.cook_time_minutes,
            "servings": self.servings,
            "difficulty_level": self.difficulty_level,
            "preferences": self.preferences,
            "is_active": self.is_active,
            "is_completed": self.is_completed,
            "total_meals": self.total_meals,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }


# ==========================================
# 2. MEAL PLAN ITEM MODEL
# ==========================================

class MealPlanItem(Base, TimestampMixin, SoftDeleteMixin):
    """
    Individual meal item in a meal plan
    
    Features:
    - Snapshot nutrition data (like FoodLog)
    - Links to recipes OR foods
    - Flexible quantity with units
    - Order index for meal sequence
    
    Relationships:
    - Many-to-1 with MealPlan
    - Many-to-1 with Food (optional)
    """
    
    __tablename__ = "meal_plan_items"
    
    # ============ PRIMARY KEY ============
    item_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Unique meal plan item identifier"
    )
    
    # ============ FOREIGN KEYS ============
    meal_plan_id = Column(
        UUID(as_uuid=True),
        ForeignKey("meal_plans.plan_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Reference to meal plan"
    )
    
    food_id = Column(
        UUID(as_uuid=True),
        ForeignKey("foods.food_id", ondelete="CASCADE"),
        nullable=True,
        comment="Reference to food (optional, mutually exclusive with recipe_id)"
    )

    recipe_id = Column(
        UUID(as_uuid=True),
        ForeignKey("recipes.recipe_id", ondelete="CASCADE"),
        nullable=True,
        index=True,
        comment="Reference to recipe (optional, mutually exclusive with food_id)"
    )
    
    # ============ MEAL INFO ============
    day_date = Column(
        Date,
        nullable=False,
        index=True,
        comment="Date this meal is scheduled"
    )
    
    meal_type = Column(
        String(50),
        nullable=False,
        comment="Meal type (breakfast, lunch, dinner, snack)"
    )
    
    # ============ QUANTITY INFO ============
    serving_size_g = Column(
        DECIMAL(8, 2),
        nullable=False,
        comment="Serving size in grams"
    )
    
    quantity = Column(
        DECIMAL(8, 2),
        default=1.0,
        nullable=False,
        comment="Quantity multiplier (e.g., 1.5 servings)"
    )
    
    unit = Column(
        String(50),
        nullable=True,
        comment="Unit of measurement (serving, cup, gram, etc.)"
    )
    
    # ============ SNAPSHOT NUTRITION ============
    # Store calculated nutrition at plan creation time
    # This prevents changes if the food/recipe is updated later
    
    calories = Column(
        DECIMAL(8, 2),
        nullable=True,
        comment="Total calories for this item"
    )
    
    protein_g = Column(
        DECIMAL(6, 2),
        nullable=True,
        comment="Total protein in grams"
    )
    
    carbs_g = Column(
        DECIMAL(6, 2),
        nullable=True,
        comment="Total carbs in grams"
    )
    
    fat_g = Column(
        DECIMAL(6, 2),
        nullable=True,
        comment="Total fat in grams"
    )
    
    # ============ ORDERING & NOTES ============
    order_index = Column(
        Integer,
        default=0,
        nullable=False,
        comment="Display order within the day (0 = first meal)"
    )
    
    notes = Column(
        Text,
        nullable=True,
        comment="Additional notes (e.g., 'Recipe: Phở bò', preparation tips)"
    )
    
    # ============ RELATIONSHIPS ============
    meal_plan = relationship(
        "MealPlan",
        back_populates="items"
    )
    
    food = relationship(
        "Food",
        foreign_keys=[food_id]
    )

    recipe = relationship(
        "Recipe",
        foreign_keys=[recipe_id]
    )

    @property
    def item_name(self) -> str:
        if self.recipe and getattr(self.recipe, "name_vi", None):
            return self.recipe.name_vi
        if self.food and getattr(self.food, "name_vi", None):
            return self.food.name_vi
        if self.notes:
            return self.notes
        return "Món ăn"
    
    # ============ CONSTRAINTS ============
    __table_args__ = (
        CheckConstraint(
            "meal_type IN ('breakfast', 'lunch', 'dinner', 'snack')",
            name="valid_meal_plan_item_meal_type"
        ),
        CheckConstraint(
            "serving_size_g > 0",
            name="valid_meal_plan_item_serving_size"
        ),
        CheckConstraint(
            "quantity > 0",
            name="valid_meal_plan_item_quantity"
        ),
        CheckConstraint(
            "calories >= 0",
            name="valid_meal_plan_item_calories"
        ),
        CheckConstraint(
            "order_index >= 0",
            name="valid_order_index"
        ),
        CheckConstraint(
            "(food_id IS NOT NULL AND recipe_id IS NULL) OR (food_id IS NULL AND recipe_id IS NOT NULL)",
            name="check_meal_plan_item_food_or_recipe_not_both"
        ),
    )
    
    # ============ METHODS ============
    def __repr__(self):
        return f"<MealPlanItem(item_id={self.item_id}, meal_type={self.meal_type}, date={self.day_date})>"
    
    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            "item_id": str(self.item_id),
            "meal_plan_id": str(self.meal_plan_id),
            "food_id": str(self.food_id) if self.food_id else None,
            "recipe_id": str(self.recipe_id) if self.recipe_id else None,
            "day_date": self.day_date.isoformat(),
            "meal_type": self.meal_type,
            "serving_size_g": float(self.serving_size_g) if self.serving_size_g else None,
            "quantity": float(self.quantity) if self.quantity else None,
            "unit": self.unit,
            "calories": float(self.calories) if self.calories else None,
            "protein_g": float(self.protein_g) if self.protein_g else None,
            "carbs_g": float(self.carbs_g) if self.carbs_g else None,
            "fat_g": float(self.fat_g) if self.fat_g else None,
            "order_index": self.order_index,
            "notes": self.notes
        }
    
    @property
    def total_nutrition(self) -> dict:
        """Get total nutrition for this item"""
        return {
            "calories": float(self.calories) if self.calories else 0,
            "protein_g": float(self.protein_g) if self.protein_g else 0,
            "carbs_g": float(self.carbs_g) if self.carbs_g else 0,
            "fat_g": float(self.fat_g) if self.fat_g else 0
        }