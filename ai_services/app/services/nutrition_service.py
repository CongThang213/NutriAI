"""
Nutrition Service - Business Logic cho Nutrition Search
Kết hợp fuzzy matching với database để tìm món ăn
"""

from sqlalchemy.orm import Session
from typing import Dict, Any, Optional
import logging
import time

from app.database import Food
from app.services.fuzzy_matcher import vietnamese_matcher, get_dynamic_threshold, SearchLogger

logger = logging.getLogger(__name__)


class NutritionService:
    """
    Service xử lý nutrition search
    
    Features:
    - Fuzzy search foods trong database
    - Return best match hoặc top K candidates
    - Timing & logging
    """
    
    def search_food(
        self,
        db: Session,
        food_name: str,
        return_top_k: bool = False,
        threshold: Optional[int] = None,  # Now optional - uses dynamic if not provided
        top_k: int = 3
    ) -> Dict[str, Any]:
        
        start_time = time.time()
        
        # Clean query
        query_clean = food_name.strip()
        if not query_clean:
            return {"matched": False, "error": "Query rỗng", "search_time_ms": 0}
        
        # Use dynamic threshold if not specified
        if threshold is None:
            threshold = get_dynamic_threshold(query_clean)
            
        # 💡 CHIÊU QUYẾT ĐỊNH: Vì ta đã có màng lọc từ khóa cực mạnh ở Bước 1 & 2
        # Ta ép threshold của Fuzzy Match xuống mức thấp (ví dụ 35) để nó linh hoạt hơn
        # cho phép lệch các chữ như "cuộn", "chiên", "xào"...
        working_threshold = min(threshold, 35)
        
        try:
            logger.info(
                f"🔍 Searching for: '{query_clean}' "
                f"(top_k={return_top_k}, orig_threshold={threshold}, working_threshold={working_threshold})"
            )
            
            # === BƯỚC 1: XỬ LÝ TỪ KHÓA ===
            # Loại bỏ các từ vô nghĩa hoặc quá ngắn
            words = [w for w in query_clean.split() if len(w) >= 2]
            if not words: words = [query_clean]

            # --- CHIÊU 1: TÌM KIẾM CẬY MẠNH (AND logic) ---
            # Tìm những món chứa TẤT CẢ các từ (không cần đúng thứ tự)
            # Ví dụ: "Bò", "Lá", "Lốt" -> Tìm món có cả 3 chữ này
            strict_filters = [Food.name_vi.ilike(f"%{w}%") for w in words]
            foods = db.query(Food).filter(Food.is_deleted == False).filter(and_(*strict_filters)).all()

            # --- CHIÊU 2: TÌM KIẾM MỞ RỘNG (Fallback OR logic) ---
            # Nếu tìm chặt không ra, mới tìm món chứa ít nhất 1 từ
            if not foods:
                loose_filters = [Food.name_vi.ilike(f"%{w}%") for w in words]
                foods = db.query(Food).filter(Food.is_deleted == False).filter(or_(*loose_filters)).limit(50).all()
            
            if not foods:
                return {
                    "matched": False, 
                    "message": f"Không tìm thấy món '{query_clean}'", 
                    "search_time_ms": int((time.time() - start_time) * 1000)
                }
            
            # === BƯỚC 2: Prepare candidates & Lọc từ khóa ===
            candidates = []
            query_words_set = set(w.lower() for w in words)

            for food in foods:
                name_lower = food.name_vi.lower()
                combined_name = food.name_vi + (f" / {food.name_en}" if food.name_en else "")
                
                # Tính độ khớp từ khóa thực tế
                match_count = sum(1 for w in query_words_set if w in name_lower)
                # Ưu tiên những món khớp nhiều từ khóa hơn
                relevance_score = match_count / len(query_words_set) if query_words_set else 0
                
                if relevance_score >= 0.4: # Khớp 40% từ khóa là đủ để cân nhắc
                    candidates.append((combined_name, food))
            
            # === BƯỚC 3: Fuzzy search ===
            if return_top_k:
                matches = vietnamese_matcher.get_top_matches(
                    query=query_clean,
                    candidates=candidates,
                    top_k=top_k,
                    threshold=working_threshold 
                )
                
                search_time_ms = int((time.time() - start_time) * 1000)
                if matches:
                    return {
                        "matched": True,
                        "candidates": [{"food": f.to_dict(), "similarity_score": round(s, 1), "matched_name": n} for f, s, n in matches],
                        "search_time_ms": search_time_ms
                    }
            else:
                match = vietnamese_matcher.find_best_match(
                    query=query_clean,
                    candidates=candidates,
                    threshold=working_threshold
                )
                
                search_time_ms = int((time.time() - start_time) * 1000)
                if match:
                    food, score, name = match
                    return {
                        "matched": True,
                        "food": food.to_dict(),
                        "similarity_score": round(score, 1),
                        "matched_name": name,
                        "search_time_ms": search_time_ms
                    }

            return {
                "matched": False, 
                "message": "Không tìm thấy kết quả phù hợp nhất", 
                "search_time_ms": int((time.time() - start_time) * 1000)
            }

        except Exception as e:
            logger.error(f"❌ Search error: {str(e)}", exc_info=True)
            return {"matched": False, "error": str(e), "search_time_ms": 0}
    
    def get_food_by_id(
        self,
        db: Session,
        food_id: str
    ) -> Optional[Dict[str, Any]]:
        """
        Lấy thông tin món ăn theo ID
        
        Args:
            db: Database session
            food_id: UUID của món ăn
        
        Returns:
            Food dict hoặc None
        """
        try:
            from uuid import UUID
            
            food = db.query(Food).filter(
                Food.food_id == UUID(food_id),
                Food.is_deleted == False
            ).first()
            
            if food:
                return food.to_dict()
            else:
                return None
        
        except Exception as e:
            logger.error(f"❌ Error getting food by ID: {str(e)}")
            return None
    
    def calculate_nutrition_for_portion(
        self,
        food_dict: Dict[str, Any],
        portion_grams: float
    ) -> Dict[str, Any]:
        """
        Tính nutrition cho portion cụ thể
        
        Args:
            food_dict: Food data (từ to_dict())
            portion_grams: Khối lượng món ăn (grams)
        
        Returns:
            Nutrition values scaled cho portion
        """
        try:
            nutrition = food_dict["nutrition"]
            serving_size = nutrition.get("serving_size_g", 100)
            
            # Scale factor
            scale = portion_grams / serving_size
            
            # Calculate scaled nutrition
            scaled_nutrition = {
                "portion_grams": round(portion_grams, 1),
                "calories": round(nutrition["calories_per_100g"] * scale, 1),
                "protein_g": round(nutrition["protein_per_100g"] * scale, 1),
                "carbs_g": round(nutrition["carbs_per_100g"] * scale, 1),
                "fat_g": round(nutrition["fat_per_100g"] * scale, 1),
                "fiber_g": round(nutrition["fiber_per_100g"] * scale, 1),
                "sugar_g": round(nutrition["sugar_per_100g"] * scale, 1),
                "sodium_mg": round(nutrition["sodium_per_100g"] * scale, 1)
            }
            
            return scaled_nutrition
        
        except Exception as e:
            logger.error(f"❌ Error calculating nutrition: {str(e)}")
            return {}


# Singleton instance
nutrition_service = NutritionService()