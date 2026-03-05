"""API routes package for ai_services."""
"""
NutriAI AI Service
Main package initialization
"""

__version__ = "1.0.0"
__author__ = "NutriAI Team"

# File này giúp Python nhận diện app/ là một package

# === app/routes/__init__.py ===
# Import routers để dễ sử dụng
from app.routes import vision, nutrition

# === app/services/__init__.py ===
# Import services
from app.services import vision_service, nutrition_service, fuzzy_matcher

# === app/utils/__init__.py ===  
# Import utilities
from app.utils import image_processing