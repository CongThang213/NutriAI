"""
FastAPI Application Entry Point
"""

from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import get_db, get_db_info
from sqlalchemy.orm import Session
from sqlalchemy import text


from app.routes import auth
from app.routes import food



# Initialize FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG
)

# Setup CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS_LIST,  # Từ config
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(food.router)

# Health check endpoint
@app.get("/")
async def root():
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT
    }

@app.get("/health")
async def health_check():
    """Health check for load balancer"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG  # Auto-reload in development
    )
    
    
    
@app.get("/db/info")
async def database_info():
    """Get database connection pool info"""
    return get_db_info()

@app.get("/db/test")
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