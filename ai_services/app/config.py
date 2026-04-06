"""
Configuration Module - NutriAI AI Service
Load và validate environment variables
"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Literal, Optional


class Settings(BaseSettings):
    """
    Application settings từ environment variables
    """
    
    # === Gemini API Configuration ===
    # Pydantic sẽ ưu tiên lấy từ file .env nếu có
    GOOGLE_API_KEY: str = ""
    GOOGLE_AI_API_KEY: str = "" 
    GEMINI_MODEL: str = "models/gemini-2.5-flash"  # Fast & latest
    GEMINI_VISION_MODEL: str = "models/gemini-2.5-flash"
    GEMINI_TEMPERATURE: float = 0.4
    
    # === Database & Redis ===
    # Đổi mặc định về localhost để không bị lỗi "postgres" host name
    BACKEND_DATABASE_URL: str = "postgresql://nutriai_user:nutriai_password@127.0.0.1:5432/nutriai_db"
    REDIS_URL: str = "redis://127.0.0.1:6379/1"
    
    # === Image Processing Settings ===
    MAX_IMAGE_SIZE_MB: int = 10
    TARGET_IMAGE_SIZE_PX: int = 384
    IMAGE_QUALITY: int = 75
    
    # === Service Configuration ===
    ENVIRONMENT: Literal["development", "production"] = "development"
    LOG_LEVEL: str = "INFO"
    
    # === Backend API ===
    BACKEND_API_URL: str = "http://127.0.0.1:8000"
    
    # === Vector Database (Qdrant) ===
    QDRANT_URL: str = "http://127.0.0.1:6333"
    
    # === Pydantic Configuration ===
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,   # Cho phép đọc cả chữ hoa lẫn chữ thường từ .env
        extra="ignore",         # Bỏ qua các biến không khai báo trong class này
        env_ignore_empty=True   # Nếu trong .env để trống thì dùng giá trị mặc định ở trên
    )
    
    @property
    def max_image_size_bytes(self) -> int:
        """Chuyển đổi MB sang bytes"""
        return self.MAX_IMAGE_SIZE_MB * 1024 * 1024
    
    @property
    def is_production(self) -> bool:
        """Check môi trường production"""
        return self.ENVIRONMENT == "production"
    
    @property
    def is_development(self) -> bool:
        """Check môi trường development"""
        return self.ENVIRONMENT == "development"

    def validate_api_key(self) -> bool:
        """
        Validate API key đã được config chưa
        """
        # Ưu tiên lấy GOOGLE_AI_API_KEY, nếu không có thì lấy GOOGLE_API_KEY
        key = self.GOOGLE_AI_API_KEY or self.GOOGLE_API_KEY
        return bool(
            key and 
            len(key) > 30 and 
            key.startswith("AIza")
        )


# Singleton instance
settings = Settings()