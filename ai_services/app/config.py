"""
Configuration Module - NutriAI AI Service
Load và validate environment variables
"""

from pydantic_settings import BaseSettings
from typing import Literal


class Settings(BaseSettings):
    """
    Application settings từ environment variables
    """
    
    # === Gemini API Configuration ===
    GOOGLE_API_KEY: str = ""  # Load from .env - no hardcoded default
    GEMINI_MODEL: str = "gemini-2.0-flash"  # Latest flash model with vision support
    GEMINI_VISION_MODEL: str = "gemini-flash-latest"
    GEMINI_TEMPERATURE: float = 0.4
    
    # === Image Processing Settings ===
    MAX_IMAGE_SIZE_MB: int = 10
    TARGET_IMAGE_SIZE_PX: int = 384  # Reduced from 512 for free tier (saves ~40% tokens)
    IMAGE_QUALITY: int = 75  # Reduced from 80 for faster processing
    
    # === Service Configuration ===
    ENVIRONMENT: Literal["development", "production"] = "development"
    LOG_LEVEL: str = "INFO"
    
    # === Backend API ===
    BACKEND_API_URL: str = "http://backend:8000"
    
    class Config:
        env_file = ".env"
        case_sensitive = True
    
    @property
    def max_image_size_bytes(self) -> int:
        """Chuyển đổi MB sang bytes"""
        return self.MAX_IMAGE_SIZE_MB * 1024 * 1024
    
    @property
    def is_production(self) -> bool:
        """Check môi trường production"""
        return self.ENVIRONMENT == "production"
    
    def validate_api_key(self) -> bool:
        """
        Validate API key đã được config chưa
        
        Returns:
            True nếu API key hợp lệ
        """
        return (
            self.GOOGLE_API_KEY and
            len(self.GOOGLE_API_KEY) > 30 and
            self.GOOGLE_API_KEY.startswith("AIza")
        )


# Singleton instance - import từ module này
settings = Settings()