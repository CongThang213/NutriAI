"""
User Profile Service
Business logic for user profile management
"""

from typing import Optional
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from datetime import date

from app.models.user import UserProfile
from app.schemas.user import UserProfileUpdate


def get_user_profile(db: Session, user_id: UUID) -> Optional[UserProfile]:
    """Get user profile by user_id"""
    return db.query(UserProfile).filter(UserProfile.user_id == user_id).first()


def update_user_profile(
    db: Session, 
    user_id: UUID, 
    profile_data: UserProfileUpdate
) -> UserProfile:
    """Update user profile"""
    profile = get_user_profile(db, user_id)
    
    if not profile:
        raise ValueError("Profile not found")
    
    # Update only provided fields
    update_data = profile_data.model_dump(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(profile, field, value)
    
    try:
        db.commit()
        db.refresh(profile)
        return profile
    except IntegrityError as e:
        db.rollback()
        raise ValueError(f"Database error: {str(e)}")


def calculate_bmi(height_cm: float, weight_kg: float) -> float:
    """Calculate BMI (Body Mass Index)"""
    if height_cm <= 0 or weight_kg <= 0:
        raise ValueError("Height and weight must be positive")
    
    height_m = height_cm / 100
    bmi = weight_kg / (height_m ** 2)
    return round(bmi, 2)


def calculate_age(date_of_birth: date) -> int:
    """Calculate age from date of birth"""
    from datetime import date as dt_date
    today = dt_date.today()
    age = today.year - date_of_birth.year
    
    if (today.month, today.day) < (date_of_birth.month, date_of_birth.day):
        age -= 1
    
    return age


def get_bmi_category(bmi: float) -> str:
    """Get BMI category (WHO standards)"""
    if bmi < 18.5:
        return "underweight"
    elif bmi < 25:
        return "normal"
    elif bmi < 30:
        return "overweight"
    else:
        return "obese"