"""
Backend nutrition routes.

These endpoints expose one unified nutrition search/calculation surface for both:
- foods: raw ingredients with nutrition per 100g
- recipes: prepared dishes with nutrition per serving
"""

from time import time
from typing import Any, Dict, List, Optional, Tuple
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.food import Food, PortionPreset
from app.models.recipe import Recipe
from app.schemas.nutrition import (
    CalculateNutritionRequest,
    CalculateNutritionResponse,
    NutritionSearchRequest,
    NutritionSearchResponse,
)
from app.services.food_service import get_food_by_id, search_foods
from app.services.recipe_service import get_recipe_by_id, search_recipes


router = APIRouter(
    prefix="/nutrition",
    tags=["Nutrition Search"]
)


def _serialize_food_for_search(food: Food) -> dict:
    return {
        "food_id": str(food.food_id),
        "name_vi": food.name_vi,
        "name_en": food.name_en,
        "category": food.category,
        "source": food.source,
        "nutrition": {
            "serving_size_g": 100.0,
            "calories_per_100g": float(food.calories_per_100g),
            "protein_per_100g": float(food.protein_per_100g or 0),
            "carbs_per_100g": float(food.carbs_per_100g or 0),
            "fat_per_100g": float(food.fat_per_100g or 0),
        },
        "is_verified": food.is_verified
    }


def _get_recipe_reference_portion(db: Session, recipe_id: UUID) -> Tuple[float, str]:
    preset = db.query(PortionPreset).filter(
        PortionPreset.recipe_id == recipe_id
    ).order_by(
        PortionPreset.is_default.desc(),
        PortionPreset.sort_order.asc()
    ).first()

    if preset:
        return float(preset.grams), preset.display_name_vi or "Khẩu phần mặc định"

    return 400.0, "Khẩu phần ước lượng"


def _serialize_recipe_for_search(recipe: Recipe, db: Session) -> dict:
    default_grams, default_label = _get_recipe_reference_portion(db, recipe.recipe_id)
    return {
        "recipe_id": str(recipe.recipe_id),
        "name_vi": recipe.name_vi,
        "name_en": recipe.name_en,
        "category": recipe.category,
        "source": recipe.source,
        "servings": recipe.servings,
        "default_portion_grams": default_grams,
        "default_portion_label": default_label,
        "nutrition": {
            "calories_per_serving": float(recipe.calories_per_serving or 0),
            "protein_g": float(recipe.protein_per_serving or 0),
            "carbs_g": float(recipe.carbs_per_serving or 0),
            "fat_g": float(recipe.fat_per_serving or 0),
        },
        "is_verified": recipe.is_verified
    }


def _build_candidate(
    item_type: str,
    item_payload: dict,
    match_score: float,
    matched_name: Optional[str]
) -> dict:
    candidate = {
        "item_type": item_type,
        "item_id": item_payload.get(f"{item_type}_id"),
        "item_name": item_payload.get("name_vi"),
        "item": item_payload,
        "similarity_score": round(float(match_score) * 100, 1),
        "matched_name": matched_name or item_payload.get("name_vi", "")
    }
    candidate[item_type] = item_payload
    return candidate


def _sort_candidates(candidates: List[dict]) -> List[dict]:
    return sorted(
        candidates,
        key=lambda item: (
            item.get("similarity_score", 0.0),
            1 if item.get("item_type") == "recipe" else 0,
            -len(item.get("matched_name") or item.get("item", {}).get("name_vi", ""))
        ),
        reverse=True
    )


def _search_candidates(
    db: Session,
    query: str,
    limit: int,
    threshold: Optional[int],
    item_types: List[str]
) -> Tuple[List[dict], int]:
    candidates: List[dict] = []
    total_matches = 0

    if "food" in item_types:
        foods, food_total = search_foods(
            db=db,
            query=query,
            skip=0,
            limit=limit,
            threshold=threshold
        )
        total_matches += food_total
        for food in foods:
            candidates.append(
                _build_candidate(
                    item_type="food",
                    item_payload=_serialize_food_for_search(food),
                    match_score=float(getattr(food, "match_score", 0) or 0),
                    matched_name=getattr(food, "matched_name", food.name_vi)
                )
            )

    if "recipe" in item_types:
        recipes = search_recipes(
            db=db,
            query=query,
            limit=limit,
            threshold=threshold
        )
        total_matches += len(recipes)
        for recipe in recipes:
            candidates.append(
                _build_candidate(
                    item_type="recipe",
                    item_payload=_serialize_recipe_for_search(recipe, db),
                    match_score=float(getattr(recipe, "match_score", 0) or 0),
                    matched_name=getattr(recipe, "matched_name", recipe.name_vi)
                )
            )

    return _sort_candidates(candidates), total_matches


