"""
Meal Plan Routes
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.user import User
from app.schemas.meal_plan import (
    MealPlanCreate, 
    MealPlanResponse,
    MealPlanWithItems,
    MealPlanItemCreate,
    MealPlanItemResponse
)
from app.services import meal_plan_service
from app.utils.dependencies import get_current_active_user

router = APIRouter(prefix="/meal-plans", tags=["Meal Planning"])

@router.post("", response_model=MealPlanResponse, status_code=status.HTTP_201_CREATED)
def create_meal_plan(
    plan_data: MealPlanCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create new meal plan"""
    try:
        meal_plan = meal_plan_service.create_meal_plan(db, current_user.user_id, plan_data)
        return meal_plan
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.post("/{plan_id}/items", response_model=MealPlanItemResponse)
def add_meal_plan_item(
    plan_id: str,
    item_data: MealPlanItemCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Add item to meal plan"""
    try:
        from uuid import UUID
        plan_uuid = UUID(plan_id)
        item = meal_plan_service.add_meal_plan_item(
            db, current_user.user_id, plan_uuid, item_data
        )
        return item
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.get("", response_model=List[MealPlanResponse])
def get_my_meal_plans(
    active_only: bool = False,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get user's meal plans"""
    plans = meal_plan_service.get_user_meal_plans(db, current_user.user_id, active_only)
    return plans

@router.get("/{plan_id}", response_model=MealPlanWithItems)
def get_meal_plan_detail(
    plan_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get meal plan with all items"""
    try:
        from uuid import UUID
        plan_uuid = UUID(plan_id)
        plan = meal_plan_service.get_meal_plan_with_items(db, current_user.user_id, plan_uuid)
        if not plan:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Meal plan not found")
        return plan
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid plan_id")