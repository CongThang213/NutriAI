"""Schemas for backend nutrition search endpoints."""

from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field, model_validator


VALID_ITEM_TYPES = {"food", "recipe"}


class PortionNutritionResponse(BaseModel):
    calories: float = Field(..., description="Calories for the requested portion")
    protein_g: float = Field(..., description="Protein grams for the requested portion")
    carbs_g: float = Field(..., description="Carbs grams for the requested portion")
    fat_g: float = Field(..., description="Fat grams for the requested portion")


class NutritionSearchCandidateResponse(BaseModel):
    item_type: Literal["food", "recipe"]
    item_id: str
    item_name: str
    item: Dict[str, Any]
    similarity_score: float
    matched_name: str
    food: Optional[Dict[str, Any]] = None
    recipe: Optional[Dict[str, Any]] = None


class NutritionSearchResponse(BaseModel):
    matched: bool
    query: Optional[str] = None
    message: Optional[str] = None
    item_type: Optional[Literal["food", "recipe"]] = None
    item_id: Optional[str] = None
    item_name: Optional[str] = None
    item: Optional[Dict[str, Any]] = None
    similarity_score: Optional[float] = None
    matched_name: Optional[str] = None
    search_time_ms: int
    total_matches: Optional[int] = None
    candidates: Optional[List[NutritionSearchCandidateResponse]] = None
    food: Optional[Dict[str, Any]] = None
    recipe: Optional[Dict[str, Any]] = None


class CalculateNutritionResponse(BaseModel):
    item_type: Literal["food", "recipe"]
    item_id: str
    item_name: str
    query: Optional[str] = None
    food_name: str
    portion_grams: float
    nutrition: PortionNutritionResponse
    food_id: Optional[str] = None
    recipe_id: Optional[str] = None
    reference_portion_grams: Optional[float] = None
    reference_portion_label: Optional[str] = None


class NutritionSearchRequest(BaseModel):
    query: Optional[str] = Field(
        None,
        min_length=1,
        max_length=200,
        description="Search query for food/recipe, e.g. 'pho bo' or 'Phở bò'"
    )
    food_name: Optional[str] = Field(
        None,
        min_length=1,
        max_length=200,
        description="Legacy alias for query"
    )
    return_top_k: bool = Field(
        False,
        description="False = best match, True = return top candidates"
    )
    limit: int = Field(
        3,
        ge=1,
        le=10,
        description="Number of candidates to return when return_top_k=true"
    )
    threshold: Optional[int] = Field(
        None,
        ge=0,
        le=100,
        description="Optional override for the fuzzy matching threshold"
    )
    item_types: List[str] = Field(
        default_factory=lambda: ["food", "recipe"],
        description="Catalogs to search: food, recipe, or both"
    )

    @model_validator(mode="after")
    def validate_item_types(self) -> "NutritionSearchRequest":
        resolved_query = (self.query or self.food_name or "").strip()
        if not resolved_query:
            raise ValueError("Must provide query (or legacy food_name)")

        self.query = resolved_query
        self.food_name = resolved_query

        normalized: List[str] = []
        seen = set()

        for item_type in self.item_types or ["food", "recipe"]:
            normalized_type = (item_type or "").strip().lower()
            if normalized_type not in VALID_ITEM_TYPES:
                raise ValueError("item_types must contain only 'food' and/or 'recipe'")
            if normalized_type not in seen:
                seen.add(normalized_type)
                normalized.append(normalized_type)

        self.item_types = normalized or ["food", "recipe"]
        return self

    model_config = {
        "json_schema_extra": {
            "example": {
                "query": "com tam",
                "return_top_k": True,
                "limit": 5,
                "item_types": ["food", "recipe"]
            }
        }
    }


class CalculateNutritionRequest(BaseModel):
    item_id: Optional[str] = Field(None, description="Generic UUID for either a food or recipe")
    item_type: Optional[str] = Field(None, description="Item type for item_id: 'food' or 'recipe'")
    food_id: Optional[str] = Field(None, description="Food UUID")
    recipe_id: Optional[str] = Field(None, description="Recipe UUID")
    query: Optional[str] = Field(None, description="Food or recipe name to fuzzy search")
    food_name: Optional[str] = Field(None, description="Legacy alias for query")
    portion_grams: float = Field(..., gt=0, description="Portion size in grams")

    @model_validator(mode="after")
    def validate_identifier(self) -> "CalculateNutritionRequest":
        if self.item_type:
            self.item_type = self.item_type.strip().lower()
            if self.item_type not in VALID_ITEM_TYPES:
                raise ValueError("item_type must be either 'food' or 'recipe'")

        if self.item_id and not self.item_type:
            raise ValueError("Must provide item_type together with item_id")

        resolved_query = (self.query or self.food_name or "").strip()
        if resolved_query:
            self.query = resolved_query
            self.food_name = resolved_query

        if not any([self.item_id, self.food_id, self.recipe_id, self.query]):
            raise ValueError(
                "Must provide one of: item_id + item_type, food_id, recipe_id, or query"
            )
        return self

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "recipe_id": "d43ae54e-e59b-4fb7-b8e1-eb5d408f5b11",
                    "portion_grams": 350
                },
                {
                    "food_id": "7b26892b-dab9-4bb9-9b9e-22d087a6d145",
                    "portion_grams": 180
                },
                {
                    "query": "pho bo",
                    "portion_grams": 450
                }
            ]
        }
    }
