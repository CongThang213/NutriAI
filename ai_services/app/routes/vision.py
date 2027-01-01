"""
Vision API Routes - NutriAI Food Recognition
Endpoint: POST /vision/analyze
"""

from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException, Header, status
from pydantic import BaseModel, Field
from typing import Any, Dict, List, Literal, Optional
from pathlib import Path
from datetime import date, time
import tempfile
import logging
import os
import httpx

from app.config import settings
from app.services.vision_service import vision_service
from app.utils.image_processing import image_processor
from app.utils.rate_limit import make_user_rate_limiter

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/vision", tags=["Vision Analysis"])
require_vision_user = make_user_rate_limiter("vision", limit=10)


def _build_backend_base() -> str:
    base = settings.BACKEND_API_URL.rstrip("/")
    if base.endswith("/api/v1"):
        return base[: -len("/api/v1")]
    return base


class VisionDatabaseMatchResponse(BaseModel):
    item_type: Literal["food", "recipe"]
    item_id: str
    name_vi: str
    name_en: Optional[str] = None
    category: Optional[str] = None
    calories_per_serving: Optional[float] = None
    protein_per_serving: Optional[float] = None
    carbs_per_serving: Optional[float] = None
    fat_per_serving: Optional[float] = None
    calories_per_100g: Optional[float] = None
    protein_per_100g: Optional[float] = None
    carbs_per_100g: Optional[float] = None
    fat_per_100g: Optional[float] = None
    match_score: Optional[float] = None
    matched_name: Optional[str] = None


class VisionPortionPresetResponse(BaseModel):
    preset_id: str
    size_label: str
    display_name_vi: Optional[str] = None
    display_name_en: Optional[str] = None
    unit_type: Optional[str] = None
    unit_display_vi: Optional[str] = None
    unit_display_en: Optional[str] = None
    grams: float
    is_default: bool
    sort_order: int
    item_type: Literal["food", "recipe"]
    food_id: Optional[str] = None
    food_name: Optional[str] = None
    recipe_id: Optional[str] = None
    recipe_name: Optional[str] = None


class VisionAnalyzeResponse(BaseModel):
    is_food: bool = Field(..., description="Whether the uploaded image is recognized as food")
    food_name: str = Field("", description="Canonicalized food or dish name")
    food_type: Literal["recipe", "ingredient"] = Field("recipe", description="recipe for cooked dishes, ingredient for raw foods")
    components: List[str] = Field(default_factory=list, description="Detected ingredients or dish components")
    description: str = Field("", description="Short natural-language description of the image result")
    confidence: float = Field(0.0, description="Confidence score from 0.0 to 1.0")
    database_match: Optional[VisionDatabaseMatchResponse] = Field(None, description="Best backend catalog match")
    alternatives: List[VisionDatabaseMatchResponse] = Field(default_factory=list, description="Other backend matches")
    portion_presets: List[VisionPortionPresetResponse] = Field(default_factory=list, description="Available portion presets from backend")
    processing_time_ms: int = Field(0, description="Total processing time in milliseconds")
    needs_retry: bool = Field(False, description="Whether the UI should suggest retaking the photo")
    retry_suggestions: List[str] = Field(default_factory=list, description="Tips to improve the next capture")
    from_cache: bool = Field(False, description="Whether the result came from Redis cache")
    recovery_mode: Optional[Literal["partial", "minimal", "plaintext"]] = Field(
        None,
        description="Recovery strategy used when model output was malformed"
    )
    result_quality: Optional[Literal["high", "medium", "low", "retry_needed", "failed"]] = Field(
        None,
        description="Simple quality label for frontend UX"
    )
    inferred_from_user_hint: Optional[bool] = Field(None, description="True when the system had to lean on user_hint to recover")
    error: Optional[str] = Field(None, description="Internal-facing error summary for degraded responses")

    model_config = {
        "json_schema_extra": {
            "example": {
                "is_food": True,
                "food_name": "Cơm tấm",
                "food_type": "recipe",
                "components": ["cơm tấm", "sườn nướng", "bì", "chả trứng", "mỡ hành"],
                "description": "Đĩa cơm tấm với sườn nướng và đồ ăn kèm.",
                "confidence": 0.94,
                "database_match": {
                    "item_type": "recipe",
                    "item_id": "d43ae54e-e59b-4fb7-b8e1-eb5d408f5b11",
                    "name_vi": "Cơm tấm",
                    "category": "Main dish",
                    "calories_per_serving": 931.1,
                    "protein_per_serving": 50.71,
                    "carbs_per_serving": 73.48,
                    "fat_per_serving": 46.88,
                    "match_score": 1.0,
                    "matched_name": "Cơm tấm"
                },
                "alternatives": [],
                "portion_presets": [
                    {
                        "preset_id": "uuid",
                        "size_label": "medium",
                        "display_name_vi": "Dĩa vừa",
                        "grams": 400,
                        "is_default": True,
                        "sort_order": 2,
                        "item_type": "recipe",
                        "recipe_id": "d43ae54e-e59b-4fb7-b8e1-eb5d408f5b11",
                        "recipe_name": "Cơm tấm"
                    }
                ],
                "processing_time_ms": 1874,
                "needs_retry": False,
                "retry_suggestions": [],
                "from_cache": False
            }
        }
    }


