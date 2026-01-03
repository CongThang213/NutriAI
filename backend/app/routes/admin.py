"""
Admin Routes
Endpoints for admin user management
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.database import get_db
from app.models.user import User, UserProfile, UserGoal
from app.schemas.user import UserResponse, UserComplete
from app.utils.dependencies import require_admin
from pydantic import BaseModel

router = APIRouter(prefix="/admin", tags=["Admin"])


# ==========================================
# ADMIN SCHEMAS
# ==========================================

class UserListResponse(BaseModel):
    """Paginated user list response"""
    total: int
    skip: int
    limit: int
    users: List[UserResponse]


class UserStatusUpdate(BaseModel):
    """Schema for updating user status"""
    is_active: Optional[bool] = None
    is_admin: Optional[bool] = None
    email_verified: Optional[bool] = None


class UserStats(BaseModel):
    """Admin dashboard statistics"""
    total_users: int
    active_users: int
    admin_users: int
    verified_users: int
    new_users_today: int
    new_users_this_week: int
    new_users_this_month: int


# ==========================================
# ADMIN ENDPOINTS
# ==========================================

@router.get("/users", response_model=UserListResponse)
def list_users(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(20, ge=1, le=100, description="Max records to return"),
    search: Optional[str] = Query(None, description="Search by email or name"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    is_admin: Optional[bool] = Query(None, description="Filter by admin status"),
    current_admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Get paginated list of all users (Admin only)
    
    - Supports pagination with skip/limit
    - Filter by active status, admin status
    - Search by email or full name
    """
    # Build query
    query = db.query(User)
    
    # Apply filters
    if search:
        search_pattern = f"%{search}%"
        query = query.filter(
            (User.email.ilike(search_pattern)) | 
            (User.full_name.ilike(search_pattern))
        )
    
    if is_active is not None:
        query = query.filter(User.is_active == is_active)
    
    if is_admin is not None:
        query = query.filter(User.is_admin == is_admin)
    
    # Get total count
    total = query.count()
    
    # Apply pagination
    users = query.order_by(User.created_at.desc())\
        .offset(skip)\
        .limit(limit)\
        .all()
    
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "users": users
    }


@router.get("/users/{user_id}", response_model=UserComplete)
def get_user_detail(
    user_id: str,
    current_admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Get detailed information about a specific user (Admin only)
    
    Returns user with profile and active goal
    """
    try:
        from uuid import UUID
        user_uuid = UUID(user_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user_id format"
        )
    
    user = db.query(User).filter(User.user_id == user_uuid).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Get profile and active goal
    profile = db.query(UserProfile)\
        .filter(UserProfile.user_id == user_uuid)\
        .first()
    
    active_goal = db.query(UserGoal)\
        .filter(UserGoal.user_id == user_uuid, UserGoal.is_active == True)\
        .first()
    
    # Build response
    response = {
        "user_id": user.user_id,
        "email": user.email,
        "full_name": user.full_name,
        "is_active": user.is_active,
        "is_admin": user.is_admin,
        "email_verified": user.email_verified,
        "created_at": user.created_at,
        "last_login": user.last_login,
        "profile": profile,
        "active_goal": active_goal
    }
    
    return response


@router.patch("/users/{user_id}/status", response_model=UserResponse)
def update_user_status(
    user_id: str,
    status_update: UserStatusUpdate,
    current_admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Update user status (Admin only)
    
    - Can activate/deactivate users
    - Can grant/revoke admin privileges
    - Can verify email
    - Cannot modify own admin status (safety)
    """
    try:
        from uuid import UUID
        user_uuid = UUID(user_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user_id format"
        )
    
    user = db.query(User).filter(User.user_id == user_uuid).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Prevent admin from revoking own admin status
    if user.user_id == current_admin.user_id and status_update.is_admin is False:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot revoke your own admin privileges"
        )
    
    # Update fields
    update_data = status_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(user, field, value)
    
    user.updated_at = datetime.utcnow()
    
    try:
        db.commit()
        db.refresh(user)
        return user
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update user: {str(e)}"
        )


@router.get("/stats", response_model=UserStats)
def get_admin_stats(
    current_admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Get admin dashboard statistics
    
    Returns counts of:
    - Total users
    - Active users
    - Admin users
    - Verified users
    - New users (today, this week, this month)
    """
    from datetime import date, timedelta
    
    today = date.today()
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)
    
    total_users = db.query(User).count()
    active_users = db.query(User).filter(User.is_active == True).count()
    admin_users = db.query(User).filter(User.is_admin == True).count()
    verified_users = db.query(User).filter(User.email_verified == True).count()
    
    new_today = db.query(User)\
        .filter(User.created_at >= datetime.combine(today, datetime.min.time()))\
        .count()
    
    new_week = db.query(User)\
        .filter(User.created_at >= datetime.combine(week_ago, datetime.min.time()))\
        .count()
    
    new_month = db.query(User)\
        .filter(User.created_at >= datetime.combine(month_ago, datetime.min.time()))\
        .count()
    
    return {
        "total_users": total_users,
        "active_users": active_users,
        "admin_users": admin_users,
        "verified_users": verified_users,
        "new_users_today": new_today,
        "new_users_this_week": new_week,
        "new_users_this_month": new_month
    }


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: str,
    current_admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Permanently delete a user (Admin only)
    
    ⚠️ WARNING: This is permanent and will cascade delete:
    - User profile
    - User goals
    - Food logs
    - Weight logs
    
    For safety, consider using deactivate (PATCH /status) instead
    """
    try:
        from uuid import UUID
        user_uuid = UUID(user_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user_id format"
        )
    
    # Prevent admin from deleting themselves
    if user_uuid == current_admin.user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete your own account"
        )
    
    user = db.query(User).filter(User.user_id == user_uuid).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    try:
        db.delete(user)
        db.commit()
        return None
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete user: {str(e)}"
        )