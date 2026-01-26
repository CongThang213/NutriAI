"""
NutriAI - Food Serving Seed Generator v1.0
Logic: Nạp serving cho toàn bộ foods dựa theo category
"""

import sys
from pathlib import Path
from decimal import Decimal
from sqlalchemy import and_

# Thiết lập path để import module từ thư mục gốc
sys.path.append(str(Path(__file__).resolve().parents[1]))

from app.database import SessionLocal
from app.models.food import Food, FoodServing

db = SessionLocal()

# ==========================================
# SERVING CONFIG THEO CATEGORY
# ==========================================

SERVINGS_BY_CATEGORY = {
    "Nhóm 1": [ # Thịt và Gia cầm
        {"description": "100g", "size_g": 100, "is_default": True},
        {"description": "1 phần (150g)", "size_g": 150, "is_default": False},
        {"description": "1 lạng", "size_g": 100, "is_default": False},
    ],
    "Nhóm 2": [ # Thủy hải sản
        {"description": "100g", "size_g": 100, "is_default": True},
        {"description": "1 con trung bình", "size_g": 150, "is_default": False},
        {"description": "1 phi lê", "size_g": 120, "is_default": False},
    ],
    "Nhóm 3": [ # Ngũ cốc và Tinh bột
        {"description": "100g", "size_g": 100, "is_default": True},
        {"description": "1 bát/chén (vơi)", "size_g": 150, "is_default": False},
        {"description": "1 bát/chén (đầy)", "size_g": 200, "is_default": False},
        {"description": "1 lát (bánh mì)", "size_g": 30, "is_default": False},
    ],
    "Nhóm 4": [ # Rau củ quả
        {"description": "100g", "size_g": 100, "is_default": True},
        {"description": "1 đĩa nhỏ", "size_g": 150, "is_default": False},
        {"description": "1 bát rau", "size_g": 100, "is_default": False},
    ],
    "Nhóm 5": [ # Trái cây
        {"description": "100g", "size_g": 100, "is_default": True},
        {"description": "1 quả trung bình", "size_g": 150, "is_default": False},
        {"description": "1 miếng", "size_g": 50, "is_default": False},
    ],
    "Nhóm 6": [ # Sữa và sản phẩm từ sữa
        {"description": "100g", "size_g": 100, "is_default": True},
        {"description": "1 hộp/hũ", "size_g": 110, "is_default": False},
        {"description": "1 ly/cốc", "size_g": 200, "is_default": False},
        {"description": "1 muỗng (thìa)", "size_g": 15, "is_default": False},
    ],
    "Nhóm 7": [ # Trứng và Các loại hạt
        {"description": "100g", "size_g": 100, "is_default": True},
        {"description": "1 quả", "size_g": 55, "is_default": False},
        {"description": "1 nắm tay (hạt)", "size_g": 30, "is_default": False},
    ],
    "Nhóm 8": [ # Gia vị và Dầu ăn
        {"description": "1 muỗng cà phê (tsp)", "size_g": 5, "is_default": True},
        {"description": "1 muỗng canh (tbsp)", "size_g": 15, "is_default": False},
        {"description": "100g", "size_g": 100, "is_default": False},
    ],
    "Nhóm 9": [ # Đồ uống
        {"description": "1 ly/cốc", "size_g": 200, "is_default": True},
        {"description": "1 lon/chai nhỏ", "size_g": 330, "is_default": False},
        {"description": "100ml", "size_g": 100, "is_default": False},
    ],
}

# Fallback nếu category không xác định
DEFAULT_SERVING = [
    {"description": "100g", "size_g": 100, "is_default": True}
]

# ==========================================
# MAIN SEED FUNCTION
# ==========================================

def seed_food_servings():
    print("=" * 70)
    print("🥣 BẮT ĐẦU NẠP DỮ LIỆU FOOD SERVINGS")
    print("-" * 70)

    count_success = 0
    count_skip = 0
    count_error = 0

    foods = db.query(Food).filter(
        Food.is_deleted == False
    ).all()

    for food in foods:
        try:
            servings_config = SERVINGS_BY_CATEGORY.get(
                food.category,
                DEFAULT_SERVING
            )

            for s in servings_config:
                # Kiểm tra serving đã tồn tại chưa
                exists = db.query(FoodServing).filter(
                    and_(
                        FoodServing.food_id == food.food_id,
                        FoodServing.description == s["description"],
                        FoodServing.is_deleted == False
                    )
                ).first()

                if exists:
                    count_skip += 1
                    continue

                new_serving = FoodServing(
                    food_id=food.food_id,
                    description=s["description"],
                    serving_size_g=Decimal(str(s["size_g"])),
                    is_default=s.get("is_default", False),
                    is_deleted=False
                )

                db.add(new_serving)
                count_success += 1

            db.commit()
            print(f"✅ {food.name_vi} → đã nạp serving")

        except Exception as e:
            db.rollback()
            print(f"❌ Lỗi tại food {food.name_vi}: {str(e)}")
            count_error += 1

    print("-" * 70)
    print(
        f"📊 TỔNG KẾT: "
        f"Thành công: {count_success} | "
        f"Bỏ qua: {count_skip} | "
        f"Lỗi: {count_error}"
    )
    print("=" * 70)

# ==========================================
# ENTRY POINT
# ==========================================

if __name__ == "__main__":
    seed_food_servings()
    db.close()
