"""
FastAPI Application Entry Point
"""

from fastapi import FastAPI, Depends, Request, status, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.encoders import jsonable_encoder
from app.config import settings
from sqlalchemy.exc import IntegrityError, OperationalError
from fastapi.exceptions import RequestValidationError

from app.database import get_db, get_db_info
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.utils.error_response import error_json_response

# Brute Force or DoS
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from app.limiter import limiter

import logging

# Import all routers
from app.routes import auth
from app.routes import food
from app.routes import food_log
from app.routes import user
from app.routes import goal
from app.routes import admin
from app.routes import meal_plan
from app.routes import analytics
from app.routes import uploads
from app.routes import recipe
from app.routes import recommend
from app.routes import nutrition
from app.routes import chat
from app.routes import chat_insight
from app.routes import chat_history_search
from app.routes import chat_reminder
from app.routes import user_memory
from app.routes import ingredient
from fastapi.staticfiles import StaticFiles



# Khởi tạo Logger để ghi lại vết lỗi hệ thống
logger = logging.getLogger("uvicorn.error")

# Initialize FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
    description="""
    NutriAI - Smart Nutrition System for Vietnamese Market
    
    ## Features
    
    * **Authentication**: Register, login, JWT tokens
    * **User Management**: Profile, goals, preferences
    * **Food Database**: 500+ Vietnamese foods, barcode lookup
    * **Food Logging**: Daily meal tracking with nutrition snapshots
    * **Weight Tracking**: Progress monitoring
    * **Admin Panel**: User & food management
    
    ## Authentication
    
    Most endpoints require authentication. After login:
    1. Use the `access_token` from login response
    2. Click "Authorize" button (🔒) at top right
    3. Enter: `Bearer <your_access_token>`
    """,
    docs_url="/docs",
    redoc_url="/redoc"
)


# 1. Khởi tạo limiter dựa trên IP của người gọi
app.state.limiter = limiter

# 2. Đăng ký handler để xử lý khi người dùng vượt quá số lần gọi cho phép
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# ==========================================
# GLOBAL EXCEPTION HANDLERS
# ==========================================

@app.exception_handler(IntegrityError)
async def integrity_exception_handler(request: Request, exc: IntegrityError):
    """Xử lý lỗi ràng buộc Database (Ví dụ: Trùng email, sai khóa ngoại)"""
    logger.error(f"Database Integrity Error: {str(exc)}")
    return error_json_response(
        status_code=status.HTTP_409_CONFLICT,
        message="Xung đột dữ liệu hoặc vi phạm ràng buộc hệ thống.",
        request=request,
        error_code="INTEGRITY_ERROR",
    )

@app.exception_handler(OperationalError)
async def operational_exception_handler(request: Request, exc: OperationalError):
    """Xử lý lỗi kết nối Database (Ví dụ: DB bị sập)"""
    logger.critical(f"Database Connection Error: {str(exc)}")
    return error_json_response(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        message="Không thể kết nối đến cơ sở dữ liệu. Vui lòng thử lại sau.",
        request=request,
        error_code="DB_UNAVAILABLE",
    )