def _calculate_food_portion_nutrition(food: Food, portion_grams: float) -> dict:
    ratio = portion_grams / 100.0
    return {
        "calories": round(float(food.calories_per_100g) * ratio, 2),
        "protein_g": round(float(food.protein_per_100g or 0) * ratio, 2),
        "carbs_g": round(float(food.carbs_per_100g or 0) * ratio, 2),
        "fat_g": round(float(food.fat_per_100g or 0) * ratio, 2)
    }


def _calculate_recipe_portion_nutrition(
    recipe: Recipe,
    portion_grams: float,
    reference_portion_grams: float
) -> dict:
    ratio = portion_grams / reference_portion_grams if reference_portion_grams > 0 else 1.0
    return {
        "calories": round(float(recipe.calories_per_serving or 0) * ratio, 2),
        "protein_g": round(float(recipe.protein_per_serving or 0) * ratio, 2),
        "carbs_g": round(float(recipe.carbs_per_serving or 0) * ratio, 2),
        "fat_g": round(float(recipe.fat_per_serving or 0) * ratio, 2)
    }


def _get_food_or_400(db: Session, food_id: str) -> Food:
    try:
        food = get_food_by_id(db, UUID(food_id))
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid food_id: {exc}"
        ) from exc

    if not food:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Food not found: {food_id}"
        )

    return food


def _get_recipe_or_400(db: Session, recipe_id: str) -> Recipe:
    try:
        recipe = get_recipe_by_id(db, UUID(recipe_id), increment_view=False)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid recipe_id: {exc}"
        ) from exc

    if not recipe:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Recipe not found: {recipe_id}"
        )

    return recipe


def _resolve_item_from_request(
    db: Session,
    request: CalculateNutritionRequest
) -> Tuple[str, Any]:
    if request.food_id:
        return "food", _get_food_or_400(db, request.food_id)

    if request.recipe_id:
        return "recipe", _get_recipe_or_400(db, request.recipe_id)

    if request.item_id:
        if request.item_type == "food":
            return "food", _get_food_or_400(db, request.item_id)
        return "recipe", _get_recipe_or_400(db, request.item_id)

    query = request.query or ""
    search_item_types = [request.item_type] if request.item_type else ["food", "recipe"]
    candidates, _ = _search_candidates(
        db=db,
        query=query,
        limit=5,
        threshold=70,
        item_types=search_item_types
    )

    if not candidates:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item not found: {query}"
        )

    best = candidates[0]
    if best["item_type"] == "food":
        return "food", _get_food_or_400(db, best["item"]["food_id"])
    return "recipe", _get_recipe_or_400(db, best["item"]["recipe_id"])


@router.post(
    "/search",
    response_model=NutritionSearchResponse,
    response_model_exclude_none=True,
    summary="Search foods and recipes in one nutrition endpoint",
    description="Unified fuzzy search across raw foods and prepared recipes."
)
async def search_food(
    request: NutritionSearchRequest,
    db: Session = Depends(get_db)
):
    """
    Unified nutrition search across both raw foods and prepared recipes.

    Canonical request field:
    - `query`

    Compatibility:
    - Still accepts legacy `food_name` and normalizes it into `query`

    Useful filters:
    - `item_types=["food"]` to search only raw ingredients
    - `item_types=["recipe"]` to search only prepared dishes
    - `return_top_k=true` to let the UI present multiple candidates
    """
    start_time = time()
    query = request.query or ""
    candidates, total_matches = _search_candidates(
        db=db,
        query=query,
        limit=request.limit,
        threshold=request.threshold,
        item_types=request.item_types
    )
    search_time_ms = int((time() - start_time) * 1000)

    if request.return_top_k:
        return {
            "matched": bool(candidates),
            "query": query,
            "candidates": candidates[:request.limit],
            "search_time_ms": search_time_ms,
            "total_matches": total_matches
        }

    if not candidates:
        searched_scope = "/".join(request.item_types)
        return {
            "matched": False,
            "message": f"Không tìm thấy kết quả phù hợp cho '{query}' trong {searched_scope}",
            "search_time_ms": search_time_ms
        }

    best = candidates[0]
    response = {
        "matched": True,
        "query": query,
        "item_type": best["item_type"],
        "item_id": best["item_id"],
        "item_name": best["item_name"],
        "item": best["item"],
        "similarity_score": best["similarity_score"],
        "matched_name": best["matched_name"],
        "search_time_ms": search_time_ms
    }
    response[best["item_type"]] = best["item"]
    return response


