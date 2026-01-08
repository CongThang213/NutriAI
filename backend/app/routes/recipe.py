"""
Recipe Routes
API endpoints for recipe management
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.models.user import User
from app.schemas import recipe as schemas
from app.services import recipe_service
from app.utils.dependencies import get_current_active_user, require_admin


router = APIRouter(
    prefix="/recipes",
    tags=["Recipes"]
)


# ==========================================
# RECIPE CRUD
# ==========================================

@router.post("", response_model=schemas.RecipeDetailResponse, status_code=status.HTTP_201_CREATED)
def create_recipe(
    recipe_data: schemas.RecipeCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Create new recipe with ingredients
    
    **Body:**
    - name_vi: Recipe name in Vietnamese (required)
    - category: Recipe category (required)
    - servings: Number of servings (required)
    - ingredients: List of ingredients (required, min 1)
    - instructions: Cooking instructions
    - prep_time_minutes: Preparation time
    - cook_time_minutes: Cooking time
    - difficulty_level: easy/medium/hard
    - tags: Array of tags
    
    **Returns:**
    - Created recipe with calculated nutrition
    
    **Example:**
    ```json
    {
      "name_vi": "Phở bò",
      "category": "Soup",
      "servings": 4,
      "prep_time_minutes": 30,
      "cook_time_minutes": 120,
      "difficulty_level": "medium",
      "ingredients": [
        {
          "ingredient_name": "Beef bones",
          "quantity": 1000,
          "unit": "gram",
          "notes": "For broth"
        },
        {
          "food_id": "uuid-of-rice-noodles",
          "ingredient_name": "Rice noodles",
          "quantity": 400,
          "unit": "gram"
        }
      ],
      "instructions": "1. Boil bones...",
      "tags": ["vietnamese", "soup", "beef"]
    }
    ```
    """
    
    try:
        recipe = recipe_service.create_recipe(
            db=db,
            recipe_data=recipe_data.model_dump(),
            creator_id=current_user.user_id
        )
        
        return recipe
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("", response_model=List[schemas.RecipeResponse])
def get_recipes(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    category: Optional[str] = Query(None),
    difficulty: Optional[str] = Query(None, regex="^(easy|medium|hard)$"),
    max_cook_time: Optional[int] = Query(None, ge=0),
    tags: Optional[str] = Query(None, description="Comma-separated tags"),
    verified_only: bool = Query(False),
    db: Session = Depends(get_db)
):
    """
    Get recipes with optional filtering
    
    **Query Parameters:**
    - skip: Pagination offset (default: 0)
    - limit: Number of recipes (1-100, default: 20)
    - category: Filter by category
    - difficulty: Filter by difficulty (easy/medium/hard)
    - max_cook_time: Maximum total cooking time in minutes
    - tags: Comma-separated tags (e.g., "vegetarian,low-carb")
    - verified_only: Only return admin-verified recipes
    
    **Returns:**
    - Array of recipes matching filters
    
    **Example:**
    ```
    GET /recipes?category=Soup&difficulty=easy&max_cook_time=60
    GET /recipes?tags=vegetarian,healthy&verified_only=true
    ```
    """
    
    # Parse tags
    tags_list = [tag.strip() for tag in tags.split(",")] if tags else None
    
    recipes = recipe_service.get_recipes(
        db=db,
        skip=skip,
        limit=limit,
        category=category,
        difficulty=difficulty,
        max_cook_time=max_cook_time,
        tags=tags_list,
        verified_only=verified_only
    )
    
    return recipes


