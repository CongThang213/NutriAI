"""
FastAPI Application Entry Point
"""

from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings

from app.database import get_db, get_db_info
from sqlalchemy.orm import Session
from sqlalchemy import text

# Import all routers
from app.routes import auth
from app.routes import food
from app.routes import food_log
from app.routes import user
from app.routes import goal
from app.routes import admin
from app.routes import meal_plan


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

# Setup CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS_LIST,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==========================================
# INCLUDE ROUTERS
# ==========================================

# Public routes
app.include_router(auth.router)

# Protected user routes
app.include_router(user.router)      # User profile
app.include_router(goal.router)      # User goals
app.include_router(food.router)      # Food database
app.include_router(food_log.router)  # Food & weight logging
app.include_router(meal_plan.router) # Meal planning

# Admin routes
app.include_router(admin.router)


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
        return {
            "status": "error",
            "error": str(e)
        }


# ==========================================
# STARTUP/SHUTDOWN EVENTS
# ==========================================

@app.on_event("startup")
async def startup_event():
    """Application startup tasks"""
    print(f"🚀 {settings.APP_NAME} v{settings.APP_VERSION} starting...")
    print(f"📍 Environment: {settings.ENVIRONMENT}")
    print(f"🌐 Swagger UI: http://{settings.HOST}:{settings.PORT}/docs")


@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown tasks"""
    print(f"👋 {settings.APP_NAME} shutting down...")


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