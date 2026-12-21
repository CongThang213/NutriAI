"""
Food Service

Business logic for food operations
"""

from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from uuid import UUID

from app.models.food import Food, FoodServing
from app.schemas.food import FoodCreate
from app.services.name_matcher_service import get_dynamic_threshold, name_matcher


def get_foods(
    db: Session,
    skip: int = 0,
    limit: int = 20,
    category: Optional[str] = None,
    verified_only: bool = True
) -> tuple[List[Food], int]:
    """
    Get list of foods with pagination
    
    Args:
        db: Database session
        skip: Number of records to skip
        limit: Number of records to return
        category: Filter by category (optional)
        verified_only: Only return verified foods
    
    Returns:
        Tuple of (foods list, total count)
    """
    
    # Base query
    query = db.query(Food).filter(Food.is_deleted == False)
    
    # Apply filters
    if verified_only:
        query = query.filter(Food.is_verified == True)
    
    if category:
        query = query.filter(Food.category == category)
    
    # Get total count
    total = query.count()
    
    # Apply pagination
    foods = query.order_by(Food.name_vi).offset(skip).limit(limit).all()
    
    return foods, total


def search_foods(
    db: Session,
    query: str,
    skip: int = 0,
    limit: int = 20,
    threshold: Optional[int] = None
) -> tuple[List[Food], int]:
    """
    Search foods by name (full-text search)
    
    Args:
        db: Database session
        query: Search query
        skip: Offset
        limit: Limit
    
    Returns:
        Tuple of (foods list, total count)
    """
    
    foods = db.query(Food).filter(
        Food.is_deleted == False,
        Food.is_verified == True
    ).all()

    ranked_matches = name_matcher.rank_candidates(
        query=query,
        candidates=[
            ([food.name_vi, food.name_en], food)
            for food in foods
        ],
        threshold=threshold if threshold is not None else get_dynamic_threshold(query)
    )

    total = len(ranked_matches)
    paginated_hits = ranked_matches[skip:skip + limit]
    paginated_foods: List[Food] = []

    for hit in paginated_hits:
        hit.item.match_score = round(hit.score / 100.0, 3)
        hit.item.matched_name = hit.matched_name
        paginated_foods.append(hit.item)

    return paginated_foods, total


def get_food_by_id(db: Session, food_id: UUID) -> Optional[Food]:
    """
    Get food by ID with servings
    
    Args:
        db: Database session
        food_id: Food UUID
    
    Returns:
        Food with servings or None
    """
    food = db.query(Food).options(
        joinedload(Food.servings)
    ).filter(Food.food_id == food_id, Food.is_deleted == False).first()
    
    return food


def update_food(db: Session, food_id: UUID, changes: dict) -> Optional[Food]:
    """Update a food (admin only). Returns None if not found."""
    food = db.query(Food).filter(
        Food.food_id == food_id, Food.is_deleted == False
    ).first()
    if not food:
        return None
    for field, value in changes.items():
        setattr(food, field, value)
    db.commit()
    db.refresh(food)
    return food


def delete_food(db: Session, food_id: UUID) -> bool:
    """Soft delete a food (admin only). Returns False if not found."""
    food = db.query(Food).filter(
        Food.food_id == food_id, Food.is_deleted == False
    ).first()
    if not food:
        return False
    food.soft_delete()
    db.commit()
    return True




def create_food(db: Session, food_data: FoodCreate, created_by: UUID) -> Food:
    """
    Create new food (admin only). Admin-created foods are verified immediately.
    
    Args:
        db: Database session
        food_data: Food creation data
        created_by: User UUID who creates the food
    
    Returns:
        Created food
    """
    # `create_by` (schema) is not a column; `source` is always set by the server.
    data = food_data.model_dump(exclude={"create_by", "source"})
    food = Food(
        **data,
        created_by=created_by,
        is_verified=True,  # created by an admin, so trusted and immediately searchable
        source="admin"
    )
    
    db.add(food)
    db.commit()
    db.refresh(food)
    
    return food


def get_categories(db: Session) -> List[str]:
    """
    Get all unique food categories
    
    Args:
        db: Database session
    
    Returns:
        List of category names
    """
    categories = db.query(Food.category).distinct().all()
    return [cat[0] for cat in categories if cat[0]]
