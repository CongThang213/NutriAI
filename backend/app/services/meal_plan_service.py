"""
Meal Plan Service
Business logic for meal planning
"""

from sqlalchemy.orm import Session
from sqlalchemy import and_
from datetime import date
from decimal import Decimal
from typing import List, Optional
from uuid import UUID

from app.models.meal_plan import MealPlan, MealPlanItem
from app.models.food import Food
from app.schemas.meal_plan import MealPlanCreate, MealPlanItemCreate

def create_meal_plan(
    db: Session,
    user_id: UUID,
    plan_data: MealPlanCreate
) -> MealPlan:
    """Create new meal plan"""
    
    # Validate dates
    if plan_data.end_date < plan_data.start_date:
        raise ValueError("End date must be after start date")
    
    meal_plan = MealPlan(
        user_id=user_id,
        **plan_data.model_dump()
    )
    
    db.add(meal_plan)
    db.commit()
    db.refresh(meal_plan)
    
    return meal_plan

def add_meal_plan_item(
    db: Session,
    user_id: UUID,
    plan_id: UUID,
    item_data: MealPlanItemCreate
) -> MealPlanItem:
    """Add item to meal plan with nutrition snapshot"""
    
    # Verify meal plan belongs to user
    meal_plan = db.query(MealPlan).filter(
        MealPlan.plan_id == plan_id,
        MealPlan.user_id == user_id
    ).first()
    
    if not meal_plan:
        raise ValueError("Meal plan not found")
    
    # Get food
    food = db.query(Food).filter(Food.food_id == item_data.food_id).first()
    if not food:
        raise ValueError("Food not found")
    
    # Calculate nutrition (snapshot pattern)
    ratio = (item_data.serving_size_g * item_data.quantity) / Decimal("100")
    
    item = MealPlanItem(
        meal_plan_id=plan_id,
        food_id=item_data.food_id,
        day_date=item_data.day_date,
        meal_type=item_data.meal_type,
        serving_size_g=item_data.serving_size_g,
        quantity=item_data.quantity,
        calories=food.calories_per_100g * ratio,
        protein_g=food.protein_per_100g * ratio,
        carbs_g=food.carbs_per_100g * ratio,
        fat_g=food.fat_per_100g * ratio,
        unit=item_data.unit,
        notes=item_data.notes
    )
    
    db.add(item)
    db.commit()
    db.refresh(item)
    
    return item

def get_user_meal_plans(
    db: Session,
    user_id: UUID,
    active_only: bool = False
) -> List[MealPlan]:
    """Get user's meal plans"""
    query = db.query(MealPlan).filter(MealPlan.user_id == user_id)
    
    if active_only:
        query = query.filter(MealPlan.is_active == True)
    
    return query.order_by(MealPlan.created_at.desc()).all()

def get_meal_plan_with_items(
    db: Session,
    user_id: UUID,
    plan_id: UUID
) -> Optional[MealPlan]:
    """Get meal plan with all items"""
    return db.query(MealPlan).filter(
        MealPlan.plan_id == plan_id,
        MealPlan.user_id == user_id
    ).first()