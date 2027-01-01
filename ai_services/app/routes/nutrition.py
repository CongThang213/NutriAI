"""
Nutrition API Routes - compatibility proxy to backend nutrition endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field, model_validator, ConfigDict
from typing import Any, Dict, List, Literal, Optional
import logging
import httpx

from app.config import settings
from app.utils.rate_limit import make_ip_rate_limiter

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/nutrition", tags=["Nutrition Proxy"])
limit_nutrition_by_ip = make_ip_rate_limiter("nutrition", limit=60)


def _build_backend_base() -> str:
    base = settings.BACKEND_API_URL.rstrip("/")
    if base.endswith("/api/v1"):
        return base[: -len("/api/v1")]
    return base


async def _proxy_backend_request(method: str, path: str, payload: Optional[dict] = None):
    url = f"{_build_backend_base()}{path}"
    payload = payload or None
    if payload and payload.get("query"):
        payload.pop("food_name", None)

    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            response = await client.request(method, url, json=payload)
    except Exception as exc:
        logger.error(f"❌ Backend nutrition proxy failed: {exc}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Backend nutrition service unavailable"
        ) from exc

    if response.status_code >= 400:
        try:
            detail = response.json().get("detail", response.text)
        except Exception:
            detail = response.text

        raise HTTPException(status_code=response.status_code, detail=detail)

    return response.json()


# === REQUEST/RESPONSE SCHEMAS ===

class PortionNutritionResponse(BaseModel):
    calories: float
    protein_g: float
    carbs_g: float
    fat_g: float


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
    """Request schema cho nutrition search"""
    
    query: Optional[str] = Field(
        None,
        min_length=1,
        max_length=200,
        description="Chuỗi tìm kiếm food/recipe (VD: 'pho bo', 'Phở bò', 'beef pho')"
    )
    food_name: Optional[str] = Field(
        None,
        min_length=1,
        max_length=200,
        description="Legacy alias for query"
    )
    return_top_k: bool = Field(
        False,
        description="False = best match, True = top 3 candidates"
    )
    limit: Optional[int] = Field(
        3,
        ge=1,
        le=10,
        description="Số lượng kết quả trả về (alias cho top_k, mặc định 3)"
    )
    threshold: Optional[int] = Field(
        None,  # None = use dynamic threshold based on query length
        ge=0,
        le=100,
        description="Minimum similarity score (0-100). If not provided, uses dynamic threshold based on query length"
    )
    item_types: List[str] = Field(
        default_factory=lambda: ["food", "recipe"],
        description="Tìm trong food, recipe hoặc cả hai"
    )

    @model_validator(mode='after')
    def normalize_query(self) -> 'NutritionSearchRequest':
        resolved_query = (self.query or self.food_name or "").strip()
        if not resolved_query:
            raise ValueError("Must provide query (or legacy food_name)")
        self.query = resolved_query
        self.food_name = resolved_query
        return self
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "query": "pho bo",
                "return_top_k": False,
                "threshold": 80,
                "item_types": ["food", "recipe"],
            }
        }
    )


class CalculateNutritionRequest(BaseModel):
    """Request schema cho calculate nutrition (supports food hoặc recipe)"""
    
    item_id: Optional[str] = Field(None, description="UUID generic cho food hoặc recipe")
    item_type: Optional[str] = Field(None, description="food | recipe (required when using item_id)")
    food_id: Optional[str] = Field(None, description="UUID của món ăn")
    recipe_id: Optional[str] = Field(None, description="UUID của recipe")
    query: Optional[str] = Field(None, description="Tên food/recipe (alternative to id)")
    food_name: Optional[str] = Field(None, description="Legacy alias for query")
    portion_grams: float = Field(..., gt=0, description="Khối lượng (grams)")
    
    @model_validator(mode='after')
    def check_food_identifier(self) -> 'CalculateNutritionRequest':
        resolved_query = (self.query or self.food_name or "").strip()
        if resolved_query:
            self.query = resolved_query
            self.food_name = resolved_query

        if not any([self.item_id, self.food_id, self.recipe_id, self.query]):
            raise ValueError(
                "Must provide one of: item_id + item_type, food_id, recipe_id, or query"
            )
        if self.item_id and not self.item_type:
            raise ValueError("Must provide item_type when using item_id")
        return self
    
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "food_id": "123e4567-e89b-12d3-a456-426614174000",
                    "portion_grams": 500,
                },
                {
                    "query": "Cơm trắng",
                    "portion_grams": 200,
                },
                {
                    "recipe_id": "123e4567-e89b-12d3-a456-426614174111",
                    "portion_grams": 350,
                },
            ]
        }
    )


# === ENDPOINTS ===

@router.post(
    "/search",
    response_model=NutritionSearchResponse,
    response_model_exclude_none=True,
    summary="Proxy unified nutrition search to backend",
    dependencies=[Depends(limit_nutrition_by_ip)],
)
async def search_food(
    request: NutritionSearchRequest
):
    """
    **Proxy unified nutrition search to backend**
    
    ### Use Cases:
    1. **Best Match Mode** (`return_top_k=false`):
       - User upload ảnh → AI Vision nhận diện → "Phở bò"
       - Backend search database với fuzzy matching
       - Return food hoặc recipe khớp nhất
    
    2. **Top K Mode** (`return_top_k=true`):
       - User nhập tên món không chắc chắn
       - Return top 3 kết quả gần nhất
       - User chọn đúng món
    
    ### Matching Features (implemented in backend):
    - Xử lý Vietnamese diacritics ("pho" matches "Phở")
    - Word order independence ("Phở bò tái" matches "Bò tái phở")
    - Synonym expansion ("cha gio" matches "nem rán")
    - Partial matching ("Cơm tấm" matches "Cơm tấm sườn")
    
    ### Request:
    ```json
    {
       "query": "pho bo",
       "return_top_k": false,
       "threshold": 80,
       "item_types": ["food", "recipe"]
    }
    ```
    
    ### Response (Best Match):
    ```json
    {
      "matched": true,
      "query": "pho bo",
      "item_type": "recipe",
      "item_id": "uuid",
      "item_name": "Phở bò",
      "item": {
        "recipe_id": "uuid",
        "name_vi": "Phở bò",
        "name_en": "Beef Pho",
        "nutrition": {...}
      },
      "similarity_score": 95.2,
      "matched_name": "Phở bò / Beef Pho",
      "search_time_ms": 45
    }
    ```
    
    ### Response (Top K):
    ```json
    {
      "matched": true,
      "query": "pho bo",
      "candidates": [
        {
          "item_type": "recipe",
          "item_id": "uuid",
          "item_name": "Phở bò",
          "item": {...},
          "similarity_score": 95.2,
          "matched_name": "Phở bò"
        },
        {
          "item_type": "food",
          "item_id": "uuid-2",
          "item_name": "Bánh phở tươi",
          "item": {...},
          "similarity_score": 87.5,
          "matched_name": "Bánh phở tươi"
        }
      ],
      "search_time_ms": 52
    }
    ```
    
    ### Notes:
    - `query` is the canonical request field
    - Legacy `food_name` is still accepted for compatibility
    - Backend is the single source of truth for food/recipe matching
    """
    
    logger.info(
        f"➡️  Proxy nutrition search: '{request.query}' "
        f"(top_k={request.return_top_k}, threshold={request.threshold})"
    )
    return await _proxy_backend_request(
        "POST",
        "/api/v1/nutrition/search",
        payload=request.model_dump(exclude_none=True)
    )


@router.post(
    "/calculate-nutrition",
    response_model=CalculateNutritionResponse,
    response_model_exclude_none=True,
    summary="Proxy portion nutrition calculation to backend",
    dependencies=[Depends(limit_nutrition_by_ip)],
)
async def calculate_nutrition(
    request: CalculateNutritionRequest
):
    """
    **Proxy portion nutrition calculation to backend**
    
    ### Use Case:
    User đã chọn món ăn, giờ cần tính nutrition cho khẩu phần thực tế
    
    ### Request:
    ```json
    {
      "recipe_id": "123e4567-e89b-12d3-a456-426614174000",
      "portion_grams": 350
    }
    ```
    
    ### Response:
    ```json
    {
      "item_type": "recipe",
      "item_id": "uuid",
      "item_name": "Phở bò",
      "query": null,
      "item_name": "Phở bò",
      "food_name": "Phở bò",
      "portion_grams": 350,
      "nutrition": {
        "calories": 420,
        "protein_g": 28.5,
        "carbs_g": 52,
        "fat_g": 12
      }
    }
    ```
    
    Canonical response fields:
    - `item_type`
    - `item_id`
    - `item_name`

    Compatibility:
    - `food_name` is still returned because older clients may still read it
    """
    
    return await _proxy_backend_request(
        "POST",
        "/api/v1/nutrition/calculate-nutrition",
        payload=request.model_dump(exclude_none=True)
    )


@router.get("/health")
async def nutrition_health_check():
    """
    Health check cho Nutrition module
    
    Kiểm tra:
    - Database connection
    - Number of foods in database
    """
    return await _proxy_backend_request("GET", "/api/v1/nutrition/health")


@router.get("/stats")
async def get_database_stats():
    """
    Thống kê database
    
    Returns:
    - Số lượng foods theo category
    - Verified vs unverified
    """
    return await _proxy_backend_request("GET", "/api/v1/nutrition/stats")
