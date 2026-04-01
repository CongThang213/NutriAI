"""
Recipe Models
Tables for recipe management system
"""

from sqlalchemy import Column, String, Boolean, Integer, Text, DECIMAL, ForeignKey, CheckConstraint, Index
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import relationship
import uuid
from sqlalchemy.dialects.postgresql import JSONB
from app.database import Base
from app.models.base import TimestampMixin, SoftDeleteMixin


# ==========================================
# 1. RECIPE MODEL
# ==========================================

class Recipe(Base, TimestampMixin, SoftDeleteMixin):
    """
    Recipe with ingredients and instructions
    
    Relationships:
    - 1-to-many with RecipeIngredient
    - Many-to-many with User (favorites)
    """
    
    __tablename__ = "recipes"
    
    # ============ PRIMARY KEY ============
    recipe_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Unique recipe identifier"
    )
    
    # ============ BASIC INFO ============
    name_vi = Column(
        String(255),
        nullable=False,
        index=True,
        comment="Recipe name in Vietnamese"
    )
    
    name_en = Column(
        String(255),
        nullable=True,
        comment="Recipe name in English"
    )
    
    description = Column(
        Text,
        nullable=True,
        comment="Short description"
    )
    
    category = Column(
        String(100),
        nullable=False,
        index=True,
        comment="Recipe category (main dish, soup, dessert, etc.)"
    )
    
    cuisine_type = Column(
        String(50),
        nullable=True,
        comment="Cuisine type (Vietnamese, Western, etc.)"
    )
    
    # ============ COOKING INFO ============
    prep_time_minutes = Column(
        Integer,
        nullable=True,
        comment="Preparation time in minutes"
    )
    
    cook_time_minutes = Column(
        Integer,
        nullable=True,
        comment="Cooking time in minutes"
    )
    
    servings = Column(
        Integer,
        default=1,
        nullable=False,
        comment="Number of servings this recipe makes"
    )
    
    difficulty_level = Column(
        String(50),
        nullable=True,
        comment="Difficulty level (easy, medium, hard)"
    )
    
    # ============ INSTRUCTIONS ============
    instructions = Column(
        Text,
        nullable=True,
        comment="Step-by-step cooking instructions"
    )
    
    # Store as JSON array for structured steps
    instructions_steps = Column(
        JSONB,
        nullable=True,
        comment="Structured cooking steps"
    )
    
    # ============ NUTRITION (Per Serving) ============
    calories_per_serving = Column(
        DECIMAL(8, 2),
        nullable=True,
        comment="Calories per serving"
    )
    
    protein_per_serving = Column(
        DECIMAL(6, 2),
        nullable=True,
        comment="Protein in grams per serving"
    )
    
    carbs_per_serving = Column(
        DECIMAL(6, 2),
        nullable=True,
        comment="Carbs in grams per serving"
    )
    
    fat_per_serving = Column(
        DECIMAL(6, 2),
        nullable=True,
        comment="Fat in grams per serving"
    )
    
    fiber_per_serving = Column(
        DECIMAL(6, 2),
        nullable=True,
        comment="Fiber in grams per serving"
    )
    
    # ============ MEDIA ============
    image_url = Column(
        Text,
        nullable=True,
        comment="URL to recipe image"
    )
    
    video_url = Column(
        Text,
        nullable=True,
        comment="URL to cooking video"
    )
    
    # ============ METADATA ============
    source = Column(
        String(100),
        nullable=True,
        comment="Recipe source (admin, user_submitted, imported)"
    )
    
    is_verified = Column(
        Boolean,
        default=False,
        nullable=False,
        index=True,
        comment="Admin verified status"
    )
    
    is_public = Column(
        Boolean,
        default=True,
        nullable=False,
        comment="Is recipe public or private"
    )
    
    created_by = Column(
        UUID(as_uuid=True),
        ForeignKey("users.user_id", ondelete="SET NULL"),
        nullable=True,
        comment="User who created this recipe"
    )
    
    tags = Column(
        ARRAY(String),
        default=list,
        comment="Tags for recipe (vegetarian, low-carb, etc.)"
    )
    
    # ============ STATISTICS ============
    view_count = Column(
        Integer,
        default=0,
        nullable=False,
        comment="Number of times recipe was viewed"
    )
    
    favorite_count = Column(
        Integer,
        default=0,
        nullable=False,
        comment="Number of users who favorited"
    )
    
    # ============ RELATIONSHIPS ============
    ingredients = relationship(
        "RecipeIngredient",
        back_populates="recipe",
        cascade="all, delete-orphan"
    )
    
    favorites = relationship(
        "RecipeFavorite",
        back_populates="recipe",
        cascade="all, delete-orphan"
    )
    
    creator = relationship(
        "User",
        foreign_keys=[created_by]
    )
    
    # 1-to-many: Recipe → PortionPreset
    portion_presets = relationship(
        "PortionPreset",
        back_populates="recipe",
        cascade="all, delete-orphan",
        order_by="PortionPreset.sort_order"
    )
    
    # ============ CONSTRAINTS ============
    __table_args__ = (
        CheckConstraint(
            "prep_time_minutes >= 0",
            name="valid_prep_time"
        ),
        CheckConstraint(
            "cook_time_minutes >= 0",
            name="valid_cook_time"
        ),
        CheckConstraint(
            "servings > 0",
            name="valid_servings"
        ),
        CheckConstraint(
            "difficulty_level IN ('easy', 'medium', 'hard')",
            name="valid_difficulty"
        ),
        CheckConstraint(
            "calories_per_serving >= 0",
            name="valid_recipe_calories"
        ),
        Index('idx_recipe_category_verified', 'category', 'is_verified'),
        Index('idx_recipe_created_by', 'created_by'),
    )
    
    def __repr__(self):
        return f"<Recipe(recipe_id={self.recipe_id}, name_vi={self.name_vi})>"
    
    @property
    def total_time_minutes(self):
        """Calculate total cooking time"""
        prep = self.prep_time_minutes or 0
        cook = self.cook_time_minutes or 0
        return prep + cook


