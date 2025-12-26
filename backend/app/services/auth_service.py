"""
Authentication Service

Business logic for user authentication
"""

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException, status
from datetime import datetime
from uuid import UUID

from app.models.user import User, UserProfile
from app.schemas.user import UserCreate, UserLogin
from app.utils.security import verify_password, get_password_hash


def create_user(db: Session, user_data: UserCreate) -> User:
    """
    Create new user account
    
    Args:
        db: Database session
        user_data: User registration data
    
    Returns:
        User: Created user object
    
    Raises:
        HTTPException: 400 if email already exists
    """
    
    # Check if email already exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Hash password
    hashed_password = get_password_hash(user_data.password)
    
    # Create user
    user = User(
        email=user_data.email,
        password_hash=hashed_password,
        full_name=user_data.full_name,
        is_active=True,
        is_admin=False,
        email_verified=False
    )
    
    try:
        db.add(user)
        db.flush()  # Get user_id without committing
        
        # Create default profile
        profile = UserProfile(
            user_id=user.user_id,
            timezone="Asia/Ho_Chi_Minh",
            language="vi"
        )
        db.add(profile)
        
        db.commit()
        db.refresh(user)
        
        return user
        
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )


def authenticate_user(db: Session, login_data: UserLogin) -> User:
    """
    Authenticate user with email and password
    
    Args:
        db: Database session
        login_data: Login credentials
    
    Returns:
        User: Authenticated user object
    
    Raises:
        HTTPException: 401 if credentials invalid
    """
    
    # Find user by email
    user = db.query(User).filter(User.email == login_data.email).first()
    
    # Check user exists and password is correct
    if not user or not verify_password(login_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Check if user is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User account is disabled"
        )
    
    # Update last login timestamp
    user.last_login = datetime.utcnow()
    db.commit()
    
    return user


def get_user_by_id(db: Session, user_id: UUID) -> User:
    """
    Get user by ID
    
    Args:
        db: Database session
        user_id: User UUID
    
    Returns:
        User: User object
    
    Raises:
        HTTPException: 404 if user not found
    """
    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user