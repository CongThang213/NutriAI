"""
Authentication Routes

API endpoints for user authentication
"""

from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from sqlalchemy.orm import joinedload, selectinload
from app.limiter import limiter

from app.database import get_db
from app.schemas.user import (
    UserCreate,
    UserLogin,
    UserResponse,
    TokenResponse,
    RefreshTokenRequest,
    UserComplete,
    ChangePasswordRequest,
)
from app.services import create_user, authenticate_user, get_user_by_id
from app.services.token_blacklist import blacklist_token, claim_refresh_token_once, is_token_blacklisted
from app.utils.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    verify_token_type,
    verify_password,
    get_password_hash,
)
from app.utils.dependencies import get_current_active_user
from app.models.user import User
from app.config import settings

# Create router
router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


# ==========================================
# REGISTRATION
# ==========================================

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
@limiter.limit("5/hour")
async def register(
    request: Request,
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    _ = request,
    """
    Register new user account
    
    - Creates user with hashed password
    - Creates default user profile
    - Returns user data (without password)
    
    **Note**: Use /api/v1/auth/login to get authentication tokens
    """
    user = create_user(db, user_data)
    return user


# ==========================================
# LOGIN
# ==========================================

@router.post("/login", response_model=TokenResponse)
@limiter.limit("5/minute/ip")
async def login(
    request: Request,
    login_data: UserLogin,
    db: Session = Depends(get_db)
):
    _ = request,
    """
    Authenticate user and return JWT tokens
    
    - Validates email and password
    - Returns access token (15 min) and refresh token (7 days)
    - Updates last_login timestamp
    
    **Token Usage**:
    - Include in requests: `Authorization: Bearer {access_token}`
    - Refresh when expired: POST /api/v1/auth/refresh with refresh_token
    """
    
    # Authenticate user
    user = authenticate_user(db, login_data)
    
    # Create tokens
    tv = int(user.token_version or 0)
    access_token = create_access_token(
        data={"sub": str(user.user_id), "email": user.email, "tv": tv}
    )
    
    refresh_token = create_refresh_token(
        data={"sub": str(user.user_id), "tv": tv}
    )
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60  # Convert to seconds
    )


# ==========================================
# SWAGGER OAUTH2 TOKEN ENDPOINT
# ==========================================

@router.post("/token", response_model=TokenResponse)
@limiter.limit("5/minute/ip")
async def token(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    _ = request,
    """
    OAuth2-compatible token endpoint for Swagger UI (form-encoded).

    Why this exists:
    - FastAPI's Swagger "Authorize" uses OAuth2 password flow which submits
      `application/x-www-form-urlencoded` fields: username + password.
    - Our normal `/api/v1/auth/login` endpoint expects JSON body.

    Usage in Swagger:
    1) Open `/docs`
    2) Click **Authorize**
    3) Enter:
       - username = your email
       - password = your password
    """
    login_data = UserLogin(email=form_data.username, password=form_data.password)

    user = authenticate_user(db, login_data)

    tv = int(user.token_version or 0)
    access_token = create_access_token(
        data={"sub": str(user.user_id), "email": user.email, "tv": tv}
    )

    refresh_token = create_refresh_token(
        data={"sub": str(user.user_id), "tv": tv}
    )

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )


# ==========================================
# REFRESH TOKEN
# ==========================================

