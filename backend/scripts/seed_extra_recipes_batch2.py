"""
Seed additional recipes and recipe ingredients (batch 2).

This script is idempotent:
- Upserts recipes by `name_vi`
- Replaces recipe ingredients for seeded recipes
- Recalculates per-serving nutrition from linked foods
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


RECIPES_BATCH_2 = [
    {
        "name_vi": "Ức gà luộc cơm gạo lứt rau luộc",
        "name_en": "Boiled Chicken Brown Rice Plate",
        "category": "Healthy",
        "cuisine_type": "vietnamese",
        "servings": 2,
        "prep": 15,
        "cook": 20,
        "difficulty": "easy",
        "tags": ["high-protein", "balanced"],
        "ingredients": [
            {"food_name_vi": "Ức gà luộc", "qty": 240, "unit": "g"},
            {"food_name_vi": "Cơm gạo lứt chín", "qty": 300, "unit": "g"},
            {"food_name_vi": "Đậu que", "qty": 120, "unit": "g"},
            {"food_name_vi": "Cải thìa", "qty": 120, "unit": "g"},
        ],
    },
    {
        "name_vi": "Cá hồi áp chảo khoai tây luộc",
        "name_en": "Pan-seared Salmon with Boiled Potato",
        "category": "Balanced",
        "cuisine_type": "global",
        "servings": 2,
        "prep": 10,
        "cook": 20,
        "difficulty": "easy",
        "tags": ["omega-3", "high-protein"],
        "ingredients": [
            {"food_name_vi": "Cá hồi phi lê", "qty": 240, "unit": "g"},
            {"food_name_vi": "Khoai tây luộc", "qty": 300, "unit": "g"},
            {"food_name_vi": "Đậu que", "qty": 100, "unit": "g"},
        ],
    },
    {
        "name_vi": "Bún gạo lứt tôm nấm",
        "name_en": "Brown Rice Noodles with Shrimp and Shiitake",
        "category": "Healthy",
        "cuisine_type": "vietnamese",
        "servings": 2,
        "prep": 15,
        "cook": 12,
        "difficulty": "easy",
        "tags": ["low-fat", "seafood"],
        "ingredients": [
            {"food_name_vi": "Bún gạo lứt chín", "qty": 360, "unit": "g"},
            {"food_name_vi": "Tôm bóc vỏ", "qty": 220, "unit": "g"},
            {"food_name_vi": "Nấm đông cô tươi", "qty": 120, "unit": "g"},
            {"food_name_vi": "Cải thìa", "qty": 80, "unit": "g"},
        ],
    },
    {
        "name_vi": "Canh bí đỏ tôm",
        "name_en": "Shrimp Pumpkin Soup",
        "category": "Soup",
        "cuisine_type": "vietnamese",
        "servings": 3,
        "prep": 15,
        "cook": 18,
        "difficulty": "easy",
        "tags": ["light-dinner", "vitamin-a"],
        "ingredients": [
            {"food_name_vi": "Bí đỏ hấp", "qty": 450, "unit": "g"},
            {"food_name_vi": "Tôm bóc vỏ", "qty": 200, "unit": "g"},
            {"food_name_vi": "Rau dền", "qty": 120, "unit": "g"},
        ],
    },
    {
        "name_vi": "Salad cá ngừ dưa leo táo xanh",
        "name_en": "Tuna Cucumber Green Apple Salad",
        "category": "Salad",
        "cuisine_type": "global",
        "servings": 2,
        "prep": 12,
        "cook": 0,
        "difficulty": "easy",
        "tags": ["quick-meal", "high-protein"],
        "ingredients": [
            {"food_name_vi": "Cá ngừ ngâm nước", "qty": 180, "unit": "g"},
            {"food_name_vi": "Dưa leo", "qty": 250, "unit": "g"},
            {"food_name_vi": "Táo xanh", "qty": 180, "unit": "g"},
            {"food_name_vi": "Sữa chua không đường", "qty": 120, "unit": "g"},
        ],
    },
    {
        "name_vi": "Cơm bò nạc rau xào",
        "name_en": "Lean Beef Rice Bowl",
        "category": "Balanced",
        "cuisine_type": "vietnamese",
        "servings": 2,
        "prep": 15,
        "cook": 15,
        "difficulty": "medium",
        "tags": ["high-protein", "muscle-gain"],
        "ingredients": [
            {"food_name_vi": "Thịt bò nạc luộc", "qty": 240, "unit": "g"},
            {"food_name_vi": "Cơm gạo lứt chín", "qty": 300, "unit": "g"},
            {"food_name_vi": "Cải thìa", "qty": 150, "unit": "g"},
        ],
    },
    {
        "name_vi": "Đậu đỏ sữa chua táo xanh",
        "name_en": "Red Beans Yogurt Green Apple Bowl",
        "category": "Snack",
        "cuisine_type": "fusion",
        "servings": 2,
        "prep": 10,
        "cook": 0,
        "difficulty": "easy",
        "tags": ["high-fiber-feel", "snack"],
        "ingredients": [
            {"food_name_vi": "Đậu đỏ nấu chín", "qty": 250, "unit": "g"},
            {"food_name_vi": "Sữa chua không đường", "qty": 200, "unit": "g"},
            {"food_name_vi": "Táo xanh", "qty": 180, "unit": "g"},
        ],
    },
    {
        "name_vi": "Cá rô phi hấp nấm cải thìa",
        "name_en": "Steamed Tilapia with Mushroom and Bok Choy",
        "category": "Healthy",
        "cuisine_type": "asian",
        "servings": 2,
        "prep": 12,
        "cook": 18,
        "difficulty": "easy",
        "tags": ["low-fat", "high-protein"],
        "ingredients": [
            {"food_name_vi": "Cá rô phi phi lê", "qty": 260, "unit": "g"},
            {"food_name_vi": "Nấm đông cô tươi", "qty": 120, "unit": "g"},
            {"food_name_vi": "Cải thìa", "qty": 150, "unit": "g"},
        ],
    },
]


def _build_instructions(name_vi: str) -> tuple[str, list[dict]]:
    steps = [
        {"step": 1, "text": "Sơ chế nguyên liệu và chuẩn bị theo định lượng."},
        {"step": 2, "text": "Chế biến theo phương pháp phù hợp để giữ dinh dưỡng."},
        {"step": 3, "text": f"Nêm nếm vừa vị và hoàn thiện món {name_vi}."},
    ]
    return "Thực hiện theo các bước bên dưới.", steps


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


def seed_batch_2() -> None:
    db = SessionLocal()
    created = 0
    updated = 0
    skipped = 0

    try:
        for data in RECIPES_BATCH_2:
            recipe = db.query(Recipe).filter(Recipe.name_vi == data["name_vi"]).first()
            is_new = recipe is None

            instructions, instruction_steps = _build_instructions(data["name_vi"])

            if is_new:
                recipe = Recipe(
                    name_vi=data["name_vi"],
                    name_en=data["name_en"],
                    description=f"Món {data['name_vi']} cân bằng dinh dưỡng.",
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
            recipe_with_ingredients = (
                db.query(Recipe)
                .filter(Recipe.recipe_id == recipe.recipe_id)
                .first()
            )
            nutrition = _per_serving_nutrition(recipe_with_ingredients.ingredients, recipe.servings)
            recipe.calories_per_serving = nutrition["calories"]
            recipe.protein_per_serving = nutrition["protein"]
            recipe.carbs_per_serving = nutrition["carbs"]
            recipe.fat_per_serving = nutrition["fat"]

            db.commit()
            print(f"✅ Seeded recipe: {recipe.name_vi}")

        print("=" * 70)
        print(f"Done batch 2 recipes: created={created}, updated={updated}, skipped={skipped}")
        print("=" * 70)
    finally:
        db.close()


if __name__ == "__main__":
    seed_batch_2()
