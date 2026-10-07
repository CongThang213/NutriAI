"""
Meal Planning Routes
Complete meal planning REST API with AI generation, manual CRUD, and snapshot nutrition.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date
from uuid import UUID

from app.database import get_db
from app.models.user import User
from app.schemas import meal_plan as schemas
from app.services import (
    get_user_meal_plans,
    get_meal_plan_with_items,
    get_active_meal_plan,
    create_meal_plan,
    update_meal_plan,
    activate_meal_plan,
    delete_meal_plan,
    mark_plan_completed,
    add_meal_plan_item,
    update_meal_plan_item,
    delete_meal_plan_item,
    generate_shopping_list,
    analyze_meal_plan,
    regenerate_day,
)
from app.services.meal_plan_generator import generate_meal_plan as generate_meal_plan_service
from app.utils.dependencies import get_current_active_user


router = APIRouter(
    prefix="/meal-plans",
    tags=["Meal Planning"]
)


# ==========================================
# 1. AI-LIKE MEAL PLAN GENERATION
# ==========================================

@router.post("/generate", response_model=schemas.MealPlanWithItems, status_code=status.HTTP_201_CREATED)
def generate_meal_plan(
    plan_name: str = Query(..., min_length=1, max_length=255),
    days: int = Query(7, ge=1, le=30),
    categories: Optional[str] = Query(None, description="Comma-separated categories"),
    tags: Optional[str] = Query(None, description="Comma-separated tags (e.g., vegetarian,low-carb)"),
    max_cook_time: Optional[int] = Query(None, ge=0, description="Maximum cooking time in minutes"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Generate intelligent meal plan from recipes

    **Algorithm:**
    1. Gets user's active goal (calorie target)
    2. Calculates calories per meal type (breakfast 25%, lunch 35%, dinner 30%, snack 10%)
    3. Finds recipes matching preferences & calorie range
    4. Distributes recipes across days
    5. Balances macros based on goal type
    6. Avoids repetition
    """
    try:
        preferences = {}
        if categories:
            preferences["categories"] = [c.strip() for c in categories.split(",")]
        if tags:
            preferences["tags"] = [t.strip() for t in tags.split(",")]
        if max_cook_time:
            preferences["max_cook_time"] = max_cook_time

        return generate_meal_plan_service(
            db=db,
            user_id=current_user.user_id,
            plan_name=plan_name,
            days=days,
            preferences=preferences if preferences else None
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


# ==========================================
# 2. MEAL PLAN COLLECTION
# ==========================================

@router.get("", response_model=List[schemas.MealPlanResponse])
def api_get_my_plans(
    active_only: bool = Query(False, description="Filter only active plans"),
    skip: int = Query(0, ge=0, description="Number of plans to skip"),
    limit: int = Query(50, ge=1, le=100, description="Maximum plans to return"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    List the authenticated user's meal plans (non-deleted).
    """
    return get_user_meal_plans(
        db=db,
        user_id=current_user.user_id,
        active_only=active_only,
        skip=skip,
        limit=limit
    )


@router.post("", response_model=schemas.MealPlanResponse, status_code=status.HTTP_201_CREATED)
def api_create_meal_plan(
    plan_data: schemas.MealPlanCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Create a new meal plan.
    If is_active is True, automatically deactivates previous active plan via service.
    """
    try:
        return create_meal_plan(
            db=db,
            user_id=current_user.user_id,
            plan_data=plan_data
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


# ==========================================
# 3. ACTIVE MEAL PLAN
# IMPORTANT: Registered BEFORE /{plan_id}
# to prevent "active" being parsed as UUID
# ==========================================

@router.get("/active", response_model=Optional[schemas.MealPlanWithItems])
def api_get_active_meal_plan(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Return the authenticated user's active plan with its items,
    or null (200 OK) when no active plan exists.
    """
    return get_active_meal_plan(db=db, user_id=current_user.user_id)


@router.get("/active/shopping-list", response_model=schemas.MealPlanShoppingListResponse)
def api_get_active_shopping_list(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Generate shopping list for the currently active meal plan.
    Returns empty list when no active meal plan exists.
    """
    active_plan = get_active_meal_plan(db, current_user.user_id)
    if not active_plan:
        return {
            "plan_id": None,
            "plan_name": None,
            "start_date": None,
            "end_date": None,
            "shopping_list": {},
            "total_items": 0
        }
    shopping_data = generate_shopping_list(db, active_plan.plan_id, current_user.user_id)
    total_items = sum(len(items) for items in shopping_data.values())
    return {
        "plan_id": active_plan.plan_id,
        "plan_name": active_plan.plan_name,
        "start_date": active_plan.start_date,
        "end_date": active_plan.end_date,
        "shopping_list": shopping_data,
        "total_items": total_items
    }


# ==========================================
# 4. INDIVIDUAL MEAL PLAN OPERATIONS
# ==========================================

@router.get("/{plan_id}", response_model=schemas.MealPlanWithItems)
def api_get_plan_detail(
    plan_id: UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Return one meal plan with its items for the authenticated user.
    """
    plan = get_meal_plan_with_items(db, current_user.user_id, plan_id)
    if not plan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Meal plan not found")
    return plan


@router.patch("/{plan_id}", response_model=schemas.MealPlanResponse)
def api_update_plan(
    plan_id: UUID,
    update_data: schemas.MealPlanUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Update meal plan metadata or date range.
    Enforces date-boundary protection: rejects changes if items would be orphaned.
    """
    try:
        return update_meal_plan(db, current_user.user_id, plan_id, update_data)
    except ValueError as e:
        msg = str(e)
        if "not found" in msg.lower() or "access denied" in msg.lower():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Meal plan not found")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=msg)


@router.post("/{plan_id}/activate", response_model=schemas.MealPlanResponse)
def api_activate_plan(
    plan_id: UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Activate a meal plan.
    Service deactivates any previously active plan.
    """
    try:
        return activate_meal_plan(db, current_user.user_id, plan_id)
    except ValueError as e:
        msg = str(e)
        if "not found" in msg.lower() or "access denied" in msg.lower():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Meal plan not found")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=msg)


@router.post("/{plan_id}/complete", response_model=schemas.MealPlanResponse)
@router.patch("/{plan_id}/complete", response_model=schemas.MealPlanResponse)
def api_mark_plan_completed(
    plan_id: UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Mark a meal plan as completed (is_completed = True, is_active = False).
    Supports both POST and legacy PATCH.
    """
    try:
        return mark_plan_completed(db, current_user.user_id, plan_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Meal plan not found")


@router.delete("/{plan_id}", status_code=status.HTTP_204_NO_CONTENT)
def api_delete_plan(
    plan_id: UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Soft-delete a meal plan and its items.
    """
    success = delete_meal_plan(db, current_user.user_id, plan_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Meal plan not found")
    return None


# ==========================================
# 5. MEAL PLAN ITEMS CRUD
# ==========================================

@router.post("/{plan_id}/items", response_model=schemas.MealPlanItemResponse, status_code=status.HTTP_201_CREATED)
def api_add_meal_plan_item(
    plan_id: UUID,
    item_data: schemas.MealPlanItemCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Add a meal item (Food or Recipe) to a plan.
    Calculates nutrition snapshot via service.
    """
    try:
        return add_meal_plan_item(db, current_user.user_id, plan_id, item_data)
    except ValueError as e:
        msg = str(e)
        if "not found" in msg.lower() or "access denied" in msg.lower():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=msg)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=msg)


@router.patch("/{plan_id}/items/{item_id}", response_model=schemas.MealPlanItemResponse)
def api_update_meal_plan_item(
    plan_id: UUID,
    item_id: UUID,
    item_data: schemas.MealPlanItemUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Update a meal plan item.
    Recalculates nutrition snapshot if quantity or serving size changes.
    """
    try:
        return update_meal_plan_item(db, current_user.user_id, plan_id, item_id, item_data)
    except ValueError as e:
        msg = str(e)
        if "not found" in msg.lower() or "access denied" in msg.lower():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=msg)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=msg)


@router.delete("/{plan_id}/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def api_delete_meal_plan_item(
    plan_id: UUID,
    item_id: UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Soft-delete a meal plan item.
    Enforces ownership and parent plan isolation.
    """
    success = delete_meal_plan_item(db, current_user.user_id, item_id, plan_id=plan_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Meal plan item not found")
    return None


# ==========================================
# 6. SHOPPING LIST & ANALYSIS (EXISTING)
# ==========================================

@router.get("/{plan_id}/shopping-list", response_model=schemas.MealPlanShoppingListResponse)
def api_get_shopping_list(
    plan_id: UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Generate shopping list for a meal plan.
    """
    plan = get_meal_plan_with_items(db, current_user.user_id, plan_id)
    if not plan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Meal plan not found")

    shopping_data = generate_shopping_list(db, plan_id, current_user.user_id)
    total_items = sum(len(items) for items in shopping_data.values())
    return {
        "plan_id": plan.plan_id,
        "plan_name": plan.plan_name,
        "start_date": plan.start_date,
        "end_date": plan.end_date,
        "shopping_list": shopping_data,
        "total_items": total_items
    }


@router.get("/{plan_id}/analysis")
def api_analyze_meal_plan(
    plan_id: UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Analyze nutrition of a meal plan compared to goals.
    """
    try:
        return analyze_meal_plan(db, plan_id, current_user.user_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.post("/{plan_id}/regenerate-day", response_model=List[schemas.MealPlanItemResponse])
def api_regenerate_day(
    plan_id: UUID,
    target_date: date = Query(..., description="Date to regenerate (YYYY-MM-DD)"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Regenerate meals for a specific day in the plan.
    """
    try:
        return regenerate_day(db, plan_id, current_user.user_id, target_date)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))