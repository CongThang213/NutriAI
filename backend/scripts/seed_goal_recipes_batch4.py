"""
Seed goal-based recipes (batch 4):
- 20 recipes for each goal: lose_weight, maintain, gain_weight, build_muscle
- Total: 80 recipes

Idempotent behavior:
- Upsert recipes by name_vi
- Replace recipe ingredients for each seeded recipe
- Recalculate per-serving calories/protein/carbs/fat from foods table
"""

from __future__ import annotations

import sys
from decimal import Decimal
from pathlib import Path

from sqlalchemy import and_

sys.path.append(str(Path(__file__).resolve().parents[1]))

from app.database import SessionLocal
from app.models.food import Food
from app.models.recipe import Recipe, RecipeIngredient


def d(value: float | int | str) -> Decimal:
    return Decimal(str(value))


PROTEINS_LEAN = [
    "Ức gà luộc",
    "Cá rô phi phi lê",
    "Cá basa phi lê",
    "Cá ngừ ngâm nước",
    "Thịt bò nạc luộc",
    "Đậu hũ non",
    "Trứng gà luộc",
]

PROTEINS_FAT = [
    "Cá hồi phi lê",
    "Thịt bò nạc luộc",
    "Trứng gà luộc",
    "Đậu hũ non",
]

CARBS = [
    "Cơm gạo lứt chín",
    "Bún gạo lứt chín",
    "Khoai tây luộc",
    "Bí đỏ hấp",
    "Đậu đỏ nấu chín",
    "Cơm trắng",
]

VEGETABLES = [
    "Cải thìa",
    "Cải ngọt",
    "Cải thảo",
    "Bông cải xanh",
    "Đậu que",
    "Rau dền",
    "Cà chua",
    "Dưa leo",
    "Nấm đông cô tươi",
    "Cà rốt",
]

GOAL_NAMES = {
    "lose_weight": [
        "Giảm cân 01: Gà luộc rau xanh",
        "Giảm cân 02: Cá rô phi áp chảo nhẹ",
        "Giảm cân 03: Cá basa hấp cải thìa",
        "Giảm cân 04: Tuna salad dưa leo",
        "Giảm cân 05: Bò nạc rau xào",
        "Giảm cân 06: Đậu hũ non sốt cà",
        "Giảm cân 07: Trứng luộc bông cải",
        "Giảm cân 08: Gà luộc cải ngọt",
        "Giảm cân 09: Cá rô phi rau dền",
        "Giảm cân 10: Cá basa nấm cải",
        "Giảm cân 11: Tuna cải thảo",
        "Giảm cân 12: Bò nạc dưa leo",
        "Giảm cân 13: Đậu hũ non rau dền",
        "Giảm cân 14: Trứng luộc cà chua",
        "Giảm cân 15: Gà luộc nấm đông cô",
        "Giảm cân 16: Cá rô phi đậu que",
        "Giảm cân 17: Cá basa bông cải",
        "Giảm cân 18: Tuna cà rốt",
        "Giảm cân 19: Bò nạc cải thìa",
        "Giảm cân 20: Đậu hũ non cải ngọt",
    ],
    "maintain": [
        "Duy trì 01: Cơm gạo lứt gà luộc",
        "Duy trì 02: Bún gạo lứt cá rô phi",
        "Duy trì 03: Khoai tây cá basa",
        "Duy trì 04: Bí đỏ tuna",
        "Duy trì 05: Đậu đỏ bò nạc",
        "Duy trì 06: Cơm trắng đậu hũ",
        "Duy trì 07: Cơm gạo lứt trứng",
        "Duy trì 08: Bún gạo lứt gà",
        "Duy trì 09: Khoai tây cá rô phi",
        "Duy trì 10: Bí đỏ cá basa",
        "Duy trì 11: Đậu đỏ tuna",
        "Duy trì 12: Cơm trắng bò nạc",
        "Duy trì 13: Cơm gạo lứt đậu hũ",
        "Duy trì 14: Bún gạo lứt trứng",
        "Duy trì 15: Khoai tây gà",
        "Duy trì 16: Bí đỏ cá rô phi",
        "Duy trì 17: Đậu đỏ cá basa",
        "Duy trì 18: Cơm trắng tuna",
        "Duy trì 19: Cơm gạo lứt bò nạc",
        "Duy trì 20: Bún gạo lứt đậu hũ",
    ],
    "gain_weight": [
        "Tăng cân 01: Cơm trắng cá hồi",
        "Tăng cân 02: Cơm gạo lứt bò nạc",
        "Tăng cân 03: Bún gạo lứt trứng",
        "Tăng cân 04: Khoai tây cá hồi",
        "Tăng cân 05: Đậu đỏ bò nạc",
        "Tăng cân 06: Bí đỏ trứng",
        "Tăng cân 07: Cơm trắng đậu hũ",
        "Tăng cân 08: Cơm gạo lứt cá hồi",
        "Tăng cân 09: Bún gạo lứt bò nạc",
        "Tăng cân 10: Khoai tây trứng",
        "Tăng cân 11: Đậu đỏ cá hồi",
        "Tăng cân 12: Bí đỏ bò nạc",
        "Tăng cân 13: Cơm trắng trứng",
        "Tăng cân 14: Cơm gạo lứt đậu hũ",
        "Tăng cân 15: Bún gạo lứt cá hồi",
        "Tăng cân 16: Khoai tây bò nạc",
        "Tăng cân 17: Đậu đỏ trứng",
        "Tăng cân 18: Bí đỏ đậu hũ",
        "Tăng cân 19: Cơm trắng bò nạc",
        "Tăng cân 20: Cơm gạo lứt trứng",
    ],
    "build_muscle": [
        "Tăng cơ 01: Gà luộc cơm gạo lứt",
        "Tăng cơ 02: Cá rô phi khoai tây",
        "Tăng cơ 03: Tuna cơm trắng",
        "Tăng cơ 04: Bò nạc bún gạo lứt",
        "Tăng cơ 05: Cá basa cơm gạo lứt",
        "Tăng cơ 06: Gà luộc khoai tây",
        "Tăng cơ 07: Cá rô phi cơm trắng",
        "Tăng cơ 08: Tuna bí đỏ",
        "Tăng cơ 09: Bò nạc cơm gạo lứt",
        "Tăng cơ 10: Cá basa bún gạo lứt",
        "Tăng cơ 11: Gà luộc cơm trắng",
        "Tăng cơ 12: Cá rô phi bí đỏ",
        "Tăng cơ 13: Tuna cơm gạo lứt",
        "Tăng cơ 14: Bò nạc khoai tây",
        "Tăng cơ 15: Cá basa cơm trắng",
        "Tăng cơ 16: Gà luộc bún gạo lứt",
        "Tăng cơ 17: Cá rô phi cơm gạo lứt",
        "Tăng cơ 18: Tuna khoai tây",
        "Tăng cơ 19: Bò nạc cơm trắng",
        "Tăng cơ 20: Cá basa bí đỏ",
    ],
}


