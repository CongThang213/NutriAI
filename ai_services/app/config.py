"""
Configuration Module - NutriAI AI Service
Load và validate environment variables
"""


from pydantic_settings import BaseSettings
from typing import Literal
from pydantic import ConfigDict


class Settings(BaseSettings):
    

    """
    Application settings từ environment variables
    """
    
    # === Gemini API Configuration ===
    GOOGLE_API_KEY: str = ""  # Load from .env - no hardcoded default
    GEMINI_MODEL: str = "gemini-3.5-flash-lite"
    GEMINI_VISION_MODEL: str = "gemini-3.5-flash-lite"
    GEMINI_TEMPERATURE: float = 0.4
    
    # === Image Processing Settings ===
    MAX_IMAGE_SIZE_MB: int = 10
    TARGET_IMAGE_SIZE_PX: int = 384  # Reduced from 512 for free tier (saves ~40% tokens)
    IMAGE_QUALITY: int = 75  # Reduced from 80 for faster processing
    
    # === Service Configuration ===
    ENVIRONMENT: Literal["development", "production"] = "development"
    LOG_LEVEL: str = "INFO"
    REDIS_URL: str = "redis://redis:6379/0"  # cache kết quả vision
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:5173"
    TRUSTED_PROXY_IPS: str = "127.0.0.1,::1"
    ENABLE_AI_WRITE_TOOLS: bool = False
    
    model_config = ConfigDict(extra="allow")
    
    # === Backend API ===
    BACKEND_API_URL: str = "http://backend:8000"
    
    # Pydantic v2: dùng model_config thay cho class Config
    # env_file và case_sensitive có thể truyền qua model_config nếu cần
    # model_config = ConfigDict(extra="allow", env_file=".env", case_sensitive=True)
    
    @property
    def max_image_size_bytes(self) -> int:
        """Chuyển đổi MB sang bytes"""
        return self.MAX_IMAGE_SIZE_MB * 1024 * 1024
    
    @property
    def is_production(self) -> bool:
        """Check môi trường production"""
        return self.ENVIRONMENT == "production"

    @property
    def CORS_ORIGINS_LIST(self) -> list[str]:
        """Convert comma-separated origins string to a clean list."""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]
    
    def validate_api_key(self) -> bool:
        """
        Validate API key đã được config chưa
        
        Returns:
            True nếu API key hợp lệ
        """
        return (
            self.GOOGLE_API_KEY and
            len(self.GOOGLE_API_KEY) > 30
        )


# Singleton instance - import từ module này
settings = Settings()