"""
Meal Planning Routes V2
Complete meal planning with AI-like generation
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional, Dict
from datetime import date
from uuid import UUID

from app.database import get_db
from app.models.user import User
from app.models.meal_plan import MealPlan
from app.schemas import meal_plan as schemas
from app.schemas.meal_plan import MealPlanGenerateRequest

from app.services import (
    get_user_meal_plans,
    get_meal_plan_with_items,
    delete_meal_plan,
    create_meal_plan,
    add_meal_plan_item,
    generate_shopping_list,
    analyze_meal_plan,
    regenerate_day
)
from app.services.meal_plan_generator import generate_meal_plan as generate_meal_plan_service
from app.utils.dependencies import get_current_active_user


router = APIRouter(
    prefix="/meal-plans",
    tags=["Meal Planning"]
)


# ==========================================
# GENERATE MEAL PLAN (TỐI ƯU HÓA)
# ==========================================

# 💡 ĐÃ SỬA: Đổi response_model thành schemas.MealPlanWithItems
@router.post("/generate", response_model=schemas.MealPlanWithItems, status_code=status.HTTP_201_CREATED)
def generate_meal_plan(
    request: MealPlanGenerateRequest, # GIỮ NGUYÊN: Dùng JSON Body cực kỳ sạch sẽ và dễ truyền từ Flutter
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Generate intelligent meal plan from recipes
    """
    try:
        # Gọi thẳng service với data lấy từ request body
        plan = generate_meal_plan_service(
            db=db,
            user_id=current_user.user_id,
            plan_name=request.plan_name,
            days=request.days,
            preferences=request.preferences 
        )
        
        # 💡 ĐÃ SỬA: Trả thẳng biến plan về. App Flutter sẽ nhận 'items' dạng danh sách phẳng và tự phân loại theo ngày.
        return plan
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        # Giữ lại đoạn catch lỗi hệ thống để tiện debug nếu thuật toán sinh lỗi
        import traceback
        error_details = traceback.format_exc()
        print(error_details)
        raise HTTPException(status_code=500, detail=f"Lỗi hệ thống: {str(e)}")


# ==========================================
# SHOPPING LIST & ANALYSIS
# ==========================================

@router.get("/{plan_id}/shopping-list")
def api_get_shopping_list(
    plan_id: UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    plan = get_meal_plan_with_items(db, current_user.user_id, plan_id)
    if not plan:
        raise HTTPException(status_code=404, detail="Meal plan not found")
        
    shopping_data = generate_shopping_list(db, plan_id)
    return {
        "plan_name": plan.plan_name,
        "start_date": plan.start_date,
        "end_date": plan.end_date,
        "shopping_list": shopping_data
    }

@router.get("/{plan_id}/analysis")
def api_analyze_meal_plan(
    plan_id: UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    try:
        return analyze_meal_plan(db, plan_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.post("/{plan_id}/regenerate-day", response_model=List[schemas.MealPlanItemResponse])
def api_regenerate_day(
    plan_id: UUID,
    target_date: date = Query(..., description="Date to regenerate (YYYY-MM-DD)"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    try:
        return regenerate_day(db, plan_id, target_date)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# ==========================================
# CRUD OPERATIONS
# ==========================================

@router.get("", response_model=List[schemas.MealPlanResponse])
def api_get_my_plans(
    active_only: bool = Query(False),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    return get_user_meal_plans(db, current_user.user_id, active_only)

# 💡 ĐÃ SỬA: Đổi response_model thành schemas.MealPlanWithItems
@router.get("/{plan_id}", response_model=schemas.MealPlanWithItems)
def api_get_plan_detail(
    plan_id: UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    plan = get_meal_plan_with_items(db, current_user.user_id, plan_id)
    if not plan:
        raise HTTPException(status_code=404, detail="Meal plan not found")
    
    # 💡 ĐÃ SỬA: Trả về plan gốc, không convert sang Days nữa
    return plan

@router.patch("/{plan_id}", response_model=schemas.MealPlanResponse)
def api_update_plan(
    plan_id: UUID,
    plan_update: schemas.MealPlanUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    TÍCH HỢP: Update meal plan (partial update)
    - Can update plan_name, status
    - Plan must belong to current user
    """
    from app.models.meal_plan import MealPlan
    
    plan = db.query(MealPlan).filter(
        MealPlan.plan_id == plan_id,
        MealPlan.user_id == current_user.user_id
    ).first()
    
    if not plan:
        raise HTTPException(status_code=404, detail="Meal plan not found")
    
    update_data = plan_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(plan, field, value)
    
    db.commit()
    db.refresh(plan)
    
    return plan

@router.delete("/{plan_id}", status_code=status.HTTP_204_NO_CONTENT)
def api_delete_plan(
    plan_id: UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    success = delete_meal_plan(db, current_user.user_id, plan_id)
    if not success:
        raise HTTPException(status_code=404, detail="Meal plan not found")
    return None