@router.get("/search", response_model=List[schemas.RecipeResponse])
def search_recipes(
    q: str = Query(..., min_length=1, max_length=100, description="Search query"),
    limit: int = Query(20, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """
    Search recipes by name or description
    
    **Query Parameters:**
    - q: Search query string (required)
    - limit: Maximum number of results (1-50, default: 20)
    
    **Returns:**
    - Array of recipes matching search query
    
    **Example:**
    ```
    GET /recipes/search?q=phở
    GET /recipes/search?q=chicken&limit=10
    ```
    """
    
    recipes = recipe_service.search_recipes(
        db=db,
        query=q,
        limit=limit
    )
    
    return recipes


@router.get("/categories", response_model=List[str])
def get_categories(db: Session = Depends(get_db)):
    """
    Get all recipe categories
    
    **Returns:**
    - Array of unique category names
    
    **Example:**
    ```
    GET /recipes/categories
    ```
    """
    
    categories = recipe_service.get_recipe_categories(db)
    return categories


@router.get("/popular", response_model=List[schemas.RecipeResponse])
def get_popular_recipes(
    limit: int = Query(10, ge=1, le=50),
    time_period: str = Query("all_time", regex="^(all_time|month|week)$"),
    db: Session = Depends(get_db)
):
    """
    Get popular recipes by views and favorites
    
    **Query Parameters:**
    - limit: Number of recipes (1-50, default: 10)
    - time_period: all_time, month, or week (default: all_time)
    
    **Returns:**
    - Array of popular recipes sorted by popularity
    
    **Example:**
    ```
    GET /recipes/popular?limit=10&time_period=week
    ```
    """
    
    recipes = recipe_service.get_popular_recipes(
        db=db,
        limit=limit,
        time_period=time_period
    )
    
    return recipes


@router.get("/recommendations", response_model=List[schemas.RecipeResponse])
def get_recommendations(
    limit: int = Query(10, ge=1, le=20),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get personalized recipe recommendations
    
    Based on user's favorite recipes and preferences
    
    **Query Parameters:**
    - limit: Number of recommendations (1-20, default: 10)
    
    **Returns:**
    - Array of recommended recipes
    
    **Example:**
    ```
    GET /recipes/recommendations?limit=10
    ```
    """
    
    recommendations = recipe_service.get_recipe_recommendations(
        db=db,
        user_id=current_user.user_id,
        limit=limit
    )
    
    return recommendations


@router.get("/{recipe_id}", response_model=schemas.RecipeDetailResponse)
def get_recipe_detail(
    recipe_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get detailed recipe information
    
    Includes ingredients, instructions, and nutrition
    Automatically increments view count
    
    **Path Parameters:**
    - recipe_id: Recipe UUID
    
    **Returns:**
    - Detailed recipe information with ingredients
    
    **Example:**
    ```
    GET /recipes/{recipe_id}
    ```
    """
    
    try:
        from uuid import UUID
        recipe_uuid = UUID(recipe_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid recipe ID format")
    
    recipe = recipe_service.get_recipe_by_id(
        db=db,
        recipe_id=recipe_uuid,
        increment_view=True
    )
    
    if not recipe:
        raise HTTPException(status_code=404, detail="Recipe not found")
    
    # Check if user has favorited this recipe
    is_favorited = recipe_service.is_favorited(
        db=db,
        user_id=current_user.user_id,
        recipe_id=recipe_uuid
    )
    
    # Add is_favorited to response
    recipe_dict = {
        **recipe.__dict__,
        "is_favorited": is_favorited
    }
    
    return recipe_dict


@router.patch("/{recipe_id}", response_model=schemas.RecipeDetailResponse)
def update_recipe(
    recipe_id: str,
    recipe_data: schemas.RecipeUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Update recipe (only by creator)
    
    **Path Parameters:**
    - recipe_id: Recipe UUID
    
    **Body:**
    - Any recipe fields to update (all optional)
    
    **Returns:**
    - Updated recipe
    
    **Example:**
    ```json
    PATCH /recipes/{recipe_id}
    {
      "difficulty_level": "easy",
      "prep_time_minutes": 20,
      "tags": ["quick", "easy", "healthy"]
    }
    ```
    """
    
    try:
        from uuid import UUID
        recipe_uuid = UUID(recipe_id)
        
        updated_recipe = recipe_service.update_recipe(
            db=db,
            recipe_id=recipe_uuid,
            recipe_data=recipe_data.model_dump(exclude_unset=True),
            user_id=current_user.user_id
        )
        
        return updated_recipe
        
    except ValueError as e:
        if "not found" in str(e).lower():
            raise HTTPException(status_code=404, detail=str(e))
        elif "not authorized" in str(e).lower():
            raise HTTPException(status_code=403, detail=str(e))
        else:
            raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{recipe_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_recipe(
    recipe_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Delete recipe (soft delete, only by creator)
    
    **Path Parameters:**
    - recipe_id: Recipe UUID
    
    **Returns:**
    - 204 No Content on success
    
    **Example:**
    ```
    DELETE /recipes/{recipe_id}
    ```
    """
    
    try:
        from uuid import UUID
        recipe_uuid = UUID(recipe_id)
        
        recipe_service.delete_recipe(
            db=db,
            recipe_id=recipe_uuid,
            user_id=current_user.user_id,
            soft_delete=True
        )
        
        return None
        
    except ValueError as e:
        if "not found" in str(e).lower():
            raise HTTPException(status_code=404, detail=str(e))
        elif "not authorized" in str(e).lower():
            raise HTTPException(status_code=403, detail=str(e))
        else:
            raise HTTPException(status_code=400, detail=str(e))


# ==========================================
# FAVORITES
# ==========================================

@router.post("/{recipe_id}/favorite", response_model=schemas.RecipeFavoriteResponse, status_code=status.HTTP_201_CREATED)
def add_favorite(
    recipe_id: str,
    favorite_data: schemas.RecipeFavoriteCreate = schemas.RecipeFavoriteCreate(),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Add recipe to favorites
    
    **Path Parameters:**
    - recipe_id: Recipe UUID
    
    **Body (optional):**
    - notes: Personal notes about the recipe
    
    **Returns:**
    - Favorite record
    
    **Example:**
    ```json
    POST /recipes/{recipe_id}/favorite
    {
      "notes": "My mom's version is better!"
    }
    ```
    """
    
    try:
        from uuid import UUID
        recipe_uuid = UUID(recipe_id)
        
        favorite = recipe_service.add_favorite(
            db=db,
            user_id=current_user.user_id,
            recipe_id=recipe_uuid,
            notes=favorite_data.notes
        )
        
        return favorite
        
    except ValueError as e:
        if "not found" in str(e).lower():
            raise HTTPException(status_code=404, detail=str(e))
        elif "already" in str(e).lower():
            raise HTTPException(status_code=409, detail=str(e))
        else:
            raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{recipe_id}/favorite", status_code=status.HTTP_204_NO_CONTENT)
def remove_favorite(
    recipe_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Remove recipe from favorites
    
    **Path Parameters:**
    - recipe_id: Recipe UUID
    
    **Returns:**
    - 204 No Content on success
    
    **Example:**
    ```
    DELETE /recipes/{recipe_id}/favorite
    ```
    """
    
    try:
        from uuid import UUID
        recipe_uuid = UUID(recipe_id)
        
        removed = recipe_service.remove_favorite(
            db=db,
            user_id=current_user.user_id,
            recipe_id=recipe_uuid
        )
        
        if not removed:
            raise HTTPException(status_code=404, detail="Recipe not in favorites")
        
        return None
        
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid recipe ID")


@router.get("/favorites/my", response_model=List[schemas.RecipeResponse])
def get_my_favorites(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get user's favorite recipes
    
    **Query Parameters:**
    - skip: Pagination offset (default: 0)
    - limit: Number of recipes (1-100, default: 20)
    
    **Returns:**
    - Array of favorited recipes
    
    **Example:**
    ```
    GET /recipes/favorites/my?limit=20
    ```
    """
    
    favorites = recipe_service.get_user_favorites(
        db=db,
        user_id=current_user.user_id,
        skip=skip,
        limit=limit
    )
    
    return favorites


# ==========================================
# ADMIN ENDPOINTS
# ==========================================

@router.patch("/{recipe_id}/verify", response_model=schemas.RecipeDetailResponse)
def verify_recipe(
    recipe_id: str,
    current_admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Verify recipe (admin only)
    
    **Path Parameters:**
    - recipe_id: Recipe UUID
    
    **Returns:**
    - Updated recipe with is_verified=True
    
    **Example:**
    ```
    PATCH /recipes/{recipe_id}/verify
    ```
    """
    
    try:
        from uuid import UUID
        recipe_uuid = UUID(recipe_id)
        
        recipe = recipe_service.get_recipe_by_id(db, recipe_uuid, increment_view=False)
        if not recipe:
            raise HTTPException(status_code=404, detail="Recipe not found")
        
        recipe.is_verified = True
        db.commit()
        db.refresh(recipe)
        
        return recipe
        
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid recipe ID")