@router.post(
    "/calculate-nutrition",
    response_model=CalculateNutritionResponse,
    response_model_exclude_none=True,
    summary="Calculate macros for a chosen food or recipe portion",
    description="Accepts food_id, recipe_id, item_id + item_type, or query."
)
async def calculate_nutrition(
    request: CalculateNutritionRequest,
    db: Session = Depends(get_db)
):
    """
    Calculate calories/macros for a requested portion size.

    Supported identification modes:
    - `food_id`
    - `recipe_id`
    - `item_id + item_type`
    - `query` (fuzzy search fallback)

    Canonical response fields:
    - `item_type`
    - `item_id`
    - `item_name`

    Compatibility:
    - `food_name` is still returned so older clients do not break
    """
    item_type, item = _resolve_item_from_request(db, request)

    if item_type == "food":
        food = item
        return {
            "item_type": "food",
            "item_id": str(food.food_id),
            "food_id": str(food.food_id),
            "item_name": food.name_vi,
            "query": request.query,
            "food_name": food.name_vi,
            "portion_grams": request.portion_grams,
            "nutrition": _calculate_food_portion_nutrition(food, request.portion_grams)
        }

    recipe = item
    reference_portion_grams, reference_portion_label = _get_recipe_reference_portion(db, recipe.recipe_id)
    return {
        "item_type": "recipe",
        "item_id": str(recipe.recipe_id),
        "recipe_id": str(recipe.recipe_id),
        "item_name": recipe.name_vi,
        "query": request.query,
        "food_name": recipe.name_vi,
        "portion_grams": request.portion_grams,
        "reference_portion_grams": reference_portion_grams,
        "reference_portion_label": reference_portion_label,
        "nutrition": _calculate_recipe_portion_nutrition(
            recipe,
            request.portion_grams,
            reference_portion_grams
        )
    }


@router.get("/health")
async def nutrition_health_check(db: Session = Depends(get_db)):
    food_count = db.query(Food).filter(
        Food.is_deleted == False
    ).count()
    recipe_count = db.query(Recipe).filter(
        Recipe.is_deleted == False,
        Recipe.is_public == True
    ).count()

    return {
        "status": "healthy",
        "message": "Backend nutrition search ready",
        "database_connected": True,
        "foods_count": food_count,
        "recipes_count": recipe_count
    }


@router.get("/stats")
async def get_database_stats(db: Session = Depends(get_db)):
    total_foods = db.query(Food).filter(Food.is_deleted == False).count()
    verified_foods = db.query(Food).filter(
        Food.is_deleted == False,
        Food.is_verified == True
    ).count()
    total_recipes = db.query(Recipe).filter(
        Recipe.is_deleted == False,
        Recipe.is_public == True
    ).count()
    verified_recipes = db.query(Recipe).filter(
        Recipe.is_deleted == False,
        Recipe.is_public == True,
        Recipe.is_verified == True
    ).count()
    by_category = db.query(
        Food.category,
        func.count(Food.food_id).label("count")
    ).filter(
        Food.is_deleted == False
    ).group_by(Food.category).all()

    return {
        "total_foods": total_foods,
        "verified_foods": verified_foods,
        "unverified_foods": total_foods - verified_foods,
        "total_recipes": total_recipes,
        "verified_recipes": verified_recipes,
        "unverified_recipes": total_recipes - verified_recipes,
        "by_category": [
            {"category": category, "count": count}
            for category, count in by_category
        ]
    }
