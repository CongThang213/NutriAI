"""
Food Related Models

Tables:
- foods: Master food database with nutrition info
- food_servings: Serving sizes for foods (1 bowl, 1 cup, 100g, etc.)
"""

from sqlalchemy import (
    Column, String, Boolean, Integer, Text,
    DECIMAL, ForeignKey, CheckConstraint, UniqueConstraint
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base
from app.models.base import TimestampMixin, SoftDeleteMixin
import uuid


# ==========================================
# 1. FOOD MODEL
# ==========================================

class Food(Base, TimestampMixin, SoftDeleteMixin):
    """
    Master food database with nutrition information per 100g
    
    Relationships:
    - 1-to-many with FoodServing
    - 1-to-many with FoodLog (will create later)
    """
    
    __tablename__ = "foods"
    
    # ============ PRIMARY KEY ============
    food_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Unique food identifier"
    )
    
    # ============ BASIC INFO ============
    name_vi = Column(
        String(255),
        nullable=False,
        index=True,
        comment="Food name in Vietnamese"
    )
    
    name_en = Column(
        String(255),
        nullable=True,
        comment="Food name in English"
    )
    
    description = Column(
        Text,
        nullable=True,
        comment="Food description"
    )
    
    category = Column(
        String(100),
        nullable=False,
        index=True,
        comment="Food category (e.g., grains, vegetables, meat)"
    )
    
    cuisine_type = Column(
        String(50),
        nullable=True,
        comment="Cuisine type (Vietnamese, Western, etc.)"
    )
    
    # ============ NUTRITION INFO (per 100g) ============
    calories_per_100g = Column(
        DECIMAL(8, 2),
        nullable=False,
        comment="Calories per 100g"
    )
    
    protein_per_100g = Column(
        DECIMAL(6, 2),
        default=0,
        comment="Protein in grams per 100g"
    )
    
    carbs_per_100g = Column(
        DECIMAL(6, 2),
        default=0,
        comment="Carbohydrates in grams per 100g"
    )
    
    fat_per_100g = Column(
        DECIMAL(6, 2),
        default=0,
        comment="Fat in grams per 100g"
    )
    
    # ============ ADDITIONAL INFO ============
    
    image_url = Column(
        Text,
        nullable=True,
        comment="URL to food image"
    )
    
    source = Column(
        String(100),
        nullable=True,
        comment="Data source (admin, usda, user_submitted)"
    )
    
    is_verified = Column(
        Boolean,
        default=False,
        nullable=False,
        index=True,
        comment="Admin verified status"
    )
    
    created_by = Column(
        UUID(as_uuid=True),
        ForeignKey("users.user_id", ondelete="SET NULL"),
        nullable=True,
        comment="User who created this food"
    )
    
    # ============ RELATIONSHIPS ============
    
    # 1-to-many: Food → FoodServing
    servings = relationship(
        "FoodServing",
        back_populates="food",
        cascade="all, delete-orphan"
    )
    
    # 1-to-many: Food → PortionPreset
    portion_presets = relationship(
        "PortionPreset",
        back_populates="food",
        cascade="all, delete-orphan",
        order_by="PortionPreset.sort_order"
    )
    
    # 1-to-many: Food → FoodLog (will add later)
    # food_logs = relationship("FoodLog", back_populates="food")
    
    # Many-to-1: Food → User (creator)
    creator = relationship(
        "User",
        back_populates="created_foods",
        foreign_keys=[created_by]
    )
    
    # ============ CONSTRAINTS ============
    __table_args__ = (
        CheckConstraint(
            "calories_per_100g >= 0",
            name="valid_calories"
        ),
        CheckConstraint(
            "protein_per_100g >= 0",
            name="valid_protein"
        ),
        CheckConstraint(
            "carbs_per_100g >= 0",
            name="valid_carbs"
        ),
        CheckConstraint(
            "fat_per_100g >= 0",
            name="valid_fat"
        ),
        CheckConstraint(
            "source IN ('admin', 'usda', 'user_submitted')",
            name="valid_source"
        ),
    )
    
    # ============ METHODS ============
    def __repr__(self):
        return f"<Food(food_id={self.food_id}, name_vi={self.name_vi})>"
    
    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            "food_id": str(self.food_id),
            "name_vi": self.name_vi,
            "name_en": self.name_en,
            "category": self.category,
            "calories_per_100g": float(self.calories_per_100g),
            "protein_per_100g": float(self.protein_per_100g) if self.protein_per_100g else 0,
            "carbs_per_100g": float(self.carbs_per_100g) if self.carbs_per_100g else 0,
            "fat_per_100g": float(self.fat_per_100g) if self.fat_per_100g else 0,
            "is_verified": self.is_verified,
            "image_url": self.image_url,
            "is_deleted": self.is_deleted,
        }


# ==========================================
# 2. FOOD SERVING MODEL
# ==========================================

