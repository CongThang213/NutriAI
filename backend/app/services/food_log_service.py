"""
Food Logging Service

Business logic for food logging operations
"""

from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date, datetime
from decimal import Decimal
from typing import Optional, Dict, List
from uuid import UUID

from app.models.food_log import FoodLog, WeightLog
from app.models.food import Food, FoodServing
from app.models.user import User


# ==========================================
# FOOD LOGGING FUNCTIONS
# ==========================================

def log_meal(
    db: Session,
    user_id: UUID,
    food_id: UUID,
    serving_id: UUID,
    meal_type: str,
    meal_date: date,
    quantity: float = 1.0,
    meal_time: Optional[datetime] = None,
    notes: Optional[str] = None,
    image_url: Optional[str] = None,
    was_ai_recognized: bool = False,
    ai_confidence: Optional[float] = None
) -> FoodLog:
    """
    Log a meal with snapshot nutrition data
    
    Args:
        db: Database session
        user_id: User UUID
        food_id: Food UUID
        serving_id: Serving UUID
        meal_type: "breakfast", "lunch", "dinner", "snack"
        meal_date: Date of meal
        quantity: Serving quantity (default 1.0)
        meal_time: Optional time of meal
        notes: Optional user notes
        image_url: Optional image URL
        was_ai_recognized: Was food recognized by AI?
        ai_confidence: AI confidence score (0-1)
    
    Returns:
        FoodLog: Created food log entry
    """
    
    # 1. Fetch food and serving data
    food = db.query(Food).filter(Food.food_id == food_id).first()
    if not food:
        raise ValueError(f"Food with id {food_id} not found")
    
    serving = db.query(FoodServing).filter(
        FoodServing.serving_id == serving_id
    ).first()
    if not serving:
        raise ValueError(f"Serving with id {serving_id} not found")
    
    # 2. Calculate nutrition (SNAPSHOT at this moment!)
    multiplier = float(serving.serving_size_g) / 100.0 * quantity
    
    calories = float(food.calories_per_100g) * multiplier
    protein_g = float(food.protein_per_100g or 0) * multiplier
    carbs_g = float(food.carbs_per_100g or 0) * multiplier
    fat_g = float(food.fat_per_100g or 0) * multiplier
    
    # 3. Create food log with SNAPSHOT data
    food_log = FoodLog(
        user_id=user_id,
        food_id=food_id,
        food_name=food.name_vi,  # ⭐ Snapshot name
        serving_size_g=serving.serving_size_g,
        quantity=Decimal(str(quantity)),
        # ⭐ Snapshot nutrition
        calories=Decimal(str(round(calories, 2))),
        protein_g=Decimal(str(round(protein_g, 2))),
        carbs_g=Decimal(str(round(carbs_g, 2))),
        fat_g=Decimal(str(round(fat_g, 2))),
        meal_type=meal_type,
        meal_date=meal_date,
        meal_time=meal_time.time() if meal_time else None,
        notes=notes,
        image_url=image_url,
        was_ai_recognized=was_ai_recognized,
        ai_confidence=Decimal(str(ai_confidence)) if ai_confidence else None
    )
    
    db.add(food_log)
    db.commit()
    db.refresh(food_log)
    
    return food_log


def get_daily_summary(
    db: Session,
    user_id: UUID,
    target_date: date
) -> Dict:
    """
    Get daily nutrition summary for a user
    
    ⚡ FAST: No JOINs needed, all data is in food_logs
    
    Args:
        db: Database session
        user_id: User UUID
        target_date: Date to get summary for
    
    Returns:
        Dict with total calories, protein, carbs, fat, meal count
    """
    
    # ⚡ Single query with aggregations (VERY FAST!)
    summary = db.query(
        func.sum(FoodLog.calories).label('total_calories'),
        func.sum(FoodLog.protein_g).label('total_protein'),
        func.sum(FoodLog.carbs_g).label('total_carbs'),
        func.sum(FoodLog.fat_g).label('total_fat'),
        func.count(FoodLog.log_id).label('meal_count')
    ).filter(
        FoodLog.user_id == user_id,
        FoodLog.meal_date == target_date
    ).first()
    
    # Get meal breakdown
    meals_by_type = db.query(
        FoodLog.meal_type,
        func.sum(FoodLog.calories).label('calories')
    ).filter(
        FoodLog.user_id == user_id,
        FoodLog.meal_date == target_date
    ).group_by(FoodLog.meal_type).all()
    
    meals_breakdown = {
        meal_type: float(calories or 0)
        for meal_type, calories in meals_by_type
    }
    
    return {
        "date": target_date.isoformat(),
        "total_calories": float(summary.total_calories or 0),
        "total_protein_g": float(summary.total_protein or 0),
        "total_carbs_g": float(summary.total_carbs or 0),
        "total_fat_g": float(summary.total_fat or 0),
        "meal_count": summary.meal_count or 0,
        "meals_breakdown": meals_breakdown
    }


