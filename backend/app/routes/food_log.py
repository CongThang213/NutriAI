"""
Food Logging Routes
Endpoints for logging meals and tracking weight
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date
from uuid import UUID
import math

from app.schemas.base import PaginatedResponse
from app.database import get_db
from app.models.user import User
from app.schemas import food_log as schemas
from app.services import food_log_service as service
from app.utils.dependencies import get_current_active_user


router = APIRouter(
    prefix="/food-logs",
    tags=["Food & Weight Logging"]
)


# ==========================================
# FOOD LOGGING ENDPOINTS
# ==========================================

@router.post("/", response_model=schemas.FoodLogResponse, status_code=status.HTTP_201_CREATED)
def log_food(
    log_data: schemas.FoodLogCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Log a meal (Hỗ trợ cả Thực phẩm DB và Món ăn AI)
    """
    try:
        # ==========================================
        # NGÃ RẼ 1: MÓN ĂN TỪ AI (KHÔNG CÓ FOOD_ID) -> LƯU THẲNG
        # ==========================================
        if not log_data.food_id:
            print(f"🎯 BACKEND NHẬN ĐƯỢC: {log_data.food_name} - Calo: {log_data.calories}")
            from app.models.food_log import FoodLog
            
            new_log = FoodLog(
                user_id=current_user.user_id,
                food_id=None,
                serving_id=None,
                food_name=log_data.food_name or "Món ăn từ AI",
                serving_size_g=log_data.serving_size_g or 100.0,
                quantity=log_data.quantity,
                calories=log_data.calories or 0.0,
                protein_g=log_data.protein_g or 0.0,
                carbs_g=log_data.carbs_g or 0.0,
                fat_g=log_data.fat_g or 0.0,
                meal_type=log_data.meal_type,
                meal_date=log_data.meal_date,
                was_ai_recognized=log_data.was_ai_recognized
            )
            db.add(new_log)
            db.commit()
            db.refresh(new_log)
            return new_log

        # ==========================================
        # NGÃ RẼ 2: THỰC PHẨM CÓ SẴN (CÓ FOOD_ID) -> LOGIC CŨ
        # ==========================================
        serving_id = log_data.serving_id
        serving_size_g = log_data.serving_size_g
        
        if not serving_id:
            from app.models.food import FoodServing
            
            if serving_size_g:
                servings = db.query(FoodServing).filter(
                    FoodServing.food_id == log_data.food_id
                ).all()
                
                if servings:
                    exact_match = next((s for s in servings if abs(float(s.serving_size_g) - float(serving_size_g)) < 0.1), None)
                    if exact_match:
                        serving_id = exact_match.serving_id
                    else:
                        first_serving = servings[0]
                        serving_id = first_serving.serving_id
                        log_data.quantity = log_data.quantity * (serving_size_g / first_serving.serving_size_g)
                else:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail=f"No servings found for food {log_data.food_id}"
                    )
            else:
                default_serving = db.query(FoodServing).filter(
                    FoodServing.food_id == log_data.food_id
                ).first()
                
                if not default_serving:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail=f"No servings found for food {log_data.food_id}"
                    )
                serving_id = default_serving.serving_id
        
        # Gọi service.log_meal như cũ cho các món có trong CSDL
        food_log = service.log_meal(
            db=db,
            user_id=current_user.user_id,
            food_id=log_data.food_id,
            serving_id=serving_id,
            meal_type=log_data.meal_type,
            meal_date=log_data.meal_date,
            quantity=log_data.quantity,
            meal_time=getattr(log_data, 'meal_time', None),
            notes=getattr(log_data, 'notes', None),
            image_url=getattr(log_data, 'image_url', None)
        )
        return food_log

    except ValueError as e:
        # 💡 Đã đổi từ 404 thành 400 cho đúng tính chất lỗi dữ liệu
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/summary", response_model=schemas.DailySummaryResponse)
def get_daily_summary(
    meal_date: date = Query(..., description="Date to get summary for (YYYY-MM-DD)"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get daily nutrition summary (Decimal-safe)

    - No JOINs
    - Uses snapshot data from FOOD_LOG
    """
    summary = service.get_daily_summary(
        db=db,
        user_id=current_user.user_id,
        target_date=meal_date
    )
    return summary


@router.get("/", response_model=List[schemas.FoodLogResponse])
def get_food_logs_by_date(
    meal_date: date = Query(..., description="Date to get logs for (YYYY-MM-DD)"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get all food logs for a specific date
    """
    return service.get_food_logs_by_date(
        db=db,
        user_id=current_user.user_id,
        target_date=meal_date
    )


@router.delete("/{log_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_food_log(
    log_id: UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Delete a food log entry

    Security: user can only delete their own logs
    """
    deleted = service.delete_food_log(
        db=db,
        log_id=log_id,
        user_id=current_user.user_id
    )

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Food log not found"
        )

    return None


# ==========================================
# WEIGHT LOGGING ENDPOINTS
# ==========================================

@router.post("/weight", response_model=schemas.WeightLogResponse, status_code=status.HTTP_201_CREATED)
def log_weight(
    weight_data: schemas.WeightLogCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Log user weight

    - One entry per day
    - Existing entry will be updated
    """
    try:
        return service.log_weight(
            db=db,
            user_id=current_user.user_id,
            weight_kg=weight_data.weight_kg,
            measured_date=weight_data.measured_date,
            notes=weight_data.notes
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/weight", response_model=PaginatedResponse[schemas.WeightLogResponse])
def get_weight_logs(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Lấy lịch sử cân nặng với đầy đủ Metadata phân trang
    """
    # 1. Gọi hàm service trả về tuple (items, total_count)
    items, total = service.get_weight_history_paginated(
        db=db,
        user_id=current_user.user_id,
        skip=skip,
        limit=limit
    )

    # 2. Tính toán metadata cho Frontend
    current_page = (skip // limit) + 1
    total_pages = math.ceil(total / limit) if total > 0 else 0

    # 3. Trả về đúng format của PaginatedResponse
    return {
        "items": items,
        "total": total,
        "page": current_page,
        "page_size": limit,
        "pages": total_pages
    }


@router.get("/weight/latest", response_model=schemas.WeightLogResponse)
def get_latest_weight(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get latest weight entry
    """
    latest = service.get_latest_weight(
        db=db,
        user_id=current_user.user_id
    )

    if not latest:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No weight logs found"
        )

    return latest
