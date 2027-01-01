"""
Vision Service - Gemini 1.5 Flash Vision Integration
Business logic cho food recognition
"""

import google.generativeai as genai
from PIL import Image
import json
import logging
import time
import asyncio
import copy
import re
import httpx
import hashlib
import redis
import unicodedata
from typing import Dict, Any, Optional, List, Tuple
from pathlib import Path

from app.config import settings

logger = logging.getLogger(__name__)


VISION_RECIPE_ALIASES = {
    "Phở bò": [
        "pho bo",
        "pho bo tai",
        "pho bo chin",
        "beef pho",
    ],
    "Cơm tấm": [
        "com tam",
        "com tam suon",
        "com tam suon bi cha",
        "broken rice",
    ],
    "Bún bò Huế": [
        "bun bo hue",
        "bun bo huế",
        "hue beef noodle",
    ],
    "Bánh mì thịt nướng": [
        "banh mi thit nuong",
        "banh mi thit",
        "grilled pork banh mi",
    ],
    "Bún chả Hà Nội": [
        "bun cha",
        "bun cha ha noi",
        "hanoi bun cha",
    ],
    "Gỏi cuốn tôm thịt": [
        "goi cuon tom thit",
        "fresh spring roll",
        "fresh spring rolls",
    ],
    "Hủ tiếu Nam Vang": [
        "hu tieu nam vang",
        "nam vang hu tieu",
    ],
    "Bún riêu cua": [
        "bun rieu cua",
        "bun rieu",
        "crab noodle soup",
    ],
    "Cơm gà xối mỡ": [
        "com ga xoi mo",
        "crispy chicken rice",
        "com ga",
    ],
}

VISION_COMPONENT_CANONICAL_RULES = [
    {
        "canonical": "Phở bò",
        "triggers": ["pho"],
        "component_tokens": ["bo", "banh pho", "nuoc dung", "hanh"],
    },
    {
        "canonical": "Cơm tấm",
        "triggers": ["com tam"],
        "component_tokens": ["suon", "cha", "bi", "mo hanh"],
    },
    {
        "canonical": "Bún bò Huế",
        "triggers": ["bun bo", "bun bo hue"],
        "component_tokens": ["bo", "gio heo", "sa", "bun"],
    },
    {
        "canonical": "Bánh mì thịt nướng",
        "triggers": ["banh mi"],
        "component_tokens": ["thit", "pate", "dua leo", "do chua"],
    },
    {
        "canonical": "Bún chả Hà Nội",
        "triggers": ["bun cha"],
        "component_tokens": ["cha", "thit nuong", "bun", "rau"],
    },
    {
        "canonical": "Gỏi cuốn tôm thịt",
        "triggers": ["goi cuon", "cuon"],
        "component_tokens": ["tom", "thit", "bun", "rau"],
    },
    {
        "canonical": "Hủ tiếu Nam Vang",
        "triggers": ["hu tieu"],
        "component_tokens": ["tom", "thit bam", "trung cut", "cha lua"],
    },
    {
        "canonical": "Bún riêu cua",
        "triggers": ["bun rieu"],
        "component_tokens": ["cua", "ca chua", "dau hu", "bun"],
    },
    {
        "canonical": "Cơm gà xối mỡ",
        "triggers": ["com ga"],
        "component_tokens": ["ga", "com", "dua leo", "do chua"],
    },
]

RECOVERY_LABEL_REPAIRS = {
    "sal": "Salad",
    "sala": "Salad",
    "sald": "Salad",
}