def get_food_logs_by_date(
    db: Session,
    user_id: UUID,
    target_date: date
) -> List[FoodLog]:
    """
    Get all food logs for a specific date
    
    Args:
        db: Database session
        user_id: User UUID
        target_date: Date to query
    
    Returns:
        List of FoodLog objects
    """
    
    logs = db.query(FoodLog).filter(
        FoodLog.user_id == user_id,
        FoodLog.meal_date == target_date
    ).order_by(
        FoodLog.meal_time.asc(),
        FoodLog.created_at.asc()
    ).all()
    
    return logs


def delete_food_log(
    db: Session,
    log_id: UUID,
    user_id: UUID
) -> bool:
    """
    Delete a food log entry
    
    Args:
        db: Database session
        log_id: Log UUID to delete
        user_id: User UUID (for security check)
    
    Returns:
        bool: True if deleted, False if not found
    """
    
    log = db.query(FoodLog).filter(
        FoodLog.log_id == log_id,
        FoodLog.user_id == user_id  # ⭐ Security: Only owner can delete
    ).first()
    
    if not log:
        return False
    
    db.delete(log)
    db.commit()
    
    return True


# ==========================================
# WEIGHT LOGGING FUNCTIONS
# ==========================================

def log_weight(
    db: Session,
    user_id: UUID,
    weight_kg: float,
    measured_date: date,
    notes: Optional[str] = None
) -> WeightLog:
    """
    Log user weight
    
    If weight for this date already exists, update it
    
    Args:
        db: Database session
        user_id: User UUID
        weight_kg: Weight in kilograms
        measured_date: Date of measurement
        notes: Optional notes
    
    Returns:
        WeightLog: Created or updated weight log
    """
    
    # Check if weight already exists for this date
    existing = db.query(WeightLog).filter(
        WeightLog.user_id == user_id,
        WeightLog.measured_date == measured_date
    ).first()
    
    if existing:
        # Update existing
        existing.weight_kg = Decimal(str(weight_kg))
        existing.notes = notes
        db.commit()
        db.refresh(existing)
        return existing
    else:
        # Create new
        weight_log = WeightLog(
            user_id=user_id,
            weight_kg=Decimal(str(weight_kg)),
            measured_date=measured_date,
            notes=notes
        )
        
        db.add(weight_log)
        db.commit()
        db.refresh(weight_log)
        
        return weight_log


def get_weight_history(
    db: Session,
    user_id: UUID,
    limit: int = 30
) -> List[WeightLog]:
    """
    Get weight history for a user
    
    Args:
        db: Database session
        user_id: User UUID
        limit: Number of records to return (default 30)
    
    Returns:
        List of WeightLog objects (newest first)
    """
    
    logs = db.query(WeightLog).filter(
        WeightLog.user_id == user_id
    ).order_by(
        WeightLog.measured_date.desc()
    ).limit(limit).all()
    
    return logs


def get_latest_weight(
    db: Session,
    user_id: UUID
) -> Optional[WeightLog]:
    """
    Get user's latest weight entry
    
    Args:
        db: Database session
        user_id: User UUID
    
    Returns:
        WeightLog or None if no weight logged
    """
    
    return db.query(WeightLog).filter(
        WeightLog.user_id == user_id
    ).order_by(
        WeightLog.measured_date.desc()
    ).first()