@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    """Xử lý các lỗi logic nghiệp vụ mà chúng ta chủ động raise"""
    return error_json_response(
        status_code=status.HTTP_400_BAD_REQUEST,
        message=str(exc),
        request=request,
        error_code="VALUE_ERROR",
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Chuẩn hóa lỗi HTTPException thành một format thống nhất cho FE."""
    message = "Request failed"
    details = None

    if isinstance(exc.detail, dict):
        details = exc.detail
        message = str(exc.detail.get("message") or exc.detail.get("detail") or message)
    elif exc.detail:
        message = str(exc.detail)

    return error_json_response(
        status_code=exc.status_code,
        message=message,
        request=request,
        error_code=f"HTTP_{exc.status_code}",
        details=details,
    )


@app.exception_handler(RequestValidationError)
async def request_validation_exception_handler(request: Request, exc: RequestValidationError):
    """Chuẩn hóa lỗi input validation để FE render message nhất quán."""
    return error_json_response(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        message="Invalid request payload or query parameters",
        request=request,
        error_code="REQUEST_VALIDATION_ERROR",
        details=jsonable_encoder(exc.errors()),
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    """Fallback handler tránh lộ internal details ra client."""
    logger.exception("Unhandled exception: %s", exc)
    return error_json_response(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        message="Internal server error",
        request=request,
        error_code="INTERNAL_ERROR",
    )

# Setup CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS_LIST,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept", "Accept-Language"],
)

# Serve uploaded images (URLs returned by /uploads/* start with /static/uploads)
app.mount("/static/uploads", StaticFiles(directory=uploads.UPLOAD_DIR), name="uploads")

# ==========================================
# INCLUDE ROUTERS
# ==========================================

API_V1_PREFIX = "/api/v1"

# Canonical API v1 routes shown in OpenAPI/Swagger
app.include_router(auth.router, prefix=API_V1_PREFIX)
app.include_router(user.router, prefix=API_V1_PREFIX)      # User profile
app.include_router(goal.router, prefix=API_V1_PREFIX)      # User goals
app.include_router(food.router, prefix=API_V1_PREFIX)      # Food database
app.include_router(nutrition.router, prefix=API_V1_PREFIX) # Nutrition search
app.include_router(food_log.router, prefix=API_V1_PREFIX)  # Food & weight logging
app.include_router(recipe.router, prefix=API_V1_PREFIX)    # Recipe management & matcher
app.include_router(meal_plan.router, prefix=API_V1_PREFIX) # Meal planning
app.include_router(analytics.router, prefix=f"{API_V1_PREFIX}/analytics", tags=["Analytics"]) # Analytics
app.include_router(uploads.router, prefix=API_V1_PREFIX)   # File uploads
app.include_router(recommend.router, prefix=API_V1_PREFIX) # Food recommendation
app.include_router(chat.router, prefix=API_V1_PREFIX)      # Chatbot
app.include_router(chat_insight.router, prefix=API_V1_PREFIX)  # Chatbot insight dashboard
app.include_router(admin.router, prefix=API_V1_PREFIX)     # Admin routes
app.include_router(chat_history_search.router, prefix=API_V1_PREFIX)  # Chat history search
app.include_router(chat_reminder.router, prefix=API_V1_PREFIX)  # Chatbot reminder/gợi ý
app.include_router(user_memory.router, prefix=API_V1_PREFIX)  # User memory management
app.include_router(ingredient.router, prefix=API_V1_PREFIX)   # Ingredient matching

# Legacy compatibility routes hidden from schema.
# This keeps current clients working while new integrations move to /api/v1/*.
app.include_router(auth.router, include_in_schema=False)
app.include_router(user.router, include_in_schema=False)
app.include_router(goal.router, include_in_schema=False)
app.include_router(food.router, include_in_schema=False)
app.include_router(nutrition.router, include_in_schema=False)
app.include_router(food_log.router, include_in_schema=False)
app.include_router(ingredient.router, include_in_schema=False)
app.include_router(meal_plan.router, include_in_schema=False)
app.include_router(recipe.router, prefix="/api", include_in_schema=False)
app.include_router(recommend.router, prefix="/api", include_in_schema=False)
app.include_router(chat.router, include_in_schema=False)
app.include_router(admin.router, include_in_schema=False)


# ==========================================
# HEALTH CHECK ENDPOINTS
# ==========================================

@app.get("/", tags=["Health"])
async def root():
    """Root endpoint with API information"""
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check for load balancer"""
    return {"status": "healthy"}


@app.get("/db/info", tags=["Database"])
async def database_info():
    """Get database connection pool info"""
    return get_db_info()


@app.get("/db/test", tags=["Database"])
async def test_database(db: Session = Depends(get_db)):
    """
    Test database connection
    
    This endpoint uses dependency injection:
    - get_db() creates a session
    - Session is injected into db parameter
    - Session is automatically closed after response
    """
    try:
        # Execute a simple query
        result = db.execute(text("SELECT 1 as test"))
        row = result.fetchone()
        
        return {
            "status": "connected",
            "test_query_result": row[0],
            "message": "Database connection is working!"
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database test query failed"
        ) from e


# ==========================================
# STARTUP/SHUTDOWN EVENTS
# ==========================================

@app.on_event("startup")
async def startup_event():
    """Application startup tasks"""
    logger.info(f"{settings.APP_NAME} v{settings.APP_VERSION} starting...")
    logger.info(f"Environment: {settings.ENVIRONMENT}")
    logger.info(f"Swagger UI: http://{settings.HOST}:{settings.PORT}/docs")


@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown tasks"""
    logger.info(f"{settings.APP_NAME} shutting down...")


# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG  # Auto-reload in development
    )