class VisionPortionNutritionRequest(BaseModel):
    vision_context: Dict[str, Any] = Field(..., description="Raw result from /vision/analyze")
    preset_id: Optional[str] = Field(None, description="Selected portion preset ID from vision_context")
    portion_grams: Optional[float] = Field(None, gt=0, description="Manual grams-per-portion override")
    quantity: float = Field(1.0, gt=0, description="How many selected portions to calculate")

    model_config = {
        "json_schema_extra": {
            "example": {
                "vision_context": {
                    "is_food": True,
                    "food_name": "Cơm tấm",
                    "database_match": {
                        "item_type": "recipe",
                        "item_id": "d43ae54e-e59b-4fb7-b8e1-eb5d408f5b11",
                        "name_vi": "Cơm tấm"
                    },
                    "portion_presets": [
                        {
                            "preset_id": "preset-medium",
                            "display_name_vi": "Dĩa vừa",
                            "grams": 400,
                            "is_default": True,
                            "item_type": "recipe"
                        }
                    ]
                },
                "preset_id": "preset-medium",
                "quantity": 1
            }
        }
    }


class VisionPortionNutritionResponse(BaseModel):
    item_type: Literal["food", "recipe"]
    item_id: str
    item_name: str
    quantity: float
    selected_portion_grams: float
    total_portion_grams: float
    selected_portion_label: Optional[str] = None
    selected_preset_id: Optional[str] = None
    nutrition: Dict[str, Any]
    reference_portion_grams: Optional[float] = None
    reference_portion_label: Optional[str] = None


class VisionLogMealRequest(VisionPortionNutritionRequest):
    meal_type: Literal["breakfast", "lunch", "dinner", "snack"]
    meal_date: date
    meal_time: Optional[time] = None
    notes: Optional[str] = None
    image_url: Optional[str] = None

    model_config = {
        "json_schema_extra": {
            "example": {
                "vision_context": {
                    "is_food": True,
                    "food_name": "Cơm tấm",
                    "database_match": {
                        "item_type": "recipe",
                        "item_id": "d43ae54e-e59b-4fb7-b8e1-eb5d408f5b11",
                        "name_vi": "Cơm tấm"
                    },
                    "portion_presets": [
                        {
                            "preset_id": "preset-medium",
                            "display_name_vi": "Dĩa vừa",
                            "grams": 400,
                            "is_default": True,
                            "item_type": "recipe"
                        }
                    ],
                    "confidence": 0.94
                },
                "preset_id": "preset-medium",
                "quantity": 1,
                "meal_type": "lunch",
                "meal_date": "2026-03-24",
                "meal_time": "12:15:00",
                "notes": "Log từ luồng Vision"
            }
        }
    }


class VisionMealLogResponse(BaseModel):
    logged_entry: Dict[str, Any]
    daily_summary: Dict[str, Any]
    item_type: Literal["food", "recipe"]
    item_id: str
    item_name: str
    quantity: float
    selected_portion_grams: float
    total_portion_grams: float
    selected_portion_label: Optional[str] = None
    selected_preset_id: Optional[str] = None