GOAL_PROFILES = {
    "lose_weight": {
        "label_vi": "Giảm cân",
        "meal_hint": "Ưu tiên bữa tối nhẹ và kiểm soát tinh bột",
        "macro_hint": "Protein cao, carb vừa phải, fat thấp-vừa",
    },
    "maintain": {
        "label_vi": "Duy trì",
        "meal_hint": "Cân bằng 3 nhóm chất cho bữa chính",
        "macro_hint": "Protein-cab-fat cân bằng",
    },
    "gain_weight": {
        "label_vi": "Tăng cân",
        "meal_hint": "Tăng năng lượng sạch từ carb phức và protein",
        "macro_hint": "Carb cao hơn, đủ protein, fat vừa",
    },
    "build_muscle": {
        "label_vi": "Tăng cơ",
        "meal_hint": "Phù hợp bữa trước/sau tập",
        "macro_hint": "Protein cao, carb trung bình-cao",
    },
}


def _build_recipe_payload(goal: str, idx: int, name_vi: str) -> dict:
    veg1 = VEGETABLES[idx % len(VEGETABLES)]
    veg2 = VEGETABLES[(idx + 3) % len(VEGETABLES)]

    if goal == "lose_weight":
        protein = PROTEINS_LEAN[idx % len(PROTEINS_LEAN)]
        ingredients = [
            {"food_name_vi": protein, "qty": 240, "unit": "g", "notes": "Đạm chính ít béo"},
            {"food_name_vi": veg1, "qty": 200, "unit": "g", "notes": "Rau chính tạo no"},
            {"food_name_vi": veg2, "qty": 120, "unit": "g", "notes": "Rau bổ sung vi chất"},
        ]
        if idx % 3 == 0:
            ingredients.append(
                {
                    "food_name_vi": "Cơm gạo lứt chín",
                    "qty": 90,
                    "unit": "g",
                    "notes": "Tinh bột kiểm soát khẩu phần",
                }
            )
        category = "Healthy"

    elif goal == "maintain":
        protein = PROTEINS_LEAN[idx % len(PROTEINS_LEAN)]
        carb = CARBS[idx % len(CARBS)]
        ingredients = [
            {"food_name_vi": protein, "qty": 200, "unit": "g", "notes": "Đạm duy trì cơ"},
            {"food_name_vi": carb, "qty": 200, "unit": "g", "notes": "Nguồn năng lượng chính"},
            {"food_name_vi": veg1, "qty": 160, "unit": "g", "notes": "Rau cân bằng bữa ăn"},
        ]
        category = "Balanced"

    elif goal == "gain_weight":
        protein = PROTEINS_FAT[idx % len(PROTEINS_FAT)]
        carb1 = CARBS[idx % len(CARBS)]
        carb2 = CARBS[(idx + 2) % len(CARBS)]
        ingredients = [
            {"food_name_vi": protein, "qty": 220, "unit": "g", "notes": "Đạm + fat hỗ trợ tăng năng lượng"},
            {"food_name_vi": carb1, "qty": 260, "unit": "g", "notes": "Tinh bột chính"},
            {"food_name_vi": carb2, "qty": 180, "unit": "g", "notes": "Tinh bột bổ sung"},
            {"food_name_vi": veg1, "qty": 120, "unit": "g", "notes": "Rau hỗ trợ tiêu hóa"},
        ]
        category = "Performance"

    else:  # build_muscle
        protein = PROTEINS_LEAN[idx % len(PROTEINS_LEAN)]
        carb = CARBS[idx % len(CARBS)]
        ingredients = [
            {"food_name_vi": protein, "qty": 280, "unit": "g", "notes": "Đạm cao cho phục hồi cơ"},
            {"food_name_vi": carb, "qty": 220, "unit": "g", "notes": "Bổ sung glycogen"},
            {"food_name_vi": veg1, "qty": 150, "unit": "g", "notes": "Vi chất cho phục hồi"},
            {"food_name_vi": veg2, "qty": 100, "unit": "g", "notes": "Tăng thể tích bữa ăn"},
        ]
        category = "High-Protein"

    profile = GOAL_PROFILES[goal]

    return {
        "name_vi": name_vi,
        "name_en": f"{goal.replace('_', ' ').title()} Recipe {idx + 1:02d}",
        "description": (
            f"Món thuộc nhóm {profile['label_vi']}. "
            f"Định hướng: {profile['macro_hint']}. "
            f"Gợi ý dùng: {profile['meal_hint']}."
        ),
        "category": category,
        "cuisine_type": "vietnamese",
        "servings": 2,
        "prep": 10 + (idx % 4) * 2,
        "cook": 12 + (idx % 5) * 2,
        "difficulty": "easy" if idx % 4 != 0 else "medium",
        "tags": [f"goal_{goal}", "batch4_goal_recipes"],
        "ingredients": ingredients,
    }


