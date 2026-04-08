"""
Seed additional recipes and recipe ingredients (batch 3 - 20 recipes).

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


RECIPES_BATCH_3 = [
    {
        "name_vi": "Cơm gạo lứt ức gà và bông cải",
        "name_en": "Brown Rice Chicken and Broccoli Bowl",
        "category": "Healthy",
        "cuisine_type": "vietnamese",
        "servings": 2,
        "prep": 12,
        "cook": 18,
        "difficulty": "easy",
        "tags": ["high-protein", "balanced"],
        "ingredients": [
            {"food_name_vi": "Cơm gạo lứt chín", "qty": 300, "unit": "g"},
            {"food_name_vi": "Ức gà luộc", "qty": 240, "unit": "g"},
            {"food_name_vi": "Bông cải xanh", "qty": 150, "unit": "g"},
        ],
    },
    {
        "name_vi": "Cá hồi phi lê áp chảo với cải thìa",
        "name_en": "Pan-seared Salmon with Bok Choy",
        "category": "Balanced",
        "cuisine_type": "asian",
        "servings": 2,
        "prep": 10,
        "cook": 15,
        "difficulty": "easy",
        "tags": ["omega-3", "high-protein"],
        "ingredients": [
            {"food_name_vi": "Cá hồi phi lê", "qty": 240, "unit": "g"},
            {"food_name_vi": "Cải thìa", "qty": 200, "unit": "g"},
            {"food_name_vi": "Cà rốt", "qty": 80, "unit": "g"},
        ],
    },
    {
        "name_vi": "Bún gạo lứt cá basa nấm đông cô",
        "name_en": "Brown Rice Noodles with Basa and Shiitake",
        "category": "Healthy",
        "cuisine_type": "vietnamese",
        "servings": 2,
        "prep": 15,
        "cook": 12,
        "difficulty": "easy",
        "tags": ["low-fat", "seafood"],
        "ingredients": [
            {"food_name_vi": "Bún gạo lứt chín", "qty": 360, "unit": "g"},
            {"food_name_vi": "Cá basa phi lê", "qty": 260, "unit": "g"},
            {"food_name_vi": "Nấm đông cô tươi", "qty": 120, "unit": "g"},
        ],
    },
    {
        "name_vi": "Salad cá ngừ dưa leo sữa chua",
        "name_en": "Tuna Cucumber Yogurt Salad",
        "category": "Salad",
        "cuisine_type": "global",
        "servings": 2,
        "prep": 10,
        "cook": 0,
        "difficulty": "easy",
        "tags": ["quick-meal", "high-protein"],
        "ingredients": [
            {"food_name_vi": "Cá ngừ ngâm nước", "qty": 180, "unit": "g"},
            {"food_name_vi": "Dưa leo", "qty": 250, "unit": "g"},
            {"food_name_vi": "Sữa chua không đường", "qty": 120, "unit": "g"},
        ],
    },
    {
        "name_vi": "Canh bí đỏ thịt bò nạc",
        "name_en": "Pumpkin Lean Beef Soup",
        "category": "Soup",
        "cuisine_type": "vietnamese",
        "servings": 3,
        "prep": 12,
        "cook": 20,
        "difficulty": "easy",
        "tags": ["warm", "high-protein"],
        "ingredients": [
            {"food_name_vi": "Bí đỏ hấp", "qty": 450, "unit": "g"},
            {"food_name_vi": "Thịt bò nạc luộc", "qty": 240, "unit": "g"},
            {"food_name_vi": "Rau dền", "qty": 120, "unit": "g"},
        ],
    },
    {
        "name_vi": "Cơm trắng cá rô phi rau dền",
        "name_en": "Tilapia Rice with Amaranth",
        "category": "Balanced",
        "cuisine_type": "vietnamese",
        "servings": 2,
        "prep": 10,
        "cook": 18,
        "difficulty": "easy",
        "tags": ["daily-meal", "protein"],
        "ingredients": [
            {"food_name_vi": "Cơm trắng", "qty": 300, "unit": "g"},
            {"food_name_vi": "Cá rô phi phi lê", "qty": 260, "unit": "g"},
            {"food_name_vi": "Rau dền", "qty": 140, "unit": "g"},
        ],
    },
    {
        "name_vi": "Đậu hũ non sốt cà chua cải ngọt",
        "name_en": "Silken Tofu Tomato with Choy Sum",
        "category": "Vegetarian",
        "cuisine_type": "vietnamese",
        "servings": 2,
        "prep": 10,
        "cook": 12,
        "difficulty": "easy",
        "tags": ["vegetarian", "light"],
        "ingredients": [
            {"food_name_vi": "Đậu hũ non", "qty": 300, "unit": "g"},
            {"food_name_vi": "Cà chua", "qty": 180, "unit": "g"},
            {"food_name_vi": "Cải ngọt", "qty": 120, "unit": "g"},
        ],
    },
    {
        "name_vi": "Trứng gà luộc khoai tây cải thảo",
        "name_en": "Boiled Egg Potato Napa Cabbage Plate",
        "category": "Balanced",
        "cuisine_type": "global",
        "servings": 2,
        "prep": 10,
        "cook": 15,
        "difficulty": "easy",
        "tags": ["simple", "meal-prep"],
        "ingredients": [
            {"food_name_vi": "Trứng gà luộc", "qty": 220, "unit": "g"},
            {"food_name_vi": "Khoai tây luộc", "qty": 260, "unit": "g"},
            {"food_name_vi": "Cải thảo", "qty": 180, "unit": "g"},
        ],
    },
    {
        "name_vi": "Bò nạc xào cải thìa ăn kèm cơm gạo lứt",
        "name_en": "Lean Beef Bok Choy with Brown Rice",
        "category": "Healthy",
        "cuisine_type": "asian",
        "servings": 2,
        "prep": 12,
        "cook": 12,
        "difficulty": "medium",
        "tags": ["high-protein", "balanced"],
        "ingredients": [
            {"food_name_vi": "Thịt bò nạc luộc", "qty": 240, "unit": "g"},
            {"food_name_vi": "Cải thìa", "qty": 180, "unit": "g"},
            {"food_name_vi": "Cơm gạo lứt chín", "qty": 280, "unit": "g"},
        ],
    },
    {
        "name_vi": "Đậu đỏ bí đỏ bữa nhẹ",
        "name_en": "Red Beans Pumpkin Light Bowl",
        "category": "Snack",
        "cuisine_type": "fusion",
        "servings": 2,
        "prep": 8,
        "cook": 0,
        "difficulty": "easy",
        "tags": ["snack", "carb"],
        "ingredients": [
            {"food_name_vi": "Đậu đỏ nấu chín", "qty": 240, "unit": "g"},
            {"food_name_vi": "Bí đỏ hấp", "qty": 260, "unit": "g"},
            {"food_name_vi": "Sữa chua không đường", "qty": 120, "unit": "g"},
        ],
    },
    {
        "name_vi": "Cá basa hấp cải thảo",
        "name_en": "Steamed Basa with Napa Cabbage",
        "category": "Healthy",
        "cuisine_type": "vietnamese",
        "servings": 2,
        "prep": 10,
        "cook": 15,
        "difficulty": "easy",
        "tags": ["steam", "low-fat"],
        "ingredients": [
            {"food_name_vi": "Cá basa phi lê", "qty": 260, "unit": "g"},
            {"food_name_vi": "Cải thảo", "qty": 220, "unit": "g"},
            {"food_name_vi": "Cà rốt", "qty": 80, "unit": "g"},
        ],
    },
    {
        "name_vi": "Ức gà trộn táo xanh dưa leo",
        "name_en": "Chicken Green Apple Cucumber Salad",
        "category": "Salad",
        "cuisine_type": "fusion",
        "servings": 2,
        "prep": 12,
        "cook": 0,
        "difficulty": "easy",
        "tags": ["high-protein", "refreshing"],
        "ingredients": [
            {"food_name_vi": "Ức gà luộc", "qty": 220, "unit": "g"},
            {"food_name_vi": "Táo xanh", "qty": 180, "unit": "g"},
            {"food_name_vi": "Dưa leo", "qty": 220, "unit": "g"},
        ],
    },
    {
        "name_vi": "Cơm gạo lứt đậu hũ non rau dền",
        "name_en": "Brown Rice with Silken Tofu and Amaranth",
        "category": "Vegetarian",
        "cuisine_type": "vietnamese",
        "servings": 2,
        "prep": 10,
        "cook": 12,
        "difficulty": "easy",
        "tags": ["vegetarian", "balanced"],
        "ingredients": [
            {"food_name_vi": "Cơm gạo lứt chín", "qty": 300, "unit": "g"},
            {"food_name_vi": "Đậu hũ non", "qty": 260, "unit": "g"},
            {"food_name_vi": "Rau dền", "qty": 160, "unit": "g"},
        ],
    },
    {
        "name_vi": "Cá hồi nướng khoai tây đậu que",
        "name_en": "Baked Salmon with Potato and Green Beans",
        "category": "Balanced",
        "cuisine_type": "global",
        "servings": 2,
        "prep": 12,
        "cook": 18,
        "difficulty": "medium",
        "tags": ["omega-3", "meal-prep"],
        "ingredients": [
            {"food_name_vi": "Cá hồi phi lê", "qty": 240, "unit": "g"},
            {"food_name_vi": "Khoai tây luộc", "qty": 280, "unit": "g"},
            {"food_name_vi": "Đậu que", "qty": 160, "unit": "g"},
        ],
    },
    {
        "name_vi": "Cơm gạo lứt cá ngừ dưa leo",
        "name_en": "Brown Rice Tuna Cucumber Bowl",
        "category": "Healthy",
        "cuisine_type": "fusion",
        "servings": 2,
        "prep": 10,
        "cook": 0,
        "difficulty": "easy",
        "tags": ["quick-meal", "protein"],
        "ingredients": [
            {"food_name_vi": "Cơm gạo lứt chín", "qty": 300, "unit": "g"},
            {"food_name_vi": "Cá ngừ ngâm nước", "qty": 180, "unit": "g"},
            {"food_name_vi": "Dưa leo", "qty": 200, "unit": "g"},
        ],
    },
    {
        "name_vi": "Canh cải ngọt đậu hũ non bò nạc",
        "name_en": "Choy Sum Tofu Lean Beef Soup",
        "category": "Soup",
        "cuisine_type": "vietnamese",
        "servings": 3,
        "prep": 12,
        "cook": 15,
        "difficulty": "easy",
        "tags": ["warm", "high-protein"],
        "ingredients": [
            {"food_name_vi": "Cải ngọt", "qty": 220, "unit": "g"},
            {"food_name_vi": "Đậu hũ non", "qty": 260, "unit": "g"},
            {"food_name_vi": "Thịt bò nạc luộc", "qty": 220, "unit": "g"},
        ],
    },
    {
        "name_vi": "Salad trứng luộc cải thìa cà chua",
        "name_en": "Boiled Egg Bok Choy Tomato Salad",
        "category": "Salad",
        "cuisine_type": "fusion",
        "servings": 2,
        "prep": 10,
        "cook": 0,
        "difficulty": "easy",
        "tags": ["simple", "protein"],
        "ingredients": [
            {"food_name_vi": "Trứng gà luộc", "qty": 200, "unit": "g"},
            {"food_name_vi": "Cải thìa", "qty": 180, "unit": "g"},
            {"food_name_vi": "Cà chua", "qty": 180, "unit": "g"},
        ],
    },
    {
        "name_vi": "Cơm trắng ức gà luộc cà rốt",
        "name_en": "White Rice with Boiled Chicken and Carrot",
        "category": "Balanced",
        "cuisine_type": "vietnamese",
        "servings": 2,
        "prep": 8,
        "cook": 12,
        "difficulty": "easy",
        "tags": ["daily-meal", "protein"],
        "ingredients": [
            {"food_name_vi": "Cơm trắng", "qty": 320, "unit": "g"},
            {"food_name_vi": "Ức gà luộc", "qty": 220, "unit": "g"},
            {"food_name_vi": "Cà rốt", "qty": 140, "unit": "g"},
        ],
    },
    {
        "name_vi": "Bún gạo lứt đậu hũ cà chua",
        "name_en": "Brown Rice Noodles with Tofu and Tomato",
        "category": "Vegetarian",
        "cuisine_type": "vietnamese",
        "servings": 2,
        "prep": 10,
        "cook": 10,
        "difficulty": "easy",
        "tags": ["vegetarian", "light"],
        "ingredients": [
            {"food_name_vi": "Bún gạo lứt chín", "qty": 340, "unit": "g"},
            {"food_name_vi": "Đậu hũ non", "qty": 260, "unit": "g"},
            {"food_name_vi": "Cà chua", "qty": 180, "unit": "g"},
        ],
    },
    {
        "name_vi": "Cá rô phi áp chảo cải ngọt đậu que",
        "name_en": "Pan-seared Tilapia with Choy Sum and Green Beans",
        "category": "Healthy",
        "cuisine_type": "asian",
        "servings": 2,
        "prep": 10,
        "cook": 14,
        "difficulty": "easy",
        "tags": ["high-protein", "low-fat"],
        "ingredients": [
            {"food_name_vi": "Cá rô phi phi lê", "qty": 260, "unit": "g"},
            {"food_name_vi": "Cải ngọt", "qty": 180, "unit": "g"},
            {"food_name_vi": "Đậu que", "qty": 150, "unit": "g"},
        ],
    },
]


def _build_instructions(name_vi: str) -> tuple[str, list[dict]]:
    steps = [
        {"step": 1, "text": "Chuẩn bị và sơ chế nguyên liệu theo định lượng."},
        {"step": 2, "text": "Chế biến nguyên liệu chính, sau đó hoàn thiện món cùng rau/carb đi kèm."},
        {"step": 3, "text": f"Trình bày và dùng nóng món {name_vi}."},
    ]
    return "Thực hiện theo các bước dưới đây.", steps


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


def seed_batch_3() -> None:
    db = SessionLocal()
    created = 0
    updated = 0
    skipped = 0

    try:
        for data in RECIPES_BATCH_3:
            recipe = db.query(Recipe).filter(Recipe.name_vi == data["name_vi"]).first()
            is_new = recipe is None
            instructions, instruction_steps = _build_instructions(data["name_vi"])

            if is_new:
                recipe = Recipe(
                    name_vi=data["name_vi"],
                    name_en=data["name_en"],
                    description=f"Món {data['name_vi']} cân bằng theo mục tiêu dinh dưỡng.",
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
                recipe.description = f"Món {data['name_vi']} cân bằng theo mục tiêu dinh dưỡng."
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
            for idx, ing in enumerate(data["ingredients"], start=1):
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
                        notes=None,
                        order_index=idx,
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
            print(f"✅ Seeded recipe: {recipe.name_vi}")

        print("=" * 70)
        print(f"Done batch 3 recipes: created={created}, updated={updated}, skipped={skipped}")
        print("=" * 70)
    finally:
        db.close()


if __name__ == "__main__":
    seed_batch_3()
