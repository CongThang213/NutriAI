"""
Ingredient Matcher Routes

Endpoints for normalizing and matching raw ingredient text to canonical Food records.
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.ingredient import IngredientMatchRequest, IngredientMatchResponse
from app.services.ingredient_matcher_service import IngredientMatcherService
from app.utils.dependencies import get_current_active_user


router = APIRouter(
    prefix="/ingredients",
    tags=["Ingredient Matcher"]
)


@router.post(
    "/match",
    response_model=IngredientMatchResponse,
    status_code=status.HTTP_200_OK,
    summary="Match raw ingredient names to canonical Food records",
    description=(
        "Converts raw ingredient strings into ranked verified Food candidates with "
        "regional Vietnamese synonym mapping, preparation descriptor cleaning, "
        "and deterministic confidence tiers (EXACT, HIGH, MEDIUM, LOW, NONE)."
    )
)
def match_ingredients(
    request: IngredientMatchRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Match raw ingredient text to canonical Food records.
    Supports either single mode (`query`) or batch mode (`ingredients`).
    """
    matcher_service = IngredientMatcherService(db)

    # Determine input list based on single vs batch request
    items_to_match = (
        [request.query]
        if request.query is not None
        else request.ingredients
    )

    return matcher_service.match_many(
        raw_texts=items_to_match,
        limit=request.limit,
        threshold=request.threshold
    )