async def _backend_request(
    method: str,
    path: str,
    *,
    json_payload: Optional[dict] = None,
    authorization: Optional[str] = None
) -> dict:
    headers = {}
    if authorization:
        headers["Authorization"] = authorization

    url = f"{_build_backend_base()}{path}"

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.request(method, url, json=json_payload, headers=headers)
    except Exception as exc:
        logger.error("❌ Vision backend orchestration failed: %s", exc, exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Backend service unavailable for vision flow"
        ) from exc

    if response.status_code >= 400:
        try:
            detail = response.json().get("detail", response.text)
        except Exception:
            detail = response.text
        raise HTTPException(status_code=response.status_code, detail=detail)

    return response.json()


def _require_database_match(vision_context: Dict[str, Any]) -> Dict[str, Any]:
    if not vision_context.get("is_food"):
        raise HTTPException(status_code=400, detail="vision_context does not describe a food item")

    if vision_context.get("needs_retry"):
        raise HTTPException(status_code=400, detail="vision_context is marked needs_retry=true")

    match = vision_context.get("database_match") or {}
    if not match.get("item_id") or not match.get("item_type"):
        raise HTTPException(
            status_code=400,
            detail="vision_context does not have a usable database_match yet"
        )

    return match


def _resolve_selected_portion(
    vision_context: Dict[str, Any],
    *,
    preset_id: Optional[str],
    portion_grams: Optional[float],
    quantity: float,
    item_type: str
) -> Dict[str, Any]:
    presets = vision_context.get("portion_presets") or []
    selected_preset = None

    if preset_id:
        selected_preset = next(
            (preset for preset in presets if str(preset.get("preset_id")) == str(preset_id)),
            None
        )
        if selected_preset is None:
            raise HTTPException(status_code=400, detail="Selected preset_id not found in vision_context.portion_presets")

    if selected_preset is None and portion_grams is None:
        selected_preset = next((preset for preset in presets if preset.get("is_default")), None)
        if selected_preset is None and presets:
            selected_preset = presets[0]

    if selected_preset is not None:
        base_portion_grams = float(selected_preset["grams"])
        selected_label = selected_preset.get("display_name_vi") or selected_preset.get("size_label")
        selected_preset_id = str(selected_preset.get("preset_id"))
    elif portion_grams is not None:
        base_portion_grams = float(portion_grams)
        selected_label = "Khẩu phần tuỳ chỉnh"
        selected_preset_id = None
    else:
        base_portion_grams = 400.0 if item_type == "recipe" else 100.0
        selected_label = "Khẩu phần mặc định"
        selected_preset_id = None

    total_portion_grams = round(base_portion_grams * float(quantity), 2)

    return {
        "selected_preset": selected_preset,
        "selected_preset_id": selected_preset_id,
        "selected_portion_label": selected_label,
        "selected_portion_grams": round(base_portion_grams, 2),
        "total_portion_grams": total_portion_grams,
    }


