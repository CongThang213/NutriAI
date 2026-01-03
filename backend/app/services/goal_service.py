from typing import List, Optional
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from datetime import date

from app.models.user import UserGoal, UserProfile
from app.schemas.user import UserGoalCreate, UserGoalUpdate


def create_user_goal(
    db: Session,
    user_id: UUID,
    goal_data: UserGoalCreate
) -> UserGoal:
    """Create new user goal (deactivates old active goals)"""
    
    # Deactivate existing active goals
    db.query(UserGoal)\
        .filter(UserGoal.user_id == user_id, UserGoal.is_active == True)\
        .update({"is_active": False})
    
    # Calculate calorie targets if not provided
    if not goal_data.daily_calorie_target:
        profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
        if profile and profile.height_cm:
            # Calculate TDEE and calorie target
            tdee = calculate_tdee(
                calculate_bmr(
                    goal_data.current_weight_kg,
                    profile.height_cm,
                    profile.date_of_birth,
                    profile.gender
                ),
                profile.activity_level
            )
            goal_data.daily_calorie_target = calculate_calorie_target(
                tdee, 
                goal_data.goal_type
            )
    
    # Create new goal
    new_goal = UserGoal(
        user_id=user_id,
        **goal_data.model_dump()
    )
    
    try:
        db.add(new_goal)
        db.commit()
        db.refresh(new_goal)
        return new_goal
    except IntegrityError as e:
        db.rollback()
        raise ValueError(f"Database error: {str(e)}")


def get_user_goals(
    db: Session,
    user_id: UUID,
    active_only: bool = False
) -> List[UserGoal]:
    """Get all user goals"""
    query = db.query(UserGoal).filter(UserGoal.user_id == user_id)
    
    if active_only:
        query = query.filter(UserGoal.is_active == True)
    
    return query.order_by(UserGoal.created_at.desc()).all()


def get_active_goal(db: Session, user_id: UUID) -> Optional[UserGoal]:
    """Get user's active goal"""
    return db.query(UserGoal)\
        .filter(UserGoal.user_id == user_id, UserGoal.is_active == True)\
        .first()


def update_goal(
    db: Session,
    user_id: UUID,
    goal_id: UUID,
    goal_data: UserGoalUpdate
) -> UserGoal:
    """Update user goal"""
    goal = db.query(UserGoal)\
        .filter(UserGoal.goal_id == goal_id, UserGoal.user_id == user_id)\
        .first()
    
    if not goal:
        raise ValueError("Goal not found")
    
    # Update only provided fields
    update_data = goal_data.model_dump(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(goal, field, value)
    
    try:
        db.commit()
        db.refresh(goal)
        return goal
    except IntegrityError as e:
        db.rollback()
        raise ValueError(f"Database error: {str(e)}")


def calculate_bmr(
    weight_kg: float,
    height_cm: float,
    date_of_birth: date,
    gender: str
) -> float:
    """
    Calculate Basal Metabolic Rate using Mifflin-St Jeor Equation
    BMR = (10 × weight in kg) + (6.25 × height in cm) - (5 × age in years) + s
    where s = +5 for males, -161 for females
    """
    from datetime import date as dt_date
    today = dt_date.today()
    age = today.year - date_of_birth.year
    
    if (today.month, today.day) < (date_of_birth.month, date_of_birth.day):
        age -= 1
    
    bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age)
    
    if gender == "male":
        bmr += 5
    elif gender == "female":
        bmr -= 161
    else:
        bmr -= 78  # Average for 'other'
    
    return round(bmr, 2)


def calculate_tdee(bmr: float, activity_level: str) -> int:
    """
    Calculate Total Daily Energy Expenditure
    TDEE = BMR × Activity Factor
    """
    activity_multipliers = {
        "sedentary": 1.2,           # Little or no exercise
        "lightly_active": 1.375,    # Exercise 1-3 days/week
        "moderately_active": 1.55,  # Exercise 3-5 days/week
        "very_active": 1.725,       # Exercise 6-7 days/week
        "extra_active": 1.9         # Physical job or training twice/day
    }
    
    multiplier = activity_multipliers.get(activity_level, 1.375)
    tdee = bmr * multiplier
    
    return round(tdee)


def calculate_calorie_target(tdee: int, goal_type: str) -> int:
    """
    Calculate daily calorie target based on goal
    
    - weight_loss: TDEE - 500 (lose ~0.5kg/week)
    - weight_gain: TDEE + 500 (gain ~0.5kg/week)
    - maintain: TDEE
    - healthy_lifestyle: TDEE
    """
    adjustments = {
        "weight_loss": -500,
        "weight_gain": 500,
        "maintain": 0,
        "healthy_lifestyle": 0
    }
    
    adjustment = adjustments.get(goal_type, 0)
    target = tdee + adjustment
    
    # Ensure minimum 1200 calories for safety
    return max(1200, target)


def calculate_macro_targets(
    daily_calories: int,
    goal_type: str
) -> dict:
    """
    Calculate protein, carbs, fat targets (in grams)
    
    Standard ratios:
    - weight_loss: 40% protein, 30% carbs, 30% fat
    - weight_gain: 25% protein, 50% carbs, 25% fat
    - maintain/healthy: 30% protein, 40% carbs, 30% fat
    """
    ratios = {
        "weight_loss": {"protein": 0.40, "carbs": 0.30, "fat": 0.30},
        "weight_gain": {"protein": 0.25, "carbs": 0.50, "fat": 0.25},
        "maintain": {"protein": 0.30, "carbs": 0.40, "fat": 0.30},
        "healthy_lifestyle": {"protein": 0.30, "carbs": 0.40, "fat": 0.30}
    }
    
    ratio = ratios.get(goal_type, ratios["maintain"])
    
    # Calculate grams (4 cal/g for protein & carbs, 9 cal/g for fat)
    protein_g = round((daily_calories * ratio["protein"]) / 4)
    carbs_g = round((daily_calories * ratio["carbs"]) / 4)
    fat_g = round((daily_calories * ratio["fat"]) / 9)
    
    return {
        "protein_target_g": protein_g,
        "carbs_target_g": carbs_g,
        "fat_target_g": fat_g
    }


def deactivate_goal(db: Session, user_id: UUID, goal_id: UUID) -> None:
    """Deactivate a user goal (soft delete)"""
    goal = db.query(UserGoal)\
        .filter(UserGoal.goal_id == goal_id, UserGoal.user_id == user_id)\
        .first()
    
    if not goal:
        raise ValueError("Goal not found")
    
    goal.is_active = False
    
    try:
        db.commit()
    except IntegrityError as e:
        db.rollback()
        raise ValueError(f"Database error: {str(e)}")