def _build_instructions(goal: str, name_vi: str, ingredients: list[dict]) -> tuple[str, list[dict]]:
    profile = GOAL_PROFILES[goal]
    ingredient_names = [item["food_name_vi"] for item in ingredients]
    protein_name = ingredient_names[0] if ingredient_names else "nguồn đạm"
    carb_names = [n for n in ingredient_names if n in CARBS]
    carb_text = ", ".join(carb_names) if carb_names else "nguồn tinh bột"
    veg_names = [n for n in ingredient_names if n in VEGETABLES]
    veg_text = ", ".join(veg_names) if veg_names else "rau củ"

    steps = [
        {
            "step": 1,
            "text": (
                f"Sơ chế nguyên liệu: {', '.join(ingredient_names)}; "
                "cân đúng định lượng cho mỗi khẩu phần."
            ),
        },
        {
            "step": 2,
            "text": (
                f"Chế biến phần đạm ({protein_name}) bằng hấp/luộc/áp chảo ít dầu "
                "đến khi chín hoàn toàn."
            ),
        },
        {
            "step": 3,
            "text": (
                f"Chuẩn bị phần tinh bột ({carb_text}) và rau ({veg_text}) ở mức vừa chín "
                "để giữ cấu trúc và độ ngọt tự nhiên."
            ),
        },
        {
            "step": 4,
            "text": (
                f"Chia khẩu phần theo số servings, hoàn thiện món {name_vi}. "
                f"Lưu ý mục tiêu {profile['label_vi']}: {profile['meal_hint']}."
            ),
        },
    ]
    return f"Hướng dẫn nấu món theo mục tiêu {profile['label_vi']}.", steps


