"""
User Related Models
"""

from sqlalchemy import (
    Column, Index, String, Boolean, Date, Integer, 
    DECIMAL, ARRAY, ForeignKey, CheckConstraint, DateTime, text  # ⬅️ Đã thêm ở lần trước
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base
from app.models.base import TimestampMixin, SoftDeleteMixin
import uuid


# ==========================================
# 1. USER MODEL
# ==========================================

class User(Base, TimestampMixin, SoftDeleteMixin):  
    """User authentication and account information"""
    
    __tablename__ = "users"
    
    # ============ PRIMARY KEY ============
    user_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Unique user identifier"
    )
    
    # ============ AUTHENTICATION ============
    email = Column(
        String(255),
        unique=True,
        nullable=False,
        index=True,
        comment="User email address"
    )
    
    password_hash = Column(
        String(255),
        nullable=False,
        comment="Hashed password (bcrypt)"
    )
    
    # ============ ACCOUNT INFO ============
    full_name = Column(
        String(255),
        nullable=True,
        comment="User full name"
    )
    
    is_active = Column(
        Boolean,
        default=True,
        nullable=False,
        index=True,
        comment="Account active status"
    )
    
    is_admin = Column(
        Boolean,
        default=False,
        nullable=False,
        comment="Admin privileges"
    )
    
    email_verified = Column(
        Boolean,
        default=False,
        nullable=False,
        comment="Email verification status"
    )
    
    last_login = Column(
        DateTime(timezone=True),
        nullable=True,
        comment="Last login timestamp"
    )

    token_version = Column(
        Integer,
        nullable=False,
        default=0,
        server_default=text("0"),
        comment="Incremented on password change to invalidate older tokens"
    )
    
    # ============ RELATIONSHIPS ============
    profile = relationship(
        "UserProfile",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan"
    )
    
    goals = relationship(
        "UserGoal",
        back_populates="user",
        cascade="all, delete-orphan"
    )
    
    food_logs = relationship(
        "FoodLog",
        back_populates="user",
        cascade="all, delete-orphan",
        order_by="FoodLog.meal_date.desc()"
    )
    
    weight_logs = relationship(
        "WeightLog",
        back_populates="user",
        cascade="all, delete-orphan",
        order_by="WeightLog.measured_date.desc()"
    )
    
    created_foods = relationship(
        "Food",
        back_populates="creator",
        foreign_keys="[Food.created_by]",
        passive_deletes=True,
    )
    
    created_recipes = relationship(
        "Recipe",
        back_populates="creator",
        passive_deletes=True,
    )
    
    favorite_recipes = relationship(
        "RecipeFavorite",
        back_populates="user",
        cascade="all, delete-orphan"
    )
    
    meal_plans = relationship(
        "MealPlan",
        back_populates="user",
        cascade="all, delete-orphan",
        order_by="MealPlan.start_date.desc()"
    )

    chat_histories = relationship(
        "ChatHistory",
        back_populates="user",
        cascade="all, delete-orphan",
        order_by="ChatHistory.created_at.desc()"
    )

    user_memory = relationship(
        "UserMemory",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )

    
    # ============ CONSTRAINTS ============
    __table_args__ = (
        CheckConstraint(
            "email LIKE '%@%.%'", 
            name="basic_email_format"
        ),
    )
    
    def __repr__(self):
        return f"<User(user_id={self.user_id}, email={self.email})>"
    
    def to_dict(self):
        return {
            "user_id": str(self.user_id),
            "email": self.email,
            "full_name": self.full_name,
            "is_active": self.is_active,
            "is_admin": self.is_admin,
            "email_verified": self.email_verified,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "last_login": self.last_login.isoformat() if self.last_login else None,
        }


# ==========================================
# 2. USER PROFILE MODEL
# ==========================================

class UserProfile(Base, TimestampMixin, SoftDeleteMixin):  
    """Extended user profile information (1-to-1 with User)"""
    
    __tablename__ = "user_profiles"
    
    # ============ PRIMARY KEY ============
    profile_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    
    # ============ FOREIGN KEY ============
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.user_id", ondelete="CASCADE"),
        unique=True,
        nullable=False
    )
    
    # ============ PROFILE FIELDS ============
    date_of_birth = Column(Date, nullable=True)
    
    gender = Column(
        String(20),
        nullable=True,
        comment="User gender"
    )
    
    height_cm = Column(
        DECIMAL(5, 2),
        nullable=True,
        comment="Height in centimeters"
    )
    
    activity_level = Column(
        String(50),
        nullable=True,
        comment="Physical activity level"
    )
    
    profile_image_url = Column(
        String,
        nullable=True
    )
    
    timezone = Column(
        String(50),
        default="Asia/Ho_Chi_Minh"
    )
    
    language = Column(
        String(10),
        default="vi"
    )
    
    # ============ RELATIONSHIPS ============
    user = relationship(
        "User",
        back_populates="profile"
    )
    
    # ============ CONSTRAINTS ============
    __table_args__ = (
        CheckConstraint(
            "gender IN ('male', 'female', 'other')",
            name="valid_gender"
        ),
        CheckConstraint(
            "height_cm BETWEEN 50 AND 300",
            name="valid_height"
        ),
        CheckConstraint(
            "activity_level IN ('sedentary', 'lightly_active', 'moderately_active', 'very_active', 'extra_active')",
            name="valid_activity_level"
        ),
    )
    
    def __repr__(self):
        return f"<UserProfile(user_id={self.user_id})>"


# ==========================================
# 3. USER GOAL MODEL
# ==========================================

class UserGoal(Base, TimestampMixin, SoftDeleteMixin):  
    """User nutrition and weight goals"""
    
    __tablename__ = "user_goals"
    
    # ============ PRIMARY KEY ============
    goal_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    
    # ============ FOREIGN KEY ============
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.user_id", ondelete="CASCADE"),
        nullable=False
    )
    
    # ============ GOAL FIELDS ============
    goal_type = Column(
        String(50),
        nullable=False
    )
    
    current_weight_kg = Column(DECIMAL(5, 2))
    target_weight_kg = Column(DECIMAL(5, 2))
    target_date = Column(Date)
    
    daily_calorie_target = Column(Integer)
    protein_target_g = Column(Integer)
    carbs_target_g = Column(Integer)
    fat_target_g = Column(Integer)
    
    health_conditions = Column(ARRAY(String), default=list) 
    food_allergies = Column(ARRAY(String), default=list)
    dietary_preferences = Column(ARRAY(String), default=list)
    
    is_active = Column(
        Boolean,
        default=True,
        nullable=False
    )
    
    # ============ RELATIONSHIPS ============
    user = relationship(
        "User",
        back_populates="goals"
    )
    
    # ============ CONSTRAINTS ============
    __table_args__ = (
        CheckConstraint(
            "goal_type IN ('weight_loss', 'weight_gain', 'maintain', 'healthy_lifestyle')",
            name="valid_goal_type"
        ),
        CheckConstraint(
            "current_weight_kg > 0",
            name="valid_current_weight"
        ),
        CheckConstraint(
            "target_weight_kg > 0",
            name="valid_target_weight"
        ),
        CheckConstraint(
            "daily_calorie_target > 0",
            name="valid_calorie_target"
        ),

        # Chỉ áp dụng ràng buộc duy nhất cho các bản ghi chưa bị xóa và đang active
        Index(
            "one_active_goal_per_user_idx",
            "user_id",
            unique=True,
            postgresql_where=text("is_active IS TRUE AND is_deleted IS FALSE")
        ),
    )
    
    def __repr__(self):
        return f"<UserGoal(user_id={self.user_id}, goal_type={self.goal_type})>"