# ==========================================
# 2. RECIPE INGREDIENT MODEL
# ==========================================

class RecipeIngredient(Base, TimestampMixin, SoftDeleteMixin):
    """
    Ingredients for a recipe (many-to-one with Recipe)
    Links to Food table for nutrition calculation
    """
    
    __tablename__ = "recipe_ingredients"
    
    # ============ PRIMARY KEY ============
    ingredient_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    
    # ============ FOREIGN KEYS ============
    recipe_id = Column(
        UUID(as_uuid=True),
        ForeignKey("recipes.recipe_id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    food_id = Column(
        UUID(as_uuid=True),
        ForeignKey("foods.food_id", ondelete="SET NULL"),
        nullable=True,
        comment="Reference to food database"
    )
    
    # ============ INGREDIENT INFO ============
    ingredient_name = Column(
        String(255),
        nullable=False,
        comment="Ingredient name (snapshot if food deleted)"
    )
    
    quantity = Column(
        DECIMAL(8, 2),
        nullable=False,
        comment="Quantity amount"
    )
    
    unit = Column(
        String(50),
        nullable=False,
        comment="Unit (gram, cup, tablespoon, etc.)"
    )
    
    notes = Column(
        Text,
        nullable=True,
        comment="Preparation notes (chopped, diced, etc.)"
    )
    
    order_index = Column(
        Integer,
        default=0,
        nullable=False,
        comment="Display order in ingredient list"
    )
    
    # ============ RELATIONSHIPS ============
    recipe = relationship(
        "Recipe",
        back_populates="ingredients"
    )
    
    food = relationship(
        "Food"
    )
    
    # ============ CONSTRAINTS ============
    __table_args__ = (
        CheckConstraint(
            "quantity > 0",
            name="valid_ingredient_quantity"
        ),
    )
    
    def __repr__(self):
        return f"<RecipeIngredient(recipe_id={self.recipe_id}, name={self.ingredient_name})>"


# ==========================================
# 3. RECIPE FAVORITE MODEL
# ==========================================

class RecipeFavorite(Base, TimestampMixin, SoftDeleteMixin):
    """
    User's favorite recipes (many-to-many relationship)
    """
    
    __tablename__ = "recipe_favorites"
    
    # ============ PRIMARY KEY ============
    favorite_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    
    # ============ FOREIGN KEYS ============
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.user_id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    recipe_id = Column(
        UUID(as_uuid=True),
        ForeignKey("recipes.recipe_id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    # ============ METADATA ============
    notes = Column(
        Text,
        nullable=True,
        comment="User's personal notes about recipe"
    )
    
    # ============ RELATIONSHIPS ============
    user = relationship(
        "User"
    )
    
    recipe = relationship(
        "Recipe",
        back_populates="favorites"
    )
    
    # ============ CONSTRAINTS ============
    __table_args__ = (
        Index('idx_user_recipe_unique', 'user_id', 'recipe_id', unique=True),
    )
    
    def __repr__(self):
        return f"<RecipeFavorite(user_id={self.user_id}, recipe_id={self.recipe_id})>"