def _per_serving_nutrition(ingredients: list[RecipeIngredient], servings: int) -> dict[str, Decimal]:
    total_cal = d(0)
    total_pro = d(0)
    total_carb = d(0)
    total_fat = d(0)

    for ri in ingredients:
        if ri.food is None:
            continue
        ratio = d(ri.quantity) / d(100)
        total_cal += d(ri.food.calories_per_100g or 0) * ratio
        total_pro += d(ri.food.protein_per_100g or 0) * ratio
        total_carb += d(ri.food.carbs_per_100g or 0) * ratio
        total_fat += d(ri.food.fat_per_100g or 0) * ratio

    divisor = d(servings if servings > 0 else 1)
    return {
        "calories": (total_cal / divisor).quantize(d("0.01")),
        "protein": (total_pro / divisor).quantize(d("0.01")),
        "carbs": (total_carb / divisor).quantize(d("0.01")),
        "fat": (total_fat / divisor).quantize(d("0.01")),
    }


def seed_goal_batch_4() -> None:
    db = SessionLocal()
    created = 0
    updated = 0
    skipped = 0

    try:
        for goal, names in GOAL_NAMES.items():
            for idx, name_vi in enumerate(names):
                data = _build_recipe_payload(goal, idx, name_vi)
                recipe = db.query(Recipe).filter(Recipe.name_vi == data["name_vi"]).first()
                is_new = recipe is None
                instructions, instruction_steps = _build_instructions(goal, data["name_vi"], data["ingredients"])

                if is_new:
                    recipe = Recipe(
                        name_vi=data["name_vi"],
                        name_en=data["name_en"],
                        description=data["description"],
                        category=data["category"],
                        cuisine_type=data["cuisine_type"],
                        prep_time_minutes=data["prep"],
                        cook_time_minutes=data["cook"],
                        servings=data["servings"],
                        difficulty_level=data["difficulty"],
                        instructions=instructions,
                        instructions_steps=instruction_steps,
                        tags=data["tags"],
                        is_public=True,
                        is_verified=True,
                        source="admin",
                    )
                    db.add(recipe)
                    db.flush()
                    created += 1
                else:
                    recipe.name_en = data["name_en"]
                    recipe.description = data["description"]
                    recipe.category = data["category"]
                    recipe.cuisine_type = data["cuisine_type"]
                    recipe.prep_time_minutes = data["prep"]
                    recipe.cook_time_minutes = data["cook"]
                    recipe.servings = data["servings"]
                    recipe.difficulty_level = data["difficulty"]
                    recipe.instructions = instructions
                    recipe.instructions_steps = instruction_steps
                    recipe.tags = data["tags"]
                    recipe.is_public = True
                    recipe.is_verified = True
                    recipe.source = "admin"
                    updated += 1

                db.query(RecipeIngredient).filter(RecipeIngredient.recipe_id == recipe.recipe_id).delete(
                    synchronize_session=False
                )

                missing_food = False
                for order_idx, ing in enumerate(data["ingredients"], start=1):
                    food = db.query(Food).filter(
                        and_(Food.name_vi == ing["food_name_vi"], Food.is_deleted.is_(False))
                    ).first()
                    if not food:
                        print(f"⚠️ Missing food for recipe '{data['name_vi']}': {ing['food_name_vi']}")
                        missing_food = True
                        break

                    db.add(
                        RecipeIngredient(
                            recipe_id=recipe.recipe_id,
                            food_id=food.food_id,
                            ingredient_name=food.name_vi,
                            quantity=d(ing["qty"]),
                            unit=ing["unit"],
                            notes=ing.get("notes"),
                            order_index=order_idx,
                        )
                    )

                if missing_food:
                    db.rollback()
                    skipped += 1
                    if is_new:
                        created -= 1
                    else:
                        updated -= 1
                    continue

                db.flush()
                persisted = db.query(Recipe).filter(Recipe.recipe_id == recipe.recipe_id).first()
                nutrition = _per_serving_nutrition(persisted.ingredients, recipe.servings)
                recipe.calories_per_serving = nutrition["calories"]
                recipe.protein_per_serving = nutrition["protein"]
                recipe.carbs_per_serving = nutrition["carbs"]
                recipe.fat_per_serving = nutrition["fat"]

                db.commit()
                print(
                    f"✅ Seeded [{goal}] {recipe.name_vi} | "
                    f"cal={nutrition['calories']} pro={nutrition['protein']} "
                    f"carb={nutrition['carbs']} fat={nutrition['fat']}"
                )

        print("=" * 70)
        print(f"Done batch 4 goal recipes: created={created}, updated={updated}, skipped={skipped}")
        print("=" * 70)
    finally:
        db.close()


if __name__ == "__main__":
    seed_goal_batch_4()