class FoodServing(Base, TimestampMixin, SoftDeleteMixin):
    """
    Food serving sizes (e.g., "1 bát", "1 chén", "100g")
    
    Relationship:
    - Many-to-1 with Food
    """
    
    __tablename__ = "food_servings"
    
    # ============ PRIMARY KEY ============
    serving_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Unique serving identifier"
    )
    
    # ============ FOREIGN KEY ============
    food_id = Column(
        UUID(as_uuid=True),
        ForeignKey("foods.food_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Reference to food"
    )
    
    # ============ SERVING INFO ============
    description = Column(
        String(255),
        nullable=False,
        comment="Serving description (e.g., '1 bát', '1 chén')"
    )
    
    serving_size_g = Column(
        DECIMAL(8, 2),
        nullable=False,
        comment="Serving size in grams"
    )
    
    is_default = Column(
        Boolean,
        default=False,
        nullable=False,
        comment="Is this the default serving for this food?"
    )
    
    # ============ RELATIONSHIPS ============
    food = relationship(
        "Food",
        back_populates="servings"
    )
    
    # ============ CONSTRAINTS ============
    __table_args__ = (
        CheckConstraint(
            "serving_size_g > 0",
            name="valid_serving_size"
        ),
        UniqueConstraint(
            "food_id", "description",
            name="unique_serving_per_food"
        ),
    )
    
    # ============ METHODS ============
    def __repr__(self):
        return f"<FoodServing(food_id={self.food_id}, description={self.description})>"
    
    def calculate_nutrition(self):
        """Calculate nutrition for this serving size"""
        multiplier = float(self.serving_size_g) / 100.0
        return {
            "serving_description": self.description,
            "serving_size_g": float(self.serving_size_g),
            "calories": float(self.food.calories_per_100g) * multiplier,
            "protein_g": float(self.food.protein_per_100g) * multiplier,
            "carbs_g": float(self.food.carbs_per_100g) * multiplier,
            "fat_g": float(self.food.fat_per_100g) * multiplier,
        }


# ==========================================
# 3. PORTION PRESET MODEL
# ==========================================

class PortionPreset(Base, TimestampMixin):
    """
    Portion presets for common serving sizes with flexible unit system
    
    Supports BOTH foods (raw ingredients) AND recipes (prepared dishes):
    - RECIPES (priority): "Phở bò", "Ức gà nướng", "Cơm tấm" - prepared meals
    - FOODS: "Trứng gà", "Cà chua", "Thịt bò" - raw ingredients
    
    Supports different unit types:
    - bowl (tô): For soups and noodles
    - plate (dĩa): For rice dishes
    - piece (ổ, quả, miếng): For bread, eggs, fruits
    - can (lon): For canned drinks
    - bottle (chai): For bottled drinks
    - glass (ly): For drinks
    - pack (gói): For snacks
    - slice (miếng): For pizza, cake
    
    Examples:
        Recipe - Phở bò:
        - Tô nhỏ (350g)
        - Tô vừa (500g) [default]
        - Tô lớn (650g)
        
        Food - Trứng gà:
        - 1 quả (50g) [default]
        - 2 quả (100g)
        - 3 quả (150g)
    """
    
    __tablename__ = "portion_presets"
    
    # ============ PRIMARY KEY ============
    preset_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Unique preset identifier"
    )
    
    # ============ FOREIGN KEYS ============
    # Either food_id OR recipe_id must be set (enforced by CHECK constraint)
    food_id = Column(
        UUID(as_uuid=True),
        ForeignKey("foods.food_id", ondelete="CASCADE"),
        nullable=True,  # Changed to nullable - XOR with recipe_id
        index=True,
        comment="Reference to food (raw ingredient)"
    )
    
    recipe_id = Column(
        UUID(as_uuid=True),
        ForeignKey("recipes.recipe_id", ondelete="CASCADE"),
        nullable=True,  # Either food_id or recipe_id
        index=True,
        comment="Reference to recipe (prepared dish) - PRIORITY for Vision AI"
    )
    
    # ============ SIZE INFO ============
    size_label = Column(
        String(50),
        nullable=False,
        comment="Size identifier: small, medium, large, standard, single, double"
    )
    
    display_name_vi = Column(
        String(100),
        nullable=False,
        comment="Vietnamese display name: Tô nhỏ, Dĩa vừa, 1 ổ, 1 quả"
    )
    
    display_name_en = Column(
        String(100),
        nullable=True,
        comment="English display name: Small bowl, Medium plate, 1 piece"
    )
    
    # ============ UNIT SYSTEM ============
    unit_type = Column(
        String(30),
        nullable=False,
        comment="Unit type: bowl, plate, piece, can, bottle, glass, pack, slice"
    )
    
    unit_display_vi = Column(
        String(50),
        nullable=False,
        comment="Vietnamese unit: tô, dĩa, ổ, quả, lon, chai, ly, gói, miếng"
    )
    
    unit_display_en = Column(
        String(50),
        nullable=True,
        comment="English unit: bowl, plate, piece, can, bottle, glass, pack, slice"
    )
    
    # ============ PORTION DATA ============
    grams = Column(
        Integer,
        nullable=False,
        comment="Weight in grams"
    )
    
    # ============ METADATA ============
    is_default = Column(
        Boolean,
        nullable=False,
        default=False,
        index=True,
        comment="Default selection for this food"
    )
    
    sort_order = Column(
        Integer,
        nullable=False,
        default=0,
        comment="Display order (ascending: small -> large)"
    )
    
    # ============ RELATIONSHIPS ============
    # Many-to-1: PortionPreset → Food
    food = relationship(
        "Food",
        back_populates="portion_presets"
    )
    
    # Many-to-1: PortionPreset → Recipe
    recipe = relationship(
        "Recipe",
        back_populates="portion_presets"
    )
    
    # ============ CONSTRAINTS ============
    __table_args__ = (
        CheckConstraint(
            "grams > 0",
            name="positive_grams"
        ),
        # XOR constraint: Only one of food_id or recipe_id can be set
        CheckConstraint(
            "(food_id IS NOT NULL AND recipe_id IS NULL) OR (food_id IS NULL AND recipe_id IS NOT NULL)",
            name="check_food_or_recipe_not_both"
        ),
        # Unique: Each food/recipe can have only one preset per size
        UniqueConstraint(
            "food_id", "recipe_id", "size_label",
            name="uq_portion_preset_item_size",
            postgresql_nulls_not_distinct=True,
        ),
    )
    
    # ============ METHODS ============
    def __repr__(self):
        item_id = self.recipe_id if self.recipe_id else self.food_id
        item_type = "recipe" if self.recipe_id else "food"
        return f"<PortionPreset({item_type}_id={item_id}, display={self.display_name_vi}, grams={self.grams})>"

    def _get_recipe_reference_grams(self) -> float:
        """Resolve the recipe's canonical serving grams for nutrition scaling."""
        recipe = self.recipe
        if not recipe:
            return float(self.grams)

        default_preset = next(
            (preset for preset in recipe.portion_presets if preset.is_default),
            None
        )
        if default_preset and default_preset.grams:
            return float(default_preset.grams)

        if self.is_default and self.grams:
            return float(self.grams)

        if recipe.portion_presets:
            fallback = sorted(
                recipe.portion_presets,
                key=lambda preset: (preset.sort_order, preset.grams)
            )[0]
            if fallback.grams:
                return float(fallback.grams)

        return 400.0
    
    def calculate_nutrition(self):
        """Calculate nutrition for this portion size
        
        Handles both foods (per 100g) and recipes (per serving)
        """
        # Determine if this is a recipe or food
        if self.recipe_id:
            recipe = self.recipe
            reference_grams = self._get_recipe_reference_grams()
            multiplier = float(self.grams) / reference_grams if reference_grams > 0 else 1.0
            return {
                "preset_id": str(self.preset_id),
                "display_name": self.display_name_vi,
                "unit": self.unit_display_vi,
                "grams": self.grams,
                "item_type": "recipe",
                "item_id": str(self.recipe_id),
                "item_name": recipe.name_vi,
                "reference_portion_grams": round(reference_grams, 1),
                "calories": round(float(recipe.calories_per_serving or 0) * multiplier, 1),
                "protein_g": round(float(recipe.protein_per_serving or 0) * multiplier, 1),
                "carbs_g": round(float(recipe.carbs_per_serving or 0) * multiplier, 1),
                "fat_g": round(float(recipe.fat_per_serving or 0) * multiplier, 1),
            }
        else:
            # Food: nutrition is per 100g, calculate multiplier
            multiplier = float(self.grams) / 100.0
            food = self.food
            return {
                "preset_id": str(self.preset_id),
                "display_name": self.display_name_vi,
                "unit": self.unit_display_vi,
                "grams": self.grams,
                "item_type": "food",
                "item_id": str(self.food_id),
                "item_name": food.name_vi,
                "calories": round(float(food.calories_per_100g) * multiplier, 1),
                "protein_g": round(float(food.protein_per_100g or 0) * multiplier, 1),
                "carbs_g": round(float(food.carbs_per_100g or 0) * multiplier, 1),
                "fat_g": round(float(food.fat_per_100g or 0) * multiplier, 1),
            }
    
    def to_dict(self):
        """Convert to dictionary for API response"""
        base_dict = {
            "preset_id": str(self.preset_id),
            "size_label": self.size_label,
            "display_name_vi": self.display_name_vi,
            "display_name_en": self.display_name_en,
            "unit_type": self.unit_type,
            "unit_display_vi": self.unit_display_vi,
            "unit_display_en": self.unit_display_en,
            "grams": self.grams,
            "is_default": self.is_default,
            "sort_order": self.sort_order,
            "item_type": "recipe" if self.recipe_id else "food",
        }
        
        # Add item-specific info
        if self.recipe_id:
            base_dict["recipe_id"] = str(self.recipe_id)
            base_dict["recipe_name"] = self.recipe.name_vi
        else:
            base_dict["food_id"] = str(self.food_id)
            base_dict["food_name"] = self.food.name_vi
        
        return base_dict