class VisionService:
    @staticmethod
    def _normalize_name(name: str) -> str:
        normalized = unicodedata.normalize("NFD", name or "")
        stripped = "".join(
            char for char in normalized
            if unicodedata.category(char) != "Mn"
        )
        return stripped.replace("đ", "d").replace("Đ", "D").lower().strip()

    @staticmethod
    def _derive_result_quality(result: Dict[str, Any]) -> str:
        if not result.get("is_food"):
            return "failed"
        if result.get("needs_retry"):
            return "retry_needed"
        confidence = float(result.get("confidence") or 0.0)
        if confidence >= 0.85:
            return "high"
        if confidence >= 0.65:
            return "medium"
        return "low"
    """
    Service gọi Gemini Vision API để nhận diện món ăn

    Features:
    - Vietnamese food optimized
    - JSON response guaranteed
    - Error handling & retry logic
    - Confidence scoring
    """

    # Prompt template cho Gemini (tối ưu cho món Việt)
    # Updated: Không còn estimate portion nữa - user sẽ chọn từ presets
    FOOD_ANALYSIS_PROMPT = """Phân tích hình ảnh món ăn này (ưu tiên món Việt Nam):

BẮT BUỘC trả về ĐÚNG format JSON sau (KHÔNG thêm text, markdown):

{
  "is_food": true,
  "food_name": "Tên món ăn chính (VD: Phở bò, Cơm tấm sườn, Bánh mì thịt)",
  "food_type": "recipe hoặc ingredient",
  "components": ["nguyên liệu 1", "nguyên liệu 2", "nguyên liệu 3"],
  "description": "Mô tả ngắn gọn món ăn"
}

QUY TẮC:
1. Nếu KHÔNG phải món ăn → {"is_food": false}
2. Nếu có nhiều món → chọn món CHÍNH/LỚN NHẤT
3. Ưu tiên món Việt Nam: Phở, Bún, Cơm, Bánh mì, Chả giò, Gỏi cuốn...
4. Nếu món thuộc nhóm phổ biến sau thì ưu tiên gọi đúng tên món: Phở bò, Cơm tấm, Bún bò Huế, Bánh mì thịt nướng, Bún chả Hà Nội, Gỏi cuốn tôm thịt, Hủ tiếu Nam Vang, Bún riêu cua, Cơm gà xối mỡ
5. **food_type**:
   - "recipe" = Món ăn đã chế biến (Phở bò, Cơm tấm, Ức gà nướng)
   - "ingredient" = Nguyên liệu thô (Trứng gà, Cà chua, Thịt bò)
6. **food_name** phải CHÍNH XÁC, cụ thể (không chung chung)
   - ✅ Tốt: "Phở bò tái", "Ức gà nướng hương thảo", "Cơm tấm sườn"
   - ❌ Tránh: "Phở", "Gà", "Cơm"

VÍ DỤ OUTPUT:
{"is_food": true, "food_name": "Phở bò", "food_type": "recipe", "components": ["bánh phở", "thịt bò", "hành", "ngò", "nước dùng"], "description": "Món phở truyền thống với thịt bò và nước dùng thơm"}

BẮT ĐẦU PHÂN TÍCH:"""

    MINIMAL_RECOVERY_PROMPT = """Bạn là API nhận diện món ăn từ ảnh.

Chỉ trả về DUY NHẤT một JSON object hợp lệ 1 dòng, KHÔNG markdown, KHÔNG text thêm.

Format bắt buộc:
{"is_food": true, "food_name": "Tên món", "food_type": "recipe"}

Quy tắc:
- Chỉ dùng 3 key: is_food, food_name, food_type
- food_type chỉ là recipe hoặc ingredient
- Nếu không chắc ảnh là món ăn thì đặt is_food=false và food_name=""
"""

    PLAINTEXT_RECOVERY_PROMPT = """Nhìn ảnh món ăn và trả lời DUY NHẤT một dòng:
- Nếu là món ăn: chỉ ghi tên món chính ngắn gọn (VD: Pho bo, Com tam, Banh mi thit)
- Nếu không phải món ăn: ghi đúng từ NOT_FOOD
Không thêm giải thích, không markdown, không JSON.
"""

    # Latency guardrails: prefer fast and stable responses over long multi-pass retries.
    MAX_TOTAL_PROCESSING_SECONDS = 25.0
    GEMINI_CALL_TIMEOUT_SECONDS = 20
    PRIMARY_MAX_ATTEMPTS = 2
    BACKEND_LOOKUP_TIMEOUT_SECONDS = 4.0

    def _remaining_call_timeout(self, deadline_ts: float) -> float:
        """Compute per-call timeout as min(20s, remaining budget)."""
        return min(float(self.GEMINI_CALL_TIMEOUT_SECONDS), max(1.0, deadline_ts - time.time()))

    def __init__(self):
        """Khởi tạo Gemini Vision + Redis Cache"""
        self.active_model_name = ""

        # Validate API key
        if not settings.validate_api_key():
            logger.warning("⚠️  GOOGLE_API_KEY chưa được cấu hình!")
            self.model = None
            return

        self._initialize_model()
        self._initialize_redis()

    async def analyze_food_image(
        self,
        image_path: Path,
        user_hint: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Phân tích ảnh món ăn bằng Gemini Vision + Backend Database

        New workflow (with portion presets):
        1. Gemini nhận diện món ăn
        2. Tìm kiếm trong backend database (recipes/foods)
        3. Lấy portion presets từ database
        4. Trả về kết quả + presets cho user chọn

        Args:
            image_path: Đường dẫn ảnh đã nén
            user_hint: Gợi ý từ user (VD: "phở bò")

        Returns:
            {
                "is_food": bool,
                "food_name": str,
                "food_type": str,  # "recipe" or "ingredient"
                "components": list,
                "confidence": float,
                "processing_time_ms": int,
                "database_match": {  # Primary match (best result)
                    "item_type": "recipe" | "food",
                    "item_id": str,
                    "name_vi": str,
                    "nutrition": {...}
                },
                "alternatives": [  # Other possible matches (Top-K)
                    {
                        "item_type": "recipe" | "food",
                        "item_id": str,
                        "name_vi": str,
                        "nutrition": {...},
                        "match_score": float
                    }
                ],
                "portion_presets": [  # Presets từ DB (primary match)
                    {
                        "preset_id": str,
                        "size_label": "small" | "medium" | "large",
                        "display_name_vi": str,
                        "grams": int,
                        "is_default": bool
                    }
                ]
            }

        Raises:
            ValueError: Nếu phân tích thất bại
        """

        start_time = time.time()
        deadline_ts = start_time + self.MAX_TOTAL_PROCESSING_SECONDS

        try:
            # === BƯỚC 0: Check cache ===
            cache_key = self._get_cache_key(image_path, user_hint)
            cached_result = self._get_from_cache(cache_key)

            if cached_result:
                enriched_result = copy.deepcopy(cached_result)
                enriched_result.setdefault("food_name", "")
                enriched_result.setdefault("food_type", "recipe")
                enriched_result.setdefault("components", [])
                enriched_result.setdefault("description", "")
                enriched_result.setdefault("confidence", 0.0)
                enriched_result["database_match"] = None
                enriched_result["alternatives"] = []
                enriched_result["portion_presets"] = []
                enriched_result.setdefault("needs_retry", False)
                enriched_result.setdefault("retry_suggestions", [])

                recovery_mode = enriched_result.get("recovery_mode")
                enriched_result = await self._enrich_with_backend_catalog(
                    enriched_result,
                    user_hint=user_hint,
                    recovery_mode=recovery_mode,
                )
                enriched_result = self.check_confidence_and_suggest_retry(enriched_result)
                enriched_result["result_quality"] = self._derive_result_quality(enriched_result)
                processing_time_ms = int((time.time() - start_time) * 1000)
                enriched_result["processing_time_ms"] = processing_time_ms
                enriched_result["from_cache"] = True
                logger.info(f"✅ Cache hit (re-enriched from backend)! (time: {processing_time_ms}ms)")
                return enriched_result

            # Ensure model is initialized
            self._ensure_model()

            # === BƯỚC 1: Load ảnh ===
            image = Image.open(image_path)
            logger.info(f"🔍 Đang phân tích ảnh: {image.size}")

            # === BƯỚC 2: Build prompt (thêm user hint nếu có) ===
            prompt = self.FOOD_ANALYSIS_PROMPT

            if user_hint:
                prompt += f"\n\nGỢI Ý TỪ NGƯỜI DÙNG: {user_hint}"
                logger.info(f"💡 User hint: {user_hint}")

            # === BƯỚC 3: Gọi Gemini Vision API ===
            logger.info("📡 Đang gọi Gemini Vision API...")

            result = None
            parse_error: Optional[Exception] = None
            has_user_hint = bool(user_hint and user_hint.strip())
            max_attempts = self.PRIMARY_MAX_ATTEMPTS if has_user_hint else 1
            retry_temperatures = [settings.GEMINI_TEMPERATURE, 0.0]

            for attempt in range(max_attempts):
                if not self._has_time_budget(deadline_ts, reserve_seconds=0.8):
                    logger.warning("⏱️ Time budget reached before primary attempt loop completed")
                    break

                if attempt > 0:
                    logger.warning("🔁 Retrying Gemini Vision due to malformed JSON response...")
                    await asyncio.sleep(0.35)

                temperature = retry_temperatures[min(attempt, len(retry_temperatures) - 1)]

                try:
                    response = self.model.generate_content(
                        [prompt, image],
                        generation_config={
                            "temperature": temperature,
                            "max_output_tokens": 1024
                        },
                        request_options={"timeout": self._remaining_call_timeout(deadline_ts)}
                    )
                except Exception as model_error:
                    parse_error = model_error
                    if self._should_switch_to_fallback_model(model_error):
                        switched = self._switch_to_fallback_model()
                        if switched:
                            logger.warning("⚠️ Vision model unavailable, switched to fallback model and retrying")
                            continue
                    continue

                raw_text = self._safe_get_response_text(response)
                logger.info(f"📄 Raw Gemini response length: {len(raw_text)} chars")
                logger.info(f"📄 Raw response: {raw_text[:500]}...")

                if not raw_text:
                    parse_error = ValueError("Empty response from Gemini")
                    continue

                try:
                    result = json.loads(raw_text)
                    break
                except json.JSONDecodeError:
                    logger.warning("⚠️ Response không phải pure JSON, đang extract...")
                    try:
                        result = self._extract_json_from_text(raw_text)
                        break
                    except ValueError as e:
                        parse_error = e

                    recovered_partial = self._recover_partial_result(raw_text, user_hint)
                    if recovered_partial is not None:
                        if recovered_partial.get("is_food") and recovered_partial.get("food_name"):
                            logger.warning("⚠️ Recovered partial JSON fields from malformed response")
                            result = recovered_partial
                            break

                        logger.warning("⚠️ Partial recovery thiếu dữ liệu, tiếp tục thử minimal recovery pass")

            if result is None and has_user_hint and self._has_time_budget(deadline_ts, reserve_seconds=1.4):
                recovered_result, recovery_error = self._attempt_minimal_recovery(image, user_hint, deadline_ts=deadline_ts)
                if recovered_result is not None:
                    logger.warning("⚠️ Using minimal recovery pass after repeated malformed JSON")
                    result = recovered_result

                if recovery_error is not None:
                    parse_error = recovery_error

            if result is None and self._has_time_budget(deadline_ts, reserve_seconds=0.8):
                label_result, label_error = self._attempt_plaintext_recovery(image, user_hint, deadline_ts=deadline_ts)
                if label_result is not None:
                    logger.warning("⚠️ Using plaintext label recovery after JSON recovery failures")
                    result = label_result

                if label_error is not None:
                    parse_error = label_error

            if result is None:
                processing_time_ms = int((time.time() - start_time) * 1000)
                logger.warning(f"⚠️ Gemini trả JSON không hợp lệ sau {max_attempts} lần thử: {parse_error}")

                if user_hint and user_hint.strip():
                    hint_name = user_hint.strip()
                    db_matches = await self._search_food_in_backend(
                        hint_name,
                        "recipe",
                        top_k=3,
                        user_hint=user_hint
                    )
                    inferred_food_type = "recipe"

                    if not db_matches:
                        db_matches = await self._search_food_in_backend(
                            hint_name,
                            "ingredient",
                            top_k=3,
                            user_hint=user_hint
                        )
                        inferred_food_type = "ingredient"

                    primary_match = db_matches[0] if db_matches else None
                    alternatives = db_matches[1:] if len(db_matches) > 1 else []
                    portion_presets: List[Dict[str, Any]] = []

                    if primary_match:
                        inferred_food_type = "recipe" if primary_match.get("item_type") == "recipe" else "ingredient"
                        portion_presets = await self._get_portion_presets(
                            primary_match["item_type"],
                            primary_match["item_id"]
                        )

                    return {
                        "is_food": True,
                        "food_name": hint_name,
                        "food_type": inferred_food_type,
                        "components": [],
                        "description": "AI trả JSON không ổn định, đang dùng gợi ý người dùng để suy luận tạm.",
                        "confidence": 0.45,
                        "database_match": primary_match,
                        "alternatives": alternatives,
                        "portion_presets": portion_presets,
                        "needs_retry": True,
                        "retry_suggestions": [
                            "📸 Chụp gần hơn để thấy rõ món ăn",
                            "💡 Tăng ánh sáng hoặc bật đèn flash",
                            "📐 Chụp từ trên xuống (góc bird's eye view)",
                            "🎯 Điền user_hint cụ thể hơn (VD: banh mi thit, bun bo)"
                        ],
                        "processing_time_ms": processing_time_ms,
                        "from_cache": False,
                        "inferred_from_user_hint": True,
                        "error": str(parse_error) if parse_error else "Invalid JSON response from Gemini"
                    }

                return {
                    "is_food": False,
                    "food_name": "",
                    "food_type": "recipe",
                    "components": [],
                    "description": "Không thể phân tích ổn định từ AI. Vui lòng thử lại với ảnh rõ nét hơn.",
                    "confidence": 0.0,
                    "database_match": None,
                    "alternatives": [],
                    "portion_presets": [],
                    "needs_retry": True,
                    "retry_suggestions": [
                        "📸 Chụp gần hơn để thấy rõ món ăn",
                        "💡 Tăng ánh sáng hoặc bật đèn flash",
                        "📐 Chụp từ trên xuống (góc bird's eye view)",
                        "🎯 Thêm gợi ý tên món ở ô 'user_hint'"
                    ],
                    "processing_time_ms": processing_time_ms,
                    "from_cache": False,
                    "error": str(parse_error) if parse_error else "Invalid JSON response from Gemini"
                }

            # === BƯỚC 5: Validate Gemini result ===
            recovery_mode = result.get("_recovery_mode") if isinstance(result, dict) else None
            validated_result = self._validate_and_enhance_result(
                result,
                user_hint
            )

            # Keep response shape stable for both successful detections and fallback/non-food cases.
            validated_result.setdefault("food_name", "")
            validated_result.setdefault("food_type", "recipe")
            validated_result.setdefault("components", [])
            validated_result.setdefault("description", "")
            validated_result.setdefault("confidence", 0.0)
            validated_result.setdefault("database_match", None)
            validated_result.setdefault("alternatives", [])
            validated_result.setdefault("portion_presets", [])
            validated_result.setdefault("needs_retry", False)
            validated_result.setdefault("retry_suggestions", [])
            validated_result.setdefault("from_cache", False)

            # Snapshot RAW recognition result right after validation, BEFORE DB lookup overwrites fields.
            raw_cache_snapshot = copy.deepcopy(validated_result)
            if recovery_mode:
                raw_cache_snapshot["recovery_mode"] = recovery_mode

            # === BƯỚC 6: Search database + Fetch portion presets ===
            validated_result = await self._enrich_with_backend_catalog(
                validated_result,
                user_hint=user_hint,
                recovery_mode=recovery_mode,
            )

            # === BƯỚC 7: Tính processing time ===
            processing_time_ms = int((time.time() - start_time) * 1000)
            validated_result["processing_time_ms"] = processing_time_ms

            # Log kết quả
            if validated_result["is_food"]:
                presets_count = len(validated_result.get("portion_presets", []))
                logger.info(
                    f"✅ Nhận diện: {validated_result['food_name']} "
                    f"(confidence: {validated_result['confidence']:.2f}, "
                    f"presets: {presets_count}, time: {processing_time_ms}ms)"
                )
            else:
                logger.info(f"⚠️ Không phải món ăn (time: {processing_time_ms}ms)")

            # === BƯỚC 8: Check confidence threshold & suggest retry ===
            validated_result = self.check_confidence_and_suggest_retry(validated_result)

            # Public-facing diagnostics for FE UX and demo transparency
            if recovery_mode:
                validated_result["recovery_mode"] = recovery_mode
            validated_result["result_quality"] = self._derive_result_quality(validated_result)

            # === BƯỚC 9: Save RAW recognition snapshot to cache (check needs_retry on enriched result) ===
            self._save_to_cache(cache_key, raw_cache_snapshot, eligibility_result=validated_result)
            validated_result["from_cache"] = False

            return validated_result

        except Exception as e:
            error_msg = str(e)

            # Special handling for quota errors
            if "429" in error_msg or "quota" in error_msg.lower():
                logger.error(f"❌ Gemini quota exceeded: {error_msg}")
                raise ValueError(
                    "Gemini API quota exceeded. Please try again in a few minutes. "
                    "Consider upgrading your API plan for higher limits."
                )

            logger.error(f"❌ Lỗi phân tích ảnh: {error_msg}", exc_info=True)
            raise ValueError(f"Gemini Vision error: {error_msg}")

    def _safe_get_response_text(self, response) -> str:
        """Safely extract generated text without using the legacy response.text accessor."""
        try:
            candidates = getattr(response, "candidates", None) or []

            for candidate in candidates:
                logger.info(
                    f"🔎 Gemini finish_reason: {getattr(candidate, 'finish_reason', None)}"
    )

            parts = []
            for candidate in candidates:
                content = getattr(candidate, "content", None)
                if not content:
                    continue

                for part in getattr(content, "parts", None) or []:
                    text = getattr(part, "text", None)
                    if text:
                        parts.append(text)

            return "".join(parts).strip()

        except Exception as e:
            logger.warning(f"⚠️ Không thể đọc Gemini response parts: {e}")
            return ""

    async def _enrich_with_backend_catalog(
        self,
        validated_result: Dict[str, Any],
        user_hint: Optional[str] = None,
        recovery_mode: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Lookup backend database_match, alternatives, and portion presets for a recognition result."""
        allow_canonical_db_lookup = bool(
            validated_result.get("food_type") == "recipe" and
            self._resolve_canonical_recipe_name(
                food_name=validated_result.get("food_name", ""),
                components=validated_result.get("components"),
                user_hint=user_hint
            )
        )
        skip_db_enrichment = bool(
            recovery_mode in {"plaintext", "partial", "minimal"} and
            not (user_hint and user_hint.strip()) and
            not allow_canonical_db_lookup
        )

        if validated_result.get("is_food") and skip_db_enrichment:
            logger.info("⚡ Skipping DB enrichment for low-confidence no-hint recovery to reduce latency")
            return validated_result

        if validated_result.get("is_food") and not skip_db_enrichment:
            food_name = validated_result.get("food_name", "")
            food_type = validated_result.get("food_type", "recipe")

            db_matches = await self._search_food_in_backend(
                food_name,
                food_type,
                top_k=3,
                components=validated_result.get("components"),
                user_hint=user_hint
            )

            if db_matches:
                primary = db_matches[0]
                validated_result["database_match"] = primary
                validated_result["alternatives"] = db_matches[1:] if len(db_matches) > 1 else []

                presets = await self._get_portion_presets(
                    primary["item_type"],
                    primary["item_id"]
                )
                validated_result["portion_presets"] = presets
                validated_result["food_name"] = primary["name_vi"]
                if primary["item_type"] == "recipe":
                    validated_result["food_type"] = "recipe"
                elif primary["item_type"] == "food":
                    validated_result["food_type"] = "ingredient"

                primary_score = float(primary.get("match_score") or 0.0)
                if primary_score >= 0.9:
                    validated_result["confidence"] = max(validated_result["confidence"], 0.94)
                elif primary_score >= 0.8:
                    validated_result["confidence"] = max(validated_result["confidence"], 0.88)

                logger.info(
                    f"✅ Database matches: primary='{primary['name_vi']}', "
                    f"alternatives={len(validated_result['alternatives'])}"
                )
            else:
                validated_result["database_match"] = None
                validated_result["alternatives"] = []
                validated_result["portion_presets"] = []
                logger.warning(f"⚠️ '{food_name}' chưa có trong database")

        return validated_result

    def _attempt_minimal_recovery(
        self,
        image: Image.Image,
        user_hint: Optional[str],
        deadline_ts: Optional[float] = None,
    ) -> Tuple[Optional[Dict[str, Any]], Optional[Exception]]:
        """Second-pass recovery with minimal JSON schema to reduce malformed output risk."""
        prompt = self.MINIMAL_RECOVERY_PROMPT
        if user_hint and user_hint.strip():
            prompt += f"\n\nGỢI Ý NGƯỜI DÙNG: {user_hint.strip()}"
        call_timeout = (
            self._remaining_call_timeout(deadline_ts)
            if deadline_ts is not None
            else self.GEMINI_CALL_TIMEOUT_SECONDS
        )

        try:
            try:
                response = self.model.generate_content(
                    [prompt, image],
                    generation_config={
                        "temperature": 0.0,
                        "max_output_tokens": 128
                    },
                    request_options={"timeout": call_timeout}
                )
            except Exception as model_error:
                if self._should_switch_to_fallback_model(model_error):
                    switched = self._switch_to_fallback_model()
                    if switched:
                        response = self.model.generate_content(
                            [prompt, image],
                            generation_config={
                                "temperature": 0.0,
                                "max_output_tokens": 128
                            },
                            request_options={"timeout": call_timeout}
                        )
                    else:
                        return None, model_error
                else:
                    return None, model_error

            raw_text = self._safe_get_response_text(response)
            logger.info(f"📄 Minimal recovery raw response length: {len(raw_text)} chars")
            if not raw_text:
                return None, ValueError("Empty response from minimal recovery pass")

            try:
                parsed = json.loads(raw_text)
            except json.JSONDecodeError:
                try:
                    parsed = self._extract_json_from_text(raw_text)
                except ValueError as e:
                    partial = self._recover_partial_result(raw_text, user_hint)
                    if partial is not None:
                        return partial, None
                    return None, e

            food_type = parsed.get("food_type", "recipe")
            if food_type not in ["recipe", "ingredient"]:
                food_type = "recipe"

            food_name = str(parsed.get("food_name", "")).strip()
            is_food = bool(parsed.get("is_food", False))

            if is_food and not food_name and user_hint and user_hint.strip():
                food_name = user_hint.strip()

            if is_food and not food_name:
                is_food = False

            return {
                "is_food": is_food,
                "food_name": food_name,
                "food_type": food_type,
                "components": [],
                "description": "Kết quả được khôi phục bằng chế độ JSON tối giản.",
                "_recovery_mode": "minimal"
            }, None
        except Exception as e:
            return None, e

    def _attempt_plaintext_recovery(
        self,
        image: Image.Image,
        user_hint: Optional[str],
        deadline_ts: Optional[float] = None,
    ) -> Tuple[Optional[Dict[str, Any]], Optional[Exception]]:
        """Last-pass recovery: request only a short dish label instead of JSON."""
        prompt = self.PLAINTEXT_RECOVERY_PROMPT
        if user_hint and user_hint.strip():
            prompt += f"\nGợi ý người dùng: {user_hint.strip()}"
        call_timeout = (
            self._remaining_call_timeout(deadline_ts)
            if deadline_ts is not None
            else self.GEMINI_CALL_TIMEOUT_SECONDS
        )

        try:
            response = self.model.generate_content(
                [prompt, image],
                generation_config={
                    "temperature": 0.0,
                    "max_output_tokens": 32
                },
                request_options={"timeout": call_timeout}
            )
            raw_text = self._safe_get_response_text(response)
            logger.info(f"📄 Plaintext recovery raw response: {raw_text[:120]}")

            if not raw_text:
                return None, ValueError("Empty response from plaintext recovery pass")

            normalized = raw_text.replace("`", "").replace("\n", " ").strip()
            upper = normalized.upper()
            if "NOT_FOOD" in upper:
                return None, ValueError("Plaintext recovery marked image as NOT_FOOD")

            # Handle common prefixes like 'Food:' or 'Tên món:'
            normalized = re.sub(r'^(food|dish|tên món|mon an)\s*[:\-]\s*', '', normalized, flags=re.IGNORECASE)
            normalized = normalized.strip(" .,;:\"'")
            normalized = self._repair_recovery_label(normalized)

            if len(normalized) < 2:
                return None, ValueError("Plaintext recovery returned insufficient label")

            return {
                "is_food": True,
                "food_name": normalized,
                "food_type": "recipe",
                "components": [],
                "description": "Kết quả được khôi phục từ chế độ nhãn văn bản.",
                "_recovery_mode": "plaintext"
            }, None
        except Exception as e:
            return None, e

    def _recover_partial_result(
        self,
        raw_text: str,
        user_hint: Optional[str]
    ) -> Optional[Dict[str, Any]]:
        """Best-effort recovery for truncated JSON that still contains key fields."""
        if not raw_text:
            return None

        bool_match = re.search(r'"is_food"\s*:\s*(true|false)', raw_text, flags=re.IGNORECASE)
        is_food: Optional[bool] = None
        if bool_match:
            is_food = bool_match.group(1).lower() == "true"

        name_match = re.search(r'"food_name"\s*:\s*"([^"\n\r}]*)', raw_text, flags=re.IGNORECASE)
        food_name = name_match.group(1).strip() if name_match else ""

        type_match = re.search(r'"food_type"\s*:\s*"(recipe|ingredient)"', raw_text, flags=re.IGNORECASE)
        food_type = type_match.group(1).lower() if type_match else "recipe"

        if is_food is None:
            is_food = bool(food_name)

        if is_food and not food_name and user_hint and user_hint.strip():
            food_name = user_hint.strip()

        if not is_food:
            return None

        if not food_name:
            return None

        food_name = self._repair_recovery_label(food_name)

        return {
            "is_food": True,
            "food_name": food_name,
            "food_type": food_type,
            "components": [],
            "description": "Kết quả được suy luận từ phản hồi JSON chưa hoàn chỉnh.",
            "_recovery_mode": "partial"
        }

    def _initialize_model(self) -> None:
        """Initialize Gemini model if API key is configured"""
        genai.configure(api_key=settings.GOOGLE_API_KEY)
        vision_model_name = settings.GEMINI_VISION_MODEL or settings.GEMINI_MODEL
        self.model = genai.GenerativeModel(
            model_name=vision_model_name
        )
        self.active_model_name = vision_model_name
        logger.info(f"✅ Gemini Vision initialized: {vision_model_name}")

    def _should_switch_to_fallback_model(self, error: Exception) -> bool:
        """Detect unsupported model errors and decide whether fallback model should be used."""
        error_text = str(error).lower()
        if "not found" in error_text and "model" in error_text:
            fallback = settings.GEMINI_MODEL
            return bool(fallback and fallback != self.active_model_name)
        return False

    def _switch_to_fallback_model(self) -> bool:
        """Switch Vision model to configured fallback model when current model is unavailable."""
        fallback_model = settings.GEMINI_MODEL
        if not fallback_model or fallback_model == self.active_model_name:
            return False

        try:
            self.model = genai.GenerativeModel(model_name=fallback_model)
            self.active_model_name = fallback_model
            logger.info(f"✅ Switched Vision model to fallback: {fallback_model}")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to switch fallback model: {e}")
            return False

    def _initialize_redis(self) -> None:
        """Initialize Redis client for caching"""
        try:
            self.redis_client = redis.Redis.from_url(
                settings.REDIS_URL,
                decode_responses=True,
                socket_connect_timeout=2
            )
            # Test connection
            self.redis_client.ping()
            logger.info("✅ Redis cache initialized")
        except Exception as e:
            logger.warning(f"⚠️ Redis not available: {e}")
            self.redis_client = None

    def _ensure_model(self) -> None:
        """Ensure Gemini model is available before making requests"""
        if not settings.validate_api_key():
            raise ValueError("GOOGLE_API_KEY chưa được cấu hình")

        if self.model is None:
            self._initialize_model()

    def _has_time_budget(self, deadline_ts: float, reserve_seconds: float = 0.0) -> bool:
        """Return True when there is enough remaining processing time for another expensive step."""
        return (time.time() + reserve_seconds) < deadline_ts

    def _normalize_search_key(self, value: Optional[str]) -> str:
        return self._normalize_name(value or "")

    def _component_search_tokens(self, components: Optional[List[str]]) -> List[str]:
        return [
            self._normalize_search_key(component)
            for component in (components or [])
            if component and self._normalize_search_key(component)
        ]

    def _resolve_canonical_recipe_name(
        self,
        food_name: str,
        components: Optional[List[str]] = None,
        user_hint: Optional[str] = None
    ) -> Optional[str]:
        normalized_candidates = [
            self._normalize_search_key(food_name),
            self._normalize_search_key(user_hint),
        ]
        component_tokens = self._component_search_tokens(components)

        for candidate in normalized_candidates:
            if not candidate:
                continue

            for canonical_name, aliases in VISION_RECIPE_ALIASES.items():
                normalized_aliases = [self._normalize_search_key(canonical_name)] + [
                    self._normalize_search_key(alias)
                    for alias in aliases
                ]
                if any(candidate == alias or candidate in alias or alias in candidate for alias in normalized_aliases):
                    return canonical_name

        for rule in VISION_COMPONENT_CANONICAL_RULES:
            triggers = [self._normalize_search_key(trigger) for trigger in rule["triggers"]]
            if not any(
                candidate and any(trigger in candidate for trigger in triggers)
                for candidate in normalized_candidates
            ):
                continue

            hit_count = sum(
                1
                for token in rule["component_tokens"]
                if any(self._normalize_search_key(token) in component for component in component_tokens)
            )
            if hit_count >= 2:
                return rule["canonical"]

        return None

    def _build_search_queries(
        self,
        food_name: str,
        food_type: str,
        components: Optional[List[str]] = None,
        user_hint: Optional[str] = None
    ) -> List[str]:
        queries: List[str] = []

        canonical_recipe = None
        if food_type == "recipe":
            canonical_recipe = self._resolve_canonical_recipe_name(
                food_name=food_name,
                components=components,
                user_hint=user_hint
            )

        for candidate in [canonical_recipe, user_hint, food_name]:
            if candidate and candidate.strip():
                queries.append(candidate.strip())

        if canonical_recipe:
            queries.extend(VISION_RECIPE_ALIASES.get(canonical_recipe, [])[:2])

        deduped: List[str] = []
        seen = set()
        for query in queries:
            normalized = self._normalize_search_key(query)
            if not normalized or normalized in seen:
                continue
            seen.add(normalized)
            deduped.append(query)

        return deduped or [food_name]

    def _repair_recovery_label(self, label: str) -> str:
        normalized = self._normalize_search_key(label)
        return RECOVERY_LABEL_REPAIRS.get(normalized, label)

    async def _search_food_in_backend(
        self,
        food_name: str,
        food_type: str,
        top_k: int = 3,
        components: Optional[List[str]] = None,
        user_hint: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Tìm kiếm food/recipe trong backend database (Top-K results)

        Args:
            food_name: Tên món ăn từ Gemini
            food_type: "recipe" hoặc "ingredient"
            top_k: Số lượng kết quả trả về (default: 3)

        Returns:
            List of Food/Recipe info (sorted by relevance), empty list nếu không tìm thấy
        """
        from rapidfuzz import fuzz
        search_queries = self._build_search_queries(
            food_name=food_name,
            food_type=food_type,
            components=components,
            user_hint=user_hint
        )
        aggregated: Dict[Tuple[str, str], Dict[str, Any]] = {}

        try:
            async with httpx.AsyncClient(timeout=self.BACKEND_LOOKUP_TIMEOUT_SECONDS) as client:
                logger.info(
                    "🔍 Backend lookup queries for %s '%s': %s",
                    food_type,
                    food_name,
                    search_queries
                )

                for search_query in search_queries:
                    if food_type == "recipe":
                        url = f"{settings.BACKEND_API_URL}/api/v1/recipes/search"
                        params = {"q": search_query, "limit": max(12, top_k * 4)}
                        response = await client.get(url, params=params)
                        if response.status_code != 200:
                            continue

                        data = response.json()
                        recipes = data if isinstance(data, list) else data.get("recipes", [])
                        for recipe in recipes:
                            key = ("recipe", recipe["recipe_id"])
                            existing = aggregated.get(key, {})
                            aggregated[key] = {
                                "item_type": "recipe",
                                "item_id": recipe["recipe_id"],
                                "name_vi": recipe["name_vi"],
                                "name_en": recipe.get("name_en"),
                                "category": recipe.get("category"),
                                "calories_per_serving": recipe.get("calories_per_serving"),
                                "protein_per_serving": recipe.get("protein_per_serving"),
                                "carbs_per_serving": recipe.get("carbs_per_serving"),
                                "fat_per_serving": recipe.get("fat_per_serving"),
                                "backend_match_score": max(
                                    float(existing.get("backend_match_score", 0.0)),
                                    float(recipe.get("match_score") or 0.0)
                                ),
                                "matched_name": recipe.get("matched_name") or recipe["name_vi"],
                            }

                    if food_type == "ingredient":
                        payload = {
                            "query": search_query,
                            "return_top_k": True,
                            "limit": max(12, top_k * 4),
                            "item_types": ["food"]
                        }
                        url = f"{settings.BACKEND_API_URL}/api/v1/nutrition/search"
                        response = await client.post(url, json=payload)
                        if response.status_code != 200:
                            continue

                        data = response.json()
                        for candidate in data.get("candidates", []):
                            food = candidate.get("food", {})
                            key = ("food", food.get("food_id"))
                            if not key[1]:
                                continue
                            existing = aggregated.get(key, {})
                            aggregated[key] = {
                                "item_type": "food",
                                "item_id": food.get("food_id"),
                                "name_vi": food.get("name_vi"),
                                "name_en": food.get("name_en"),
                                "category": food.get("category"),
                                "calories_per_100g": food.get("nutrition", {}).get("calories_per_100g"),
                                "protein_per_100g": food.get("nutrition", {}).get("protein_per_100g"),
                                "carbs_per_100g": food.get("nutrition", {}).get("carbs_per_100g"),
                                "fat_per_100g": food.get("nutrition", {}).get("fat_per_100g"),
                                "backend_match_score": max(
                                    float(existing.get("backend_match_score", 0.0)),
                                    float(candidate.get("similarity_score") or 0.0) / 100.0
                                ),
                                "matched_name": candidate.get("matched_name") or food.get("name_vi"),
                            }

                if not aggregated:
                    logger.warning(f"⚠️ No match found in database: {food_name}")
                    return []

                final_results = []
                for item in aggregated.values():
                    candidate_names = [
                        item.get("name_vi"),
                        item.get("name_en"),
                        item.get("matched_name"),
                    ]
                    query_score = max(
                        (
                            fuzz.ratio(
                                self._normalize_search_key(search_query),
                                self._normalize_search_key(candidate_name)
                            )
                            for search_query in search_queries
                            for candidate_name in candidate_names
                            if candidate_name
                        ),
                        default=0.0
                    ) / 100.0
                    item["match_score"] = round(
                        max(query_score, float(item.get("backend_match_score") or 0.0)),
                        3
                    )
                    item.pop("backend_match_score", None)
                    final_results.append(item)

                final_results.sort(
                    key=lambda item: (
                        item.get("match_score", 0.0),
                        len(self._normalize_search_key(item.get("name_vi")))
                    ),
                    reverse=True
                )
                final_results = final_results[:top_k]
                logger.info(f"🔎 Ranked matches: {[(r['name_vi'], r['match_score']) for r in final_results]}")
                return final_results
        except Exception as e:
            logger.error(f"❌ Backend search error: {str(e)}")
            return []

    async def _get_portion_presets(
        self,
        item_type: str,
        item_id: str
    ) -> List[Dict[str, Any]]:
        """
        Lấy portion presets từ backend

        Args:
            item_type: "recipe" hoặc "food"
            item_id: UUID của recipe/food

        Returns:
            List of portion presets (có thể empty nếu chưa có)
        """
        try:
            async with httpx.AsyncClient(timeout=self.BACKEND_LOOKUP_TIMEOUT_SECONDS) as client:
                # Endpoint: GET /api/v1/recipes/{id}/portions or /api/v1/foods/{id}/portions
                if item_type == "recipe":
                    url = f"{settings.BACKEND_API_URL}/api/v1/recipes/{item_id}/portions"
                else:
                    url = f"{settings.BACKEND_API_URL}/api/v1/foods/{item_id}/portions"

                logger.info(f"📦 Fetching portion presets: {item_type}/{item_id}")
                response = await client.get(url)

                if response.status_code == 200:
                    presets = response.json()
                    logger.info(f"✅ Found {len(presets)} portion presets")
                    return presets
                elif response.status_code == 404:
                    logger.warning(f"⚠️ No portion presets found for {item_type}/{item_id}")
                    return []
                else:
                    logger.error(f"❌ Backend error: {response.status_code}")
                    return []

        except Exception as e:
            logger.error(f"❌ Portion presets fetch error: {str(e)}")
            return []

    def _extract_json_from_text(self, text: str) -> Dict[str, Any]:
        """
        Extract JSON từ text response (fallback method)

        Xử lý trường hợp Gemini trả về text kèm JSON
        """
        cleaned = text.strip()

        # Remove markdown code blocks
        if "```json" in cleaned:
            cleaned = cleaned.split("```json")[1].split("```")[0]
        elif "```" in cleaned:
            cleaned = cleaned.split("```")[1].split("```")[0]

        cleaned = cleaned.strip()

        # Try extracting the outermost JSON object
        first_brace = cleaned.find("{")
        last_brace = cleaned.rfind("}")
        if first_brace != -1 and last_brace != -1 and last_brace > first_brace:
            cleaned = cleaned[first_brace:last_brace + 1]
        elif last_brace == -1:
            raise ValueError("Invalid JSON response: missing closing brace")

        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as e:
            # Remove trailing commas before closing braces/brackets
            repaired = re.sub(r",\s*([}\]])", r"\1", cleaned)
            try:
                return json.loads(repaired)
            except json.JSONDecodeError:
                logger.error(f"❌ Không parse được JSON: {cleaned[:200]}...")
                raise ValueError(f"Invalid JSON response: {str(e)}")

    def _validate_and_enhance_result(
        self,
        result: Dict[str, Any],
        user_hint: Optional[str]
    ) -> Dict[str, Any]:
        """
        Validate kết quả từ Gemini và bổ sung confidence score

        Args:
            result: Raw result từ Gemini
            user_hint: User hint (dùng để tính confidence)

        Returns:
            Enhanced result với confidence score
        """

        # === VALIDATE REQUIRED FIELDS ===
        if "is_food" not in result:
            result["is_food"] = False

        # Nếu không phải món ăn, return luôn
        if not result["is_food"]:
            result.pop("_recovery_mode", None)
            result["confidence"] = 0.0
            return result

        # Validate các field bắt buộc (updated: food_type, description thay vì portion_estimate)
        required_fields = {
            "food_name": "",
            "food_type": "recipe",  # Default to recipe
            "components": [],
            "description": ""
        }

        for field, default_value in required_fields.items():
            if field not in result:
                logger.warning(f"⚠️ Missing field: {field}, using default")
                result[field] = default_value

        food_name = str(result.get("food_name", "")).strip()
        canonical_recipe = self._resolve_canonical_recipe_name(
            food_name=food_name,
            components=result.get("components"),
            user_hint=user_hint
        )

        if canonical_recipe:
            if canonical_recipe != food_name:
                logger.info("🧭 Canonicalized detected dish '%s' -> '%s'", food_name, canonical_recipe)
            result["food_name"] = canonical_recipe
            result["food_type"] = "recipe"
            result["_canonicalized"] = True
            food_name = canonical_recipe

        if food_name:
            result["food_name"] = food_name[0].upper() + food_name[1:]

        # === REJECT GENERIC FOOD NAMES ===
        # List of generic food names to reject (normalized, no accents, lowercase)
        GENERIC_NAMES = {
            "banh", "com", "pho", "bun", "ga", "thit", "ca", "rau", "goi", "mien", "xoi", "lau", "sup", "chao", "cuon", "kho", "chien", "hap", "nuong", "ran", "tron", "canh", "vit", "bo", "heo", "tom", "muc", "dua", "khoai", "trung", "cha", "nem", "dua", "thap cam", "mon an", "do an", "thuc an", "mon", "an", "thucpham", "thuc pham"
        }
        norm_food_name = self._normalize_search_key(food_name)
        if result.get("_recovery_mode") and len(norm_food_name) <= 3:
            logger.warning("❌ Recovery label '%s' quá ngắn, yêu cầu retry", food_name)
            result["is_food"] = False
            result["food_name"] = ""
            result["confidence"] = 0.0
            result["needs_retry"] = True
            result["retry_suggestions"] = [
                "📸 Chụp gần hơn để mô hình nhìn rõ món ăn",
                "🎯 Chụp một món chính, tránh nền rối",
                "💡 Thêm gợi ý tên món ở ô 'user_hint' nếu biết sơ bộ"
            ]
            result["error"] = "Tên món nhận diện chưa đầy đủ, vui lòng thử lại."
            result.pop("_recovery_mode", None)
            result.pop("_canonicalized", None)
            return result
        # Only reject if the name is exactly a generic word or too short
        if norm_food_name in GENERIC_NAMES or len(norm_food_name.split()) <= 1 and norm_food_name in GENERIC_NAMES:
            logger.warning(f"❌ Food name '{food_name}' is too generic, rejecting.")
            result["is_food"] = False
            result["food_name"] = ""
            result["confidence"] = 0.0
            result["needs_retry"] = True
            result["retry_suggestions"] = [
                "📝 Đặt tên món cụ thể hơn (VD: 'Bánh mì thịt', 'Cơm tấm sườn', 'Phở bò')",
                "📸 Chụp rõ món ăn, tránh nền hoặc nhiều món cùng lúc",
                "💡 Thêm gợi ý tên món ở ô 'user_hint' nếu cần"
            ]
            result["error"] = "Tên món ăn quá chung chung, vui lòng thử lại với tên cụ thể hơn."
            result.pop("_recovery_mode", None)
            return result

        # === TÍNH CONFIDENCE SCORE ===
        confidence = 0.7  # Default confidence

        # Nếu food_name khớp với user_hint → confidence cao hơn
        if user_hint and result.get("food_name"):
            food_name_lower = result["food_name"].lower()
            hint_lower = user_hint.lower()

            if hint_lower in food_name_lower or food_name_lower in hint_lower:
                confidence = 0.95
                logger.info("✨ Food name khớp với user hint → confidence tăng")

        # Nếu có ít components → confidence thấp hơn
        if len(result.get("components", [])) < 2:
            confidence *= 0.9

        # Nếu food_type rõ ràng → confidence tăng
        if result.get("food_type") in ["recipe", "ingredient"]:
            confidence *= 1.05

        if result.get("_canonicalized"):
            confidence = max(confidence, 0.82)

        # Recovery outputs are useful but should remain conservative.
        if result.get("_recovery_mode"):
            confidence = min(confidence, 0.55)

        # Remove internal-only field from API response payload.
        result.pop("_recovery_mode", None)
        result.pop("_canonicalized", None)

        result["confidence"] = round(min(confidence, 1.0), 2)  # Cap at 1.0

        return result


    def check_confidence_and_suggest_retry(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Kiểm tra confidence threshold và suggest retry nếu cần

        Args:
            result: Result từ analyze_food_image

        Returns:
            Enhanced result với retry suggestions nếu confidence thấp
        """
        CONFIDENCE_THRESHOLD = 0.55

        if not result.get("is_food"):
            return result

        confidence = result.get("confidence", 0.0)

        # Nếu confidence thấp và không có database match
        if confidence <= CONFIDENCE_THRESHOLD and not result.get("database_match"):
            result["needs_retry"] = True
            result["retry_suggestions"] = [
                "📸 Chụp gần hơn để thấy rõ món ăn",
                "💡 Tăng ánh sáng hoặc bật đèn flash",
                "📐 Chụp từ trên xuống (góc bird's eye view)",
                "✋ Đặt tay/điện thoại vào ảnh để làm scale reference",
                "🎯 Thêm gợi ý tên món ở ô 'user_hint'"
            ]
            logger.warning(
                f"⚠️ Low confidence ({confidence:.2f}) + No database match → Suggesting retry"
            )
        else:
            result["needs_retry"] = False
            result["retry_suggestions"] = []

        return result

    def _get_cache_key(self, image_path: Path, user_hint: Optional[str] = None) -> str:
        """Generate cache key from image hash + user hint"""
        try:
            with open(image_path, 'rb') as f:
                image_hash = hashlib.md5(f.read()).hexdigest()

            if user_hint:
                hint_hash = hashlib.md5(user_hint.encode()).hexdigest()[:8]
                return f"vision:raw:v2:{image_hash}:{hint_hash}"

            return f"vision:raw:v2:{image_hash}"
        except Exception as e:
            logger.warning(f"⚠️ Cache key generation failed: {e}")
            return None

    def _get_from_cache(self, cache_key: Optional[str]) -> Optional[Dict[str, Any]]:
        """Get result from Redis cache"""
        if not cache_key or not self.redis_client:
            return None

        try:
            cached = self.redis_client.get(cache_key)
            if cached:
                return json.loads(cached)
        except Exception as e:
            logger.warning(f"⚠️ Cache read failed: {e}")

        return None

    def _save_to_cache(
        self,
        cache_key: Optional[str],
        result: Dict[str, Any],
        eligibility_result: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Save RAW recognition result to Redis cache (24h TTL).

        Never stores database_match, alternatives, or portion_presets so DB updates
        are always reflected on cache hits.
        """
        if not cache_key or not self.redis_client:
            return

        check_target = eligibility_result if eligibility_result is not None else result

        try:
            # Don't cache errors or uncertain results (checked on post-DB-enrichment result)
            if not check_target.get("is_food") or check_target.get("needs_retry"):
                return

            allowed_raw_fields = {
                "is_food",
                "food_name",
                "food_type",
                "components",
                "description",
                "confidence",
                "recovery_mode",
                "inferred_from_user_hint",
                "error",
            }
            cache_data = {
                k: v for k, v in result.items()
                if k in allowed_raw_fields
            }

            self.redis_client.setex(
                cache_key,
                86400,  # 24 hours
                json.dumps(cache_data, ensure_ascii=False)
            )
            logger.info(f"💾 Saved raw recognition to cache: {cache_key[:40]}...")
        except Exception as e:
            logger.warning(f"⚠️ Cache save failed: {e}")


# Singleton instance
vision_service = VisionService()
