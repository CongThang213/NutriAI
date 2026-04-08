"""
Models Package - Export all models
"""

from app.models.user import User, UserProfile, UserGoal
from app.models.food import Food, FoodServing, PortionPreset
from app.models.food_log import FoodLog, WeightLog
from .meal_plan import MealPlan, MealPlanItem
from .recipe import Recipe, RecipeIngredient, RecipeFavorite

__all__ = [
    # User models
    "User",
    "UserProfile",
    "UserGoal",
    
    # Food models
    "Food",
    "FoodServing",
    "PortionPreset",
    
    # Food logging models
    "FoodLog",
    "WeightLog",
    
    # Recipe models
    "Recipe",
    "RecipeIngredient",
    "RecipeFavorite",
    
    # Meal plan models
    "MealPlan",
    "MealPlanItem",
]