@router.post("/refresh", response_model=TokenResponse)
@limiter.limit("10/minute")
async def refresh_token(
    request: Request,
    token_data: RefreshTokenRequest,
    db: Session = Depends(get_db)
):
    _ = request,
    """
    Refresh access token using refresh token
    
    - Validates refresh token
    - Issues new access token
    - Returns new token pair
    
    **Request Body**: `{"refresh_token": "your_refresh_token"}`
    """
    
    # Decode refresh token
    payload = decode_token(token_data.refresh_token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Check if refresh token has been revoked
    if is_token_blacklisted(token_data.refresh_token):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token đã bị vô hiệu hóa hoặc đã được sử dụng. Vui lòng đăng nhập lại.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Verify token type
    if not verify_token_type(payload, "refresh"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type. Expected refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Get user
    user_id_str = payload.get("sub")
    if not user_id_str:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload"
        )
    
    try:
        from uuid import UUID
        user_id = UUID(user_id_str)
        user = get_user_by_id(db, user_id)
    except (ValueError, HTTPException):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload"
        )
    
    # Tokens issued before token_version existed have no `tv` claim; treat as 0.
    try:
        token_ver_int = int(payload.get("tv", 0))
    except (TypeError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if token_ver_int != int(user.token_version or 0):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token đã bị vô hiệu hóa do đổi mật khẩu. Vui lòng đăng nhập lại.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Atomically claim this refresh token (Redis SET NX with in-memory fallback)
    if not claim_refresh_token_once(
        token_data.refresh_token,
        expires_in_seconds=settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token đã bị vô hiệu hóa hoặc đã được sử dụng. Vui lòng đăng nhập lại.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Create new tokens
    tv = int(user.token_version or 0)
    new_access_token = create_access_token(
        data={"sub": str(user.user_id), "email": user.email, "tv": tv}
    )
    
    new_refresh_token = create_refresh_token(
        data={"sub": str(user.user_id), "tv": tv}
    )

    return TokenResponse(
        access_token=new_access_token,
        refresh_token=new_refresh_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )


# ==========================================
# GET CURRENT USER
# ==========================================

@router.get("/me", response_model=UserComplete)
async def get_me(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get current authenticated user information
    
    - Returns user data with profile and active goal
    - Requires valid access token
    """
    
    user = db.query(User).options(
        joinedload(User.profile),
        selectinload(User.goals)
    ).filter(User.user_id == current_user.user_id).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    active_goal = next(
        (goal for goal in user.goals if goal.is_active and not goal.is_deleted),
        None
    )
    
    from app.schemas.user import UserComplete, UserProfileResponse, UserGoalResponse
    
    response = UserComplete(
        user_id=user.user_id,
        email=user.email,
        full_name=user.full_name,
        is_active=user.is_active,
        is_admin=user.is_admin,
        email_verified=user.email_verified,
        created_at=user.created_at,
        last_login=user.last_login,
        profile=UserProfileResponse(**user.profile.__dict__) if user.profile else None,
        active_goal=UserGoalResponse(**active_goal.__dict__) if active_goal else None
    )
    
    return response


# ==========================================
# LOGOUT & TOKEN REVOCATION
# ==========================================

@router.post("/logout", status_code=status.HTTP_200_OK)
async def logout(
    request: Request,
    current_user: User = Depends(get_current_active_user)
):
    """
    Logout current user and invalidate the current access token in Redis blacklist.
    """
    auth_header = request.headers.get("Authorization")
    if auth_header and auth_header.startswith("Bearer "):
        token = auth_header.replace("Bearer ", "", 1).strip()
        blacklist_token(token, expires_in_seconds=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60)

    return {"message": "Đăng xuất thành công, phiên làm việc đã kết thúc"}


# ==========================================
# CHANGE PASSWORD (AUTH SECURITY)
# ==========================================

@router.post("/change-password", status_code=status.HTTP_200_OK)
async def change_password(
    request: Request,
    payload: ChangePasswordRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Change password for authenticated user.
    
    - Verifies current password
    - Enforces new password complexity
    - Hashes and updates new password
    - Revokes current access token to ensure security
    """
    # 1. Verify current password
    if not verify_password(payload.current_password, current_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mật khẩu hiện tại không chính xác"
        )

    # 2. Prevent setting the exact same password
    if verify_password(payload.new_password, current_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mật khẩu mới không được trùng với mật khẩu hiện tại"
        )

    # 3. Hash and persist new password, bump token_version to invalidate all old tokens
    current_user.password_hash = get_password_hash(payload.new_password)
    current_user.token_version = int(current_user.token_version or 0) + 1
    db.commit()

    # 4. Revoke current access token
    auth_header = request.headers.get("Authorization")
    if auth_header and auth_header.startswith("Bearer "):
        token = auth_header.replace("Bearer ", "", 1).strip()
        blacklist_token(token, expires_in_seconds=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60)

    return {"message": "Đổi mật khẩu thành công. Vui lòng đăng nhập lại với mật khẩu mới."}