@router.post(
    "/analyze",
    response_model=VisionAnalyzeResponse,
    response_model_exclude_none=True,
    summary="Analyze a food photo and enrich it with backend matches"
)
async def analyze_food_image(
    image: UploadFile = File(..., description="Ảnh món ăn (JPG/PNG/WEBP, max 10MB)"),
    user_hint: Optional[str] = Form(None, description="Gợi ý tên món (optional)"),
    _user_id: str = Depends(require_vision_user),
):
    """
    **Phân tích ảnh món ăn bằng Gemini Vision AI + Backend Integration**
    
    ### Workflow (Updated with Portion Presets):
    1. User upload ảnh món ăn
    2. Backend validate & compress ảnh
    3. Gọi Gemini Vision API để nhận diện món ăn
    4. Tìm món ăn trong backend database (recipes/foods)
    5. Lấy portion presets từ database
    6. Trả về kết quả + danh sách portion sizes để user chọn
    
    ### Request:
    - **image**: File ảnh (multipart/form-data)
    - **user_hint**: (Optional) Gợi ý tên món để tăng độ chính xác
    
    ### Response:
    ```json
    {
      "is_food": true,
      "food_name": "Ức gà nướng hương thảo",
      "food_type": "recipe",
      "components": ["ức gà", "hương thảo", "tỏi", "dầu ô liu"],
      "description": "Món gà nướng với hương thảo thơm",
      "confidence": 0.85,
      "processing_time_ms": 1234,
      "database_match": {
        "item_type": "recipe",
        "item_id": "uuid",
        "name_vi": "Ức gà nướng hương thảo",
        "calories_per_serving": 280
      },
      "alternatives": [
        {
          "item_type": "recipe",
          "item_id": "uuid-2",
          "name_vi": "Ức gà nướng tiêu",
          "calories_per_serving": 260,
          "match_score": 0.78
        },
        {
          "item_type": "recipe",
          "item_id": "uuid-3",
          "name_vi": "Gà nướng mật ong",
          "calories_per_serving": 320,
          "match_score": 0.65
        }
      ],
      "portion_presets": [
        {
          "preset_id": "uuid",
          "size_label": "small",
          "display_name_vi": "Phần nhỏ",
          "grams": 250,
          "is_default": false
        },
        {
          "preset_id": "uuid",
          "size_label": "medium",
          "display_name_vi": "Phần vừa",
          "grams": 350,
          "is_default": true
        },
        {
          "preset_id": "uuid",
          "size_label": "large",
          "display_name_vi": "Phần lớn",
          "grams": 500,
          "is_default": false
        }
      ],
      "needs_retry": false,
      "retry_suggestions": [],
      "from_cache": false
    }
    ```
    
    ### Error Codes:
    - **400**: Invalid image format hoặc file quá lớn
    - **422**: Không thể xử lý ảnh
    - **429**: Rate limit (quá nhiều requests)
    - **503**: Gemini API không khả dụng
    """
    
    temp_original_path = None
    temp_compressed_path = None
    
    try:
        # === BƯỚC 1: Validate content type ===
        if not image.content_type or not image.content_type.startswith("image/"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File không phải ảnh hợp lệ"
            )
        
        logger.info(
            f"📤 Nhận request: filename={image.filename}, "
            f"content_type={image.content_type}, hint={user_hint}"
        )
        
        # === BƯỚC 2: Lưu file tạm (original) ===
        with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as temp_file:
            temp_original_path = Path(temp_file.name)
            content = await image.read()
            temp_file.write(content)
        
        logger.info(f"💾 Saved temp file: {temp_original_path}")
        
        # === BƯỚC 3: Validate ảnh ===
        is_valid, error_message = image_processor.validate_image(temp_original_path)
        
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error_message
            )
        
        # === BƯỚC 4: Compress ảnh ===
        with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as temp_file:
            temp_compressed_path = Path(temp_file.name)
        
        compression_metadata = image_processor.compress_image(
            input_path=temp_original_path,
            output_path=temp_compressed_path
        )
        
        logger.info(
            f"🗜️  Compressed: {compression_metadata['original_size_kb']}KB → "
            f"{compression_metadata['compressed_size_kb']}KB"
        )
        
        # === BƯỚC 5: Gọi Gemini Vision Service ===
        result = await vision_service.analyze_food_image(
            image_path=temp_compressed_path,
            user_hint=user_hint
        )
        
        # === BƯỚC 6: Trả kết quả ===
        return result
        
    except HTTPException:
        # Re-raise HTTP exceptions (đã có status code & message)
        raise
        
    except ValueError as e:
        # Lỗi từ vision_service hoặc image_processor
        logger.error(f"❌ ValueError: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e)
        )
        
    except Exception as e:
        # Unexpected errors
        logger.error(f"❌ Unexpected error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )
        
    finally:
        # === CLEANUP: Xóa temp files ===
        if temp_original_path and temp_original_path.exists():
            try:
                os.unlink(temp_original_path)
                logger.debug(f"🗑️  Cleaned up: {temp_original_path}")
            except Exception as e:
                logger.warning(f"⚠️ Failed to delete temp file: {e}")
        
        if temp_compressed_path and temp_compressed_path.exists():
            try:
                os.unlink(temp_compressed_path)
                logger.debug(f"🗑️  Cleaned up: {temp_compressed_path}")
            except Exception as e:
                logger.warning(f"⚠️ Failed to delete temp file: {e}")


@router.post(
    "/calculate-nutrition",
    response_model=VisionPortionNutritionResponse,
    response_model_exclude_none=True,
    summary="Turn vision_context + chosen portion into structured nutrition"
)
async def calculate_vision_nutrition(
    request: VisionPortionNutritionRequest,
    _user_id: str = Depends(require_vision_user),
):
    """
    Phase-2 flow helper:
    1. Frontend calls `/vision/analyze`
    2. User chooses a portion preset or manual grams
    3. Frontend sends `vision_context` here
    4. API resolves the chosen portion and calls backend `/api/v1/nutrition/calculate-nutrition`
    """
    match = _require_database_match(request.vision_context)
    portion = _resolve_selected_portion(
        request.vision_context,
        preset_id=request.preset_id,
        portion_grams=request.portion_grams,
        quantity=request.quantity,
        item_type=match["item_type"]
    )

    nutrition_result = await _backend_request(
        "POST",
        "/api/v1/nutrition/calculate-nutrition",
        json_payload={
            "item_id": match["item_id"],
            "item_type": match["item_type"],
            "portion_grams": portion["total_portion_grams"]
        }
    )

    return {
        "item_type": nutrition_result["item_type"],
        "item_id": nutrition_result["item_id"],
        "item_name": nutrition_result["item_name"],
        "quantity": request.quantity,
        "selected_portion_grams": portion["selected_portion_grams"],
        "total_portion_grams": portion["total_portion_grams"],
        "selected_portion_label": portion["selected_portion_label"],
        "selected_preset_id": portion["selected_preset_id"],
        "nutrition": nutrition_result["nutrition"],
        "reference_portion_grams": nutrition_result.get("reference_portion_grams"),
        "reference_portion_label": nutrition_result.get("reference_portion_label"),
    }


@router.post(
    "/log-meal",
    response_model=VisionMealLogResponse,
    response_model_exclude_none=True,
    summary="Log a meal directly from vision_context and return the same-day summary"
)
async def log_vision_meal(
    request: VisionLogMealRequest,
    authorization: Optional[str] = Header(None)
):
    """
    Phase-2 end-to-end flow:
    1. Analyze image with `/vision/analyze`
    2. Pick a portion
    3. Send the same `vision_context` here with meal metadata
    4. The AI service logs a backend food/recipe snapshot and fetches the updated daily summary
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Missing or invalid Authorization header. Provide 'Bearer <token>'"
        )

    match = _require_database_match(request.vision_context)
    portion = _resolve_selected_portion(
        request.vision_context,
        preset_id=request.preset_id,
        portion_grams=request.portion_grams,
        quantity=request.quantity,
        item_type=match["item_type"]
    )

    log_payload = {
        "item_id": match["item_id"],
        "item_type": match["item_type"],
        "portion_preset_id": portion["selected_preset_id"],
        "portion_grams": portion["selected_portion_grams"],
        "quantity": request.quantity,
        "meal_type": request.meal_type,
        "meal_date": request.meal_date.isoformat(),
        "was_ai_recognized": True,
        "ai_confidence": request.vision_context.get("confidence"),
    }

    if request.meal_time:
        log_payload["meal_time"] = request.meal_time.isoformat()
    if request.notes:
        log_payload["notes"] = request.notes
    if request.image_url:
        log_payload["image_url"] = request.image_url

    logged_entry = await _backend_request(
        "POST",
        "/api/v1/food-logs/",
        json_payload=log_payload,
        authorization=authorization
    )

    daily_summary = await _backend_request(
        "GET",
        f"/api/v1/food-logs/summary?meal_date={request.meal_date.isoformat()}",
        authorization=authorization
    )

    return {
        "logged_entry": logged_entry,
        "daily_summary": daily_summary,
        "item_type": match["item_type"],
        "item_id": match["item_id"],
        "item_name": match.get("name_vi") or request.vision_context.get("food_name", ""),
        "quantity": request.quantity,
        "selected_portion_grams": portion["selected_portion_grams"],
        "total_portion_grams": portion["total_portion_grams"],
        "selected_portion_label": portion["selected_portion_label"],
        "selected_preset_id": portion["selected_preset_id"],
    }


@router.get("/health")
async def vision_health_check():
    """
    Health check cho Vision module
    
    Kiểm tra:
    - Gemini API key configured
    - Service sẵn sàng
    """
    from app.config import settings
    
    if not settings.validate_api_key():
        return {
            "status": "unhealthy",
            "message": "GOOGLE_API_KEY not configured",
            "vision_enabled": False
        }
    
    return {
        "status": "healthy",
        "message": "Vision service ready",
        "vision_enabled": True,
        "model": settings.GEMINI_MODEL
    }
