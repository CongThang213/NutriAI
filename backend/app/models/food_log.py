"""
Food Logging Models

Tables:
- food_logs: User food consumption diary (with snapshot nutrition)
- weight_logs: User weight tracking
"""

from sqlalchemy import (
    Column, String, Boolean, Date, Time, Text,
    DECIMAL, ForeignKey, CheckConstraint, Index, DateTime
)

from datetime import datetime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base
from app.models.base import TimestampMixin, SoftDeleteMixin
import uuid


# ==========================================
# 1. FOOD LOG MODEL
# ==========================================

class FoodLog(Base, TimestampMixin, SoftDeleteMixin):
    """
    Food consumption log (diary entry)
    
    CRITICAL DESIGN: Snapshot nutrition values at log time
    → Prevents historical data changes when food database is updated
    
    Relationships:
    - Many-to-1 with User
    - Many-to-1 with Food (nullable if food deleted)
    """
    
    __tablename__ = "food_logs"
    
    # ============ PRIMARY KEY ============
    log_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Unique log identifier"
    )
    
    # ============ FOREIGN KEYS ============
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.user_id", ondelete="CASCADE"),
        nullable=False,
        index=True,  # ⭐ Performance
        comment="User who logged this food"
    )
    
    food_id = Column(
        UUID(as_uuid=True),
        ForeignKey("foods.food_id", ondelete="SET NULL"),
        nullable=True,  # ⭐ Nullable if food deleted
        comment="Reference to food (can be null)"
    )
    
    # ============ SNAPSHOT DATA ============
    # ⭐ Store food name at log time (prevents data loss)
    food_name = Column(
        String(255),
        nullable=False,
        comment="Food name snapshot"
    )
    
    # Serving information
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
    
    # ⭐ SNAPSHOT NUTRITION (CRITICAL!)
    # Store calculated nutrition at log time
    calories = Column(
        DECIMAL(8, 2),
        nullable=False,
        comment="Total calories for this log entry"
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
    
    # ============ MEAL INFO ============
    meal_type = Column(
        String(50),
        nullable=False,
        comment="Meal type (breakfast, lunch, dinner, snack)"
    )
    
    meal_date = Column(
        Date,
        nullable=False,
        index=True,  # ⭐ Performance for date queries
        comment="Date of meal"
    )
    
    meal_time = Column(
        Time,
        nullable=True,
        comment="Time of meal (optional)"
    )
    
    # ============ AI RECOGNITION INFO ============
    image_url = Column(
        Text,
        nullable=True,
        comment="URL to food image if uploaded"
    )
    
    was_ai_recognized = Column(
        Boolean,
        default=False,
        nullable=False,
        comment="Was this food recognized by AI?"
    )
    
    ai_confidence = Column(
        DECIMAL(5, 4),
        nullable=True,
        comment="AI prediction confidence (0-1)"
    )
    
    ai_prediction_correct = Column(
        Boolean,
        nullable=True,
        comment="User feedback: was AI prediction correct?"
    )
    
    # ============ NOTES ============
    notes = Column(
        Text,
        nullable=True,
        comment="User notes about this meal"
    )
    
    serving_id = Column(
        UUID(as_uuid=True), 
        ForeignKey("food_servings.serving_id"), 
        nullable=True
    )
    
    # ============ RELATIONSHIPS ============
    user = relationship(
        "User",
        back_populates="food_logs"
    )
    
    food = relationship(
        "Food",
        # No back_populates (one-way reference)
    )
    
    # ============ CONSTRAINTS ============
    __table_args__ = (
        CheckConstraint(
            "meal_type IN ('breakfast', 'lunch', 'dinner', 'snack')",
            name="valid_meal_type"
        ),
        CheckConstraint(
            "quantity > 0",
            name="valid_quantity"
        ),
        CheckConstraint(
            "serving_size_g > 0",
            name="valid_serving_size"
        ),
        CheckConstraint(
            "calories >= 0",
            name="valid_calories"
        ),
        CheckConstraint(
            "ai_confidence IS NULL OR ai_confidence BETWEEN 0 AND 1",
            name="valid_ai_confidence"
        ),
        # ⭐ Composite index cho query thường dùng
        Index('idx_foodlog_user_date', 'user_id', 'meal_date'),
        Index('idx_foodlog_user_meal_date', 'user_id', 'meal_type', 'meal_date'),
        Index('idx_foodlog_ai', 'was_ai_recognized', 'created_at'),
    )
    
    # ============ METHODS ============
    def __repr__(self):
        return f"<FoodLog(log_id={self.log_id}, user_id={self.user_id}, food={self.food_name})>"
    
    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            "log_id": str(self.log_id),
            "food_name": self.food_name,
            "serving_size_g": float(self.serving_size_g),
            "quantity": float(self.quantity),
            "calories": float(self.calories),
            "protein_g": float(self.protein_g) if self.protein_g else 0,
            "carbs_g": float(self.carbs_g) if self.carbs_g else 0,
            "fat_g": float(self.fat_g) if self.fat_g else 0,
            "meal_type": self.meal_type,
            "meal_date": self.meal_date.isoformat(),
            "meal_time": self.meal_time.isoformat() if self.meal_time else None,
            "notes": self.notes,
            "was_ai_recognized": self.was_ai_recognized,
        }


# ==========================================
# 2. WEIGHT LOG MODEL
# ==========================================

class WeightLog(Base, TimestampMixin, SoftDeleteMixin):
    """
    User weight tracking log
    
    Relationships:
    - Many-to-1 with User
    """
    
    __tablename__ = "weight_logs"
    
    # ============ PRIMARY KEY ============
    weight_log_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Unique weight log identifier"
    )
    
    # ============ FOREIGN KEY ============
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.user_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="User who logged this weight"
    )
    
    # ============ WEIGHT DATA ============
    weight_kg = Column(
        DECIMAL(5, 2),
        nullable=False,
        comment="Weight in kilograms"
    )
    
    measured_date = Column(
        Date,
        nullable=False,
        comment="Date weight was measured"
    )
    
    notes = Column(
        Text,
        nullable=True,
        comment="Optional notes (e.g., morning weight, after workout)"
    )
    
    # ============ RELATIONSHIPS ============
    user = relationship(
        "User",
        back_populates="weight_logs"
    )
    
    # ============ CONSTRAINTS ============
    __table_args__ = (
        CheckConstraint(
            "weight_kg BETWEEN 20 AND 300",
            name="valid_weight"
        ),
        # ⭐ One weight per user per day
        Index('idx_weight_logs_user_date', 'user_id', 'measured_date', unique=True),
    )
    
    # ============ METHODS ============
    def __repr__(self):
        return f"<WeightLog(user_id={self.user_id}, weight={self.weight_kg}kg, date={self.measured_date})>"
    
    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            "weight_log_id": str(self.weight_log_id),
            "weight_kg": float(self.weight_kg),
            "measured_date": self.measured_date.isoformat(),
            "notes": self.notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }