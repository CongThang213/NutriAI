"""
Ingredient Matcher Schemas

Pydantic models for single and batch ingredient matching requests and responses.
"""

from typing import List, Optional
from pydantic import BaseModel, Field, model_validator


class NutritionPer100g(BaseModel):
    """Nutritional snapshot per 100g for matched food candidates"""
    calories: float = Field(..., description="Calories per 100g (kcal)")
    protein_g: float = Field(..., description="Protein in grams per 100g")
    carbs_g: float = Field(..., description="Carbohydrates in grams per 100g")
    fat_g: float = Field(..., description="Fat in grams per 100g")


class IngredientCandidate(BaseModel):
    """A canonical Food candidate matched from the verified database"""
    food_id: str = Field(..., description="Canonical UUID of the matched Food record")
    name_vi: str = Field(..., description="Vietnamese name of the food")
    name_en: Optional[str] = Field(None, description="English name of the food if available")
    category: str = Field(..., description="Food category (protein, vegetable, fruit, etc.)")
    similarity_score: float = Field(..., description="Numeric matching score (0.0 - 100.0)")
    matched_name: str = Field(..., description="Specific candidate name that produced the match")
    confidence: str = Field(..., description="Deterministic confidence tier: EXACT, HIGH, MEDIUM, LOW")
    nutrition_per_100g: NutritionPer100g = Field(..., description="Nutritional profile per 100g")


class IngredientMatchItemResult(BaseModel):
    """Result of matching a single ingredient string"""
    raw_text: str = Field(..., description="Original raw ingredient text as submitted")
    cleaned_text: str = Field(..., description="Cleaned, normalized ingredient name after stripping prefixes/descriptors")
    matched: bool = Field(..., description="True if an acceptable candidate met the acceptance threshold")
    confidence: str = Field(..., description="Deterministic confidence level: EXACT, HIGH, MEDIUM, LOW, NONE")
    best_match: Optional[IngredientCandidate] = Field(None, description="Top ranked candidate if matched, else null")
    candidates: List[IngredientCandidate] = Field(default_factory=list, description="Ranked list of top K candidates")


class IngredientMatchRequest(BaseModel):
    """
    Request model for ingredient matching.
    Must supply EXACTLY ONE of `query` (single mode) or `ingredients` (batch mode).
    """
    query: Optional[str] = Field(
        None,
        description="Single raw ingredient string (e.g. '200g thịt lợn nạc, thái lát')"
    )
    ingredients: Optional[List[str]] = Field(
        None,
        description="List of raw ingredient strings for batch matching (1-50 items)"
    )
    limit: int = Field(
        default=3,
        ge=1,
        le=10,
        description="Maximum candidates to return per ingredient (1-10, default 3)"
    )
    threshold: Optional[int] = Field(
        default=None,
        ge=0,
        le=100,
        description="Optional custom similarity threshold override (0-100)"
    )

    @model_validator(mode="after")
    def validate_single_or_batch(self) -> "IngredientMatchRequest":
        has_query = bool(self.query and self.query.strip())
        has_ingredients = self.ingredients is not None

        if has_query and has_ingredients:
            raise ValueError("Provide either 'query' for single matching OR 'ingredients' for batch matching, not both.")

        if not has_query and not has_ingredients:
            raise ValueError("Must provide either 'query' (string) or 'ingredients' (list of strings).")

        if has_query:
            trimmed_query = self.query.strip()
            if not trimmed_query:
                raise ValueError("The 'query' string cannot be empty or whitespace-only.")
            if len(trimmed_query) > 255:
                raise ValueError("The 'query' string exceeds maximum allowed length of 255 characters.")
            self.query = trimmed_query

        if has_ingredients:
            if len(self.ingredients) == 0:
                raise ValueError("The 'ingredients' list must contain at least 1 item.")
            if len(self.ingredients) > 50:
                raise ValueError("The 'ingredients' list exceeds maximum batch size of 50 items.")

            cleaned_list: List[str] = []
            for idx, item in enumerate(self.ingredients):
                if not isinstance(item, str) or not item.strip():
                    raise ValueError(f"Ingredient item at index {idx} cannot be empty or whitespace-only.")
                trimmed = item.strip()
                if len(trimmed) > 255:
                    raise ValueError(f"Ingredient item at index {idx} exceeds maximum allowed length of 255 characters.")
                cleaned_list.append(trimmed)
            self.ingredients = cleaned_list

        return self

    model_config = {
        "json_schema_extra": {
            "example": {
                "ingredients": [
                    "200g thịt lợn nạc, thái lát mỏng",
                    "1/2 củ hành tây băm nhỏ",
                    "2 nhánh hành lá, cắt khúc"
                ],
                "limit": 3,
                "threshold": 65
            }
        }
    }


class IngredientMatchResponse(BaseModel):
    """Response containing matched ingredient results and metadata"""
    total_items: int = Field(..., description="Total number of ingredient strings processed")
    matched_count: int = Field(..., description="Number of items successfully matched with an acceptable candidate")
    execution_time_ms: int = Field(..., description="Time taken to process matching in milliseconds")
    results: List[IngredientMatchItemResult] = Field(..., description="Matching results for each input ingredient")
