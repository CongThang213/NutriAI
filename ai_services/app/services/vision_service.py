"""
Vision Service - Gemini 1.5 Flash Vision Integration
Business logic cho food recognition
"""

import google.generativeai as genai
from PIL import Image
import json
import logging
import time
import httpx
import hashlib
import redis
from typing import Dict, Any, Optional, List
from pathlib import Path

from app.config import settings

logger = logging.getLogger(__name__)


class VisionService:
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
4. **food_type**:
   - "recipe" = Món ăn đã chế biến (Phở bò, Cơm tấm, Ức gà nướng)
   - "ingredient" = Nguyên liệu thô (Trứng gà, Cà chua, Thịt bò)
5. **food_name** phải CHÍNH XÁC, cụ thể (không chung chung)
   - ✅ Tốt: "Phở bò tái", "Ức gà nướng hương thảo", "Cơm tấm sườn"
   - ❌ Tránh: "Phở", "Gà", "Cơm"

VÍ DỤ OUTPUT:
{"is_food": true, "food_name": "Phở bò", "food_type": "recipe", "components": ["bánh phở", "thịt bò", "hành", "ngò", "nước dùng"], "description": "Món phở truyền thống với thịt bò và nước dùng thơm"}

BẮT ĐẦU PHÂN TÍCH:"""
    
    def __init__(self):
        """Khởi tạo Gemini Vision + Redis Cache"""
        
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
        
        try:
            # === BƯỚC 0: Check cache ===
            cache_key = self._get_cache_key(image_path, user_hint)
            cached_result = self._get_from_cache(cache_key)
            
            if cached_result:
                processing_time_ms = int((time.time() - start_time) * 1000)
                cached_result["processing_time_ms"] = processing_time_ms
                cached_result["from_cache"] = True
                logger.info(f"✅ Cache hit! (time: {processing_time_ms}ms)")
                return cached_result
            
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
            
            response = self.model.generate_content(
                [prompt, image],
                generation_config={
                    "temperature": settings.GEMINI_TEMPERATURE,
                    "max_output_tokens": 512
                }
            )
            
            # === DEBUG: Log raw response ===
            logger.info(f"📄 Raw Gemini response length: {len(response.text)} chars")
            logger.info(f"📄 Raw response: {response.text[:500]}...")
            
            # === BƯỚC 4: Parse JSON response ===
            try:
                result = json.loads(response.text)
            except json.JSONDecodeError:
                # Fallback: Try extract JSON từ text
                logger.warning("⚠️ Response không phải pure JSON, đang extract...")
                result = self._extract_json_from_text(response.text)
            
            # === BƯỚC 5: Validate Gemini result ===
            validated_result = self._validate_and_enhance_result(
                result, 
                user_hint
            )
            
            # === BƯỚC 6: Search database + Fetch portion presets ===
            if validated_result["is_food"]:
                food_name = validated_result.get("food_name", "")
                food_type = validated_result.get("food_type", "recipe")
                
                # Search backend database (Top-K results)
                db_matches = await self._search_food_in_backend(food_name, food_type, top_k=3)
                
                if db_matches:
                    # Primary match (best result)
                    primary = db_matches[0]
                    validated_result["database_match"] = primary
                    
                    # Alternatives (other matches)
                    validated_result["alternatives"] = db_matches[1:] if len(db_matches) > 1 else []
                    
                    # Fetch portion presets for primary match
                    presets = await self._get_portion_presets(
                        primary["item_type"],
                        primary["item_id"]
                    )
                    validated_result["portion_presets"] = presets
                    
                    logger.info(
                        f"✅ Database matches: primary='{primary['name_vi']}', "
                        f"alternatives={len(validated_result['alternatives'])}"
                    )
                else:
                    validated_result["database_match"] = None
                    validated_result["alternatives"] = []
                    validated_result["portion_presets"] = []
                    logger.warning(f"⚠️ '{food_name}' chưa có trong database")
            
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
            
            # === BƯỚC 9: Save to cache ===
            self._save_to_cache(cache_key, validated_result)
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

    def _initialize_model(self) -> None:
        """Initialize Gemini model if API key is configured"""
        genai.configure(api_key=settings.GOOGLE_API_KEY)
        self.model = genai.GenerativeModel(
            model_name=settings.GEMINI_MODEL
        )
        logger.info(f"✅ Gemini Vision initialized: {settings.GEMINI_MODEL}")
    
    def _initialize_redis(self) -> None:
        """Initialize Redis client for caching"""
        try:
            self.redis_client = redis.Redis(
                host='nutriai_redis',  # Docker service name
                port=6379,
                db=0,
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
    
    async def _search_food_in_backend(
        self, 
        food_name: str, 
        food_type: str,
        top_k: int = 3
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
        results = []
        
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                # Priority: Recipes (món ăn) > Foods (nguyên liệu)
                if food_type == "recipe":
                    # Search recipes first
                    url = f"{settings.BACKEND_API_URL}/api/recipes/search"
                    params = {"q": food_name, "limit": top_k}
                    
                    logger.info(f"🔍 Searching recipes (top-{top_k}): {food_name}")
                    response = await client.get(url, params=params)
                    
                    if response.status_code == 200:
                        data = response.json()
                        recipes = data.get("recipes", [])
                        
                        for recipe in recipes:
                            results.append({
                                "item_type": "recipe",
                                "item_id": recipe["recipe_id"],
                                "name_vi": recipe["name_vi"],
                                "name_en": recipe.get("name_en"),
                                "category": recipe.get("category"),
                                "calories_per_serving": recipe.get("calories_per_serving"),
                                "protein_per_serving": recipe.get("protein_per_serving"),
                                "carbs_per_serving": recipe.get("carbs_per_serving"),
                                "fat_per_serving": recipe.get("fat_per_serving"),
                                "match_score": recipe.get("match_score", 0.0)  # From fuzzy search
                            })
                        
                        if results:
                            logger.info(f"✅ Found {len(results)} recipe matches")
                
                # Also search foods (nguyên liệu) for additional alternatives
                # Nếu đã có đủ results từ recipes thì không cần search foods
                remaining = top_k - len(results)
                if remaining > 0 or food_type == "ingredient":
                    url = f"{settings.BACKEND_API_URL}/api/foods/search"
                    params = {"q": food_name, "limit": remaining if remaining > 0 else top_k}
                    
                    logger.info(f"🔍 Searching foods (top-{params['limit']}): {food_name}")
                    response = await client.get(url, params=params)
                    
                    if response.status_code == 200:
                        data = response.json()
                        foods = data.get("foods", [])
                        
                        for food in foods:
                            results.append({
                                "item_type": "food",
                                "item_id": food["food_id"],
                                "name_vi": food["name_vi"],
                                "name_en": food.get("name_en"),
                                "category": food.get("category"),
                                "calories_per_100g": food.get("calories_per_100g"),
                                "protein_per_100g": food.get("protein_per_100g"),
                                "carbs_per_100g": food.get("carbs_per_100g"),
                                "fat_per_100g": food.get("fat_per_100g"),
                                "match_score": food.get("match_score", 0.0)
                            })
                        
                        if foods:
                            logger.info(f"✅ Found {len(foods)} food matches")
                
                if not results:
                    logger.warning(f"⚠️ No match found in database: {food_name}")
                
                return results
                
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
            async with httpx.AsyncClient(timeout=10.0) as client:
                # Endpoint: GET /api/recipes/{id}/portions hoặc /api/foods/{id}/portions
                if item_type == "recipe":
                    url = f"{settings.BACKEND_API_URL}/api/recipes/{item_id}/portions"
                else:
                    url = f"{settings.BACKEND_API_URL}/api/foods/{item_id}/portions"
                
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
        
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as e:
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
        CONFIDENCE_THRESHOLD = 0.6
        
        if not result.get("is_food"):
            return result
        
        confidence = result.get("confidence", 0.0)
        
        # Nếu confidence thấp và không có database match
        if confidence < CONFIDENCE_THRESHOLD and not result.get("database_match"):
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
                return f"vision:{image_hash}:{hint_hash}"
            
            return f"vision:{image_hash}"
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
    
    def _save_to_cache(self, cache_key: Optional[str], result: Dict[str, Any]) -> None:
        """Save result to Redis cache (24h TTL)"""
        if not cache_key or not self.redis_client:
            return
        
        try:
            # Don't cache errors or uncertain results
            if not result.get("is_food") or result.get("needs_retry"):
                return
            
            # Remove non-cacheable fields
            cache_data = {k: v for k, v in result.items() 
                         if k not in ["processing_time_ms", "from_cache"]}
            
            self.redis_client.setex(
                cache_key,
                86400,  # 24 hours
                json.dumps(cache_data, ensure_ascii=False)
            )
            logger.info(f"💾 Saved to cache: {cache_key[:40]}...")
        except Exception as e:
            logger.warning(f"⚠️ Cache save failed: {e}")


# Singleton instance
vision_service = VisionService()
