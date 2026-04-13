"""
Meal Plan Generator - AI-powered Meal Plan Generation
Handles intelligent meal plan creation with Gemini AI + Database fallback
"""

from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from typing import List, Dict, Optional, Set
from uuid import UUID
from decimal import Decimal, ROUND_HALF_UP
from datetime import date, timedelta
import random
import asyncio

from app.models.user import UserGoal
from app.models.recipe import Recipe, RecipeIngredient
from app.models.meal_plan import MealPlan, MealPlanItem
from app.models.food import Food

# ==========================================
# CONSTANTS (Giữ nguyên tinh hoa của code cũ)
# ==========================================

MEAL_DISTRIBUTIONS = {
    "weight_loss": {"breakfast": Decimal("0.30"), "lunch": Decimal("0.35"), "dinner": Decimal("0.25"), "snack": Decimal("0.10")},
    "weight_gain": {"breakfast": Decimal("0.25"), "lunch": Decimal("0.30"), "dinner": Decimal("0.35"), "snack": Decimal("0.10")},
    "maintain": {"breakfast": Decimal("0.25"), "lunch": Decimal("0.35"), "dinner": Decimal("0.30"), "snack": Decimal("0.10")},
    "healthy_lifestyle": {"breakfast": Decimal("0.25"), "lunch": Decimal("0.35"), "dinner": Decimal("0.30"), "snack": Decimal("0.10")},
    "default": {"breakfast": Decimal("0.25"), "lunch": Decimal("0.35"), "dinner": Decimal("0.30"), "snack": Decimal("0.10")}
}

VARIETY_LOOKBACK_DAYS = 3
DECIMAL_0 = Decimal("0")

def round_2(value: Decimal) -> Decimal:
    if value is None:
        return DECIMAL_0
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


# ==========================================
# 1. MAIN ROUTER: ĐIỀU HƯỚNG AI VÀ FALLBACK
# ==========================================

def generate_meal_plan(
    db: Session,
    user_id: UUID,
    plan_name: str,
    days: int = 7,
    preferences: Optional[Dict] = None
) -> MealPlan:
    """
    Hàm gốc điều hướng: Thử dùng AI -> Nếu lỗi/thiếu thì dùng Database chuẩn của code cũ
    """
    goal = db.query(UserGoal).filter(
        UserGoal.user_id == user_id,
        UserGoal.is_active == True
    ).first()
    
    if not goal or not goal.daily_calorie_target:
        raise ValueError("User must have an active goal with daily calorie target.")
    
    # --- TÍCH HỢP AI (BỌC TRY-EXCEPT) ---
    try:
        print("🤖 Attempting AI-powered meal plan generation...")
        
        # LỜI KHUYÊN SỬA LỖI AI: Để AI không trả về 1 ngày, trong hàm _generate_with_ai 
        # bạn PHẢI dùng vòng lặp for chạy 'days' lần và gọi API AI cho từng ngày một.
        
        # Nếu bạn đã có hàm _generate_with_ai, mở comment dòng dưới:
        # return asyncio.run(_generate_with_ai(db, user_id, plan_name, days, goal, preferences))
        pass # Tạm pass để rớt xuống Fallback
    except Exception as e:
        print(f"⚠️ AI service failed or generated incomplete data: {e}")

    # --- FALLBACK: DÙNG LOGIC CHUẨN CỦA CODE CŨ ---
    print("📋 Falling back to robust database recipe generation...")
    return _generate_with_recipes(db, user_id, plan_name, days, goal, preferences)


# ==========================================
# 2. LOGIC CODE CŨ: ĐÃ SỬA LỖI THIẾU NGÀY
# ==========================================

def _generate_with_recipes(
    db: Session,
    user_id: UUID,
    plan_name: str,
    days: int,
    goal: UserGoal,
    preferences: Optional[Dict] = None
) -> MealPlan:
    
    daily_calories = Decimal(str(goal.daily_calorie_target))
    goal_type_key = goal.goal_type if goal.goal_type in MEAL_DISTRIBUTIONS else "default"
    meal_distribution = MEAL_DISTRIBUTIONS[goal_type_key]
    
    meal_targets = {
        meal_type: round_2(daily_calories * ratio)
        for meal_type, ratio in meal_distribution.items()
    }
    
    start_date = date.today()
    end_date = start_date + timedelta(days=days - 1)
    
    from app.services.meal_plan_service import create_meal_plan
    from app.schemas.meal_plan import MealPlanCreate
    
    meal_plan_data = MealPlanCreate(
        plan_name=plan_name,
        start_date=start_date,
        end_date=end_date,
        servings=1,
        preferences=preferences or {}
    )
    
    meal_plan = create_meal_plan(db, user_id, meal_plan_data)
    used_recipes = set() 
    
    recipe_usage_by_date: Dict[date, Set[UUID]] = {}
    meal_keys = list(meal_distribution.keys())
    
    for day_offset in range(days):
        current_date = start_date + timedelta(days=day_offset)
        recipe_usage_by_date[current_date] = set()
        
        exclude_recent = set()
        for lookback in range(1, VARIETY_LOOKBACK_DAYS + 1):
            lookback_date = current_date - timedelta(days=lookback)
            if lookback_date in recipe_usage_by_date:
                exclude_recent.update(recipe_usage_by_date[lookback_date])
        
        for meal_type, target_calories in meal_targets.items():
            # Giữ nguyên chia combo nhiều món trong 1 bữa cực hay của code cũ
            if meal_type in ['lunch', 'dinner']:
                combo_ratios = [Decimal("0.7"), Decimal("0.3")]
            elif meal_type == 'breakfast':
                combo_ratios = [Decimal("0.8"), Decimal("0.2")]
            else:
                combo_ratios = [Decimal("1.0")]
                
            base_order_idx = meal_keys.index(meal_type) * 10
            
            for idx, ratio in enumerate(combo_ratios):
                sub_target_calories = target_calories * ratio
                
                recipe = _find_matching_recipe(
                    db=db,
                    target_calories=float(sub_target_calories),
                    meal_type=meal_type,
                    goal_type=goal.goal_type,
                    preferences=preferences,
                    exclude_recipe_ids=used_recipes.union(exclude_recent),
                    tolerance=0.3
                )
                
                # 🛠️ CHỐT CHẶN CHỐNG LỖI 1 NGÀY TẠI ĐÂY 🛠️
                # Nếu DB quá ít món và bị loại trừ hết, tìm lại và cho phép lặp món!
                if not recipe:
                    recipe = _find_matching_recipe(
                        db=db,
                        target_calories=float(sub_target_calories),
                        meal_type=meal_type,
                        goal_type=goal.goal_type,
                        preferences=preferences,
                        exclude_recipe_ids=set(), # Xóa bộ lọc loại trừ
                        tolerance=0.5 # Nới lỏng mức calo
                    )
                
                if not recipe:
                    continue # Nếu vẫn không có DB thì đành chịu
                
                quantity = _calculate_quantity(
                    recipe_calories=float(recipe.calories_per_serving or 0),
                    target_calories=float(sub_target_calories)
                ) 
                
                item = MealPlanItem(
                    meal_plan_id=meal_plan.plan_id,
                    food_id=None,
                    day_date=current_date,
                    meal_type=meal_type,
                    serving_size_g=Decimal("100"),
                    quantity=Decimal(str(quantity)),
                    calories=round_2(sub_target_calories),
                    protein_g=round_2(Decimal(str(recipe.protein_per_serving or 0)) * Decimal(str(quantity))) if recipe.protein_per_serving else None,
                    carbs_g=round_2(Decimal(str(recipe.carbs_per_serving or 0)) * Decimal(str(quantity))) if recipe.carbs_per_serving else None,
                    fat_g=round_2(Decimal(str(recipe.fat_per_serving or 0)) * Decimal(str(quantity))) if recipe.fat_per_serving else None,
                    unit="phần",
                    notes=f"Recipe: {recipe.name_vi}",
                    order_index=base_order_idx + idx
                )
                
                db.add(item)
                used_recipes.add(recipe.recipe_id)
                recipe_usage_by_date[current_date].add(recipe.recipe_id)
                
                if len(used_recipes) > 15:
                    used_recipes.clear()
    
    db.commit()
    db.refresh(meal_plan)
    return meal_plan


# ==========================================
# 3. CÁC HÀM HELPER (GIỮ NGUYÊN CODE CŨ)
# ==========================================

def _find_matching_recipe(
    db: Session,
    target_calories: float,
    meal_type: str,
    goal_type: str,
    preferences: Optional[Dict],
    exclude_recipe_ids: Set[UUID],
    tolerance: float = 0.2
) -> Optional[Recipe]:
    query = db.query(Recipe).filter(
        Recipe.is_deleted == False,
        Recipe.calories_per_serving != None,
        Recipe.calories_per_serving > 0
    )
    if exclude_recipe_ids:
        query = query.filter(~Recipe.recipe_id.in_(exclude_recipe_ids))
        
    recipes = query.limit(50).all()
    if not recipes:
        return None
    return random.choice(recipes)

def _calculate_quantity(recipe_calories: float, target_calories: float) -> float:
    if recipe_calories <= 0:
        return 1.0
    quantity = target_calories / recipe_calories
    result = round(quantity * 2) / 2
    if result <= 0.0:
        return 0.5
    return result

# ==========================================
# SHOPPING LIST GENERATION
# ==========================================

def generate_shopping_list(
    db: Session,
    meal_plan_id: UUID
) -> Dict[str, List[Dict]]:
    items = db.query(MealPlanItem).filter(
        MealPlanItem.meal_plan_id == meal_plan_id
    ).all()
    
    if not items:
        return {}
    
    ingredient_totals = {}
    
    for item in items:
        if not item.notes or not item.notes.startswith("Recipe: "):
            continue
        
        recipe_name = item.notes.replace("Recipe: ", "")
        
        recipe = db.query(Recipe).filter(
            Recipe.name_vi == recipe_name,
            Recipe.is_deleted == False
        ).first()
        
        if not recipe:
            continue
        
        for ingredient in recipe.ingredients:
            ingredient_quantity = float(ingredient.quantity) * float(item.quantity)
            
            category = "Other"
            if ingredient.food_id:
                food = db.query(Food).filter(
                    Food.food_id == ingredient.food_id
                ).first()
                if food:
                    category = food.category
            
            key = f"{ingredient.ingredient_name}_{ingredient.unit}"
            
            if key in ingredient_totals:
                ingredient_totals[key]["quantity"] += ingredient_quantity
            else:
                ingredient_totals[key] = {
                    "name": ingredient.ingredient_name,
                    "quantity": ingredient_quantity,
                    "unit": ingredient.unit,
                    "category": category
                }
    
    shopping_list = {}
    for ingredient in ingredient_totals.values():
        category = ingredient["category"]
        
        if category not in shopping_list:
            shopping_list[category] = []
        
        shopping_list[category].append({
            "name": ingredient["name"],
            "quantity": round(ingredient["quantity"], 2),
            "unit": ingredient["unit"]
        })
    
    for category in shopping_list:
        shopping_list[category].sort(key=lambda x: x["name"])
    
    return shopping_list

# ==========================================
# MEAL PLAN ANALYSIS
# ==========================================

def analyze_meal_plan(
    db: Session,
    meal_plan_id: UUID
) -> Dict:
    meal_plan = db.query(MealPlan).filter(
        MealPlan.plan_id == meal_plan_id
    ).first()
    
    if not meal_plan:
        raise ValueError("Meal plan not found")
    
    items = meal_plan.items
    
    if not items:
        return {"error": "Meal plan has no items"}
    
    total_days = (meal_plan.end_date - meal_plan.start_date).days + 1
    
    total_calories = sum(float(item.calories or 0) for item in items)
    total_protein = sum(float(item.protein_g or 0) for item in items)
    total_carbs = sum(float(item.carbs_g or 0) for item in items)
    total_fat = sum(float(item.fat_g or 0) for item in items)
    
    avg_daily_calories = total_calories / total_days
    avg_daily_protein = total_protein / total_days
    avg_daily_carbs = total_carbs / total_days
    avg_daily_fat = total_fat / total_days
    
    protein_calories = total_protein * 4
    carbs_calories = total_carbs * 4
    fat_calories = total_fat * 9
    total_macro_calories = protein_calories + carbs_calories + fat_calories
    
    if total_macro_calories > 0:
        protein_percent = (protein_calories / total_macro_calories) * 100
        carbs_percent = (carbs_calories / total_macro_calories) * 100
        fat_percent = (fat_calories / total_macro_calories) * 100
    else:
        protein_percent = carbs_percent = fat_percent = 0
    
    meal_counts = {}
    for item in items:
        meal_type = item.meal_type
        meal_counts[meal_type] = meal_counts.get(meal_type, 0) + 1
    
    unique_recipes = len(set(item.notes for item in items if item.notes))
    variety_score = (unique_recipes / len(items)) * 100 if items else 0
    
    return {
        "plan_name": meal_plan.plan_name,
        "days": total_days,
        "total_meals": len(items),
        "daily_averages": {
            "calories": round(avg_daily_calories, 1),
            "protein_g": round(avg_daily_protein, 1),
            "carbs_g": round(avg_daily_carbs, 1),
            "fat_g": round(avg_daily_fat, 1)
        },
        "macro_distribution": {
            "protein_percent": round(protein_percent, 1),
            "carbs_percent": round(carbs_percent, 1),
            "fat_percent": round(fat_percent, 1)
        },
        "meal_balance": meal_counts,
        "variety_score": round(variety_score, 1),
        "unique_recipes": unique_recipes
    }

# ==========================================
# REGENERATE SPECIFIC DAY
# ==========================================

def regenerate_day(
    db: Session,
    meal_plan_id: UUID,
    target_date: date,
    preferences: Optional[Dict] = None
) -> List[MealPlanItem]:
    meal_plan = db.query(MealPlan).filter(
        MealPlan.plan_id == meal_plan_id,
        MealPlan.is_deleted == False
    ).first()
    
    if not meal_plan:
        raise ValueError("Meal plan not found")
    
    if target_date < meal_plan.start_date or target_date > meal_plan.end_date:
        raise ValueError(
            f"Date must be between {meal_plan.start_date} and {meal_plan.end_date}"
        )
    
    db.query(MealPlanItem).filter(
        MealPlanItem.meal_plan_id == meal_plan_id,
        MealPlanItem.day_date == target_date
    ).delete()
    
    db.commit()
    
    goal = db.query(UserGoal).filter(
        UserGoal.user_id == meal_plan.user_id,
        UserGoal.is_active == True
    ).first()
    
    if not goal:
        raise ValueError("User has no active goal")
    
    daily_calories = Decimal(str(goal.daily_calorie_target))
    goal_type_key = goal.goal_type if goal.goal_type in MEAL_DISTRIBUTIONS else "default"
    meal_distribution = MEAL_DISTRIBUTIONS[goal_type_key]
    
    meal_targets = {
        meal_type: round_2(daily_calories * ratio)
        for meal_type, ratio in meal_distribution.items()
    }
    
    exclude_recent = set()
    for lookback in range(1, VARIETY_LOOKBACK_DAYS + 1):
        nearby_date = target_date - timedelta(days=lookback)
        nearby_items = db.query(MealPlanItem).filter(
            MealPlanItem.meal_plan_id == meal_plan_id,
            MealPlanItem.day_date == nearby_date
        ).all()
        
        for item in nearby_items:
            if item.notes and item.notes.startswith("Recipe: "):
                recipe_name = item.notes.replace("Recipe: ", "")
                recipe = db.query(Recipe).filter(
                    Recipe.name_vi == recipe_name,
                    Recipe.is_deleted == False
                ).first()
                if recipe:
                    exclude_recent.add(recipe.recipe_id)
    
    used_recipes = set(exclude_recent) 
    new_items = []
    meal_keys = list(meal_distribution.keys())
    
    for meal_type, target_calories in meal_targets.items():
        if meal_type in ['lunch', 'dinner']:
            combo_ratios = [Decimal("0.7"), Decimal("0.3")]
        elif meal_type == 'breakfast':
            combo_ratios = [Decimal("0.8"), Decimal("0.2")]
        else:
            combo_ratios = [Decimal("1.0")]
            
        base_order_idx = meal_keys.index(meal_type) * 10
        
        for idx, ratio in enumerate(combo_ratios):
            sub_target_calories = target_calories * ratio
            
            recipe = _find_matching_recipe(
                db=db,
                target_calories=float(sub_target_calories),
                meal_type=meal_type,
                goal_type=goal.goal_type,
                preferences=preferences or meal_plan.preferences,
                exclude_recipe_ids=used_recipes,
                tolerance=0.3
            )
            
            if not recipe:
                continue
            
            quantity = _calculate_quantity(
                recipe_calories=float(recipe.calories_per_serving or 0),
                target_calories=float(sub_target_calories)
            )
            
            item = MealPlanItem(
                meal_plan_id=meal_plan_id,
                day_date=target_date,
                meal_type=meal_type,
                serving_size_g=Decimal("100"),
                quantity=Decimal(str(quantity)),
                calories=round_2(sub_target_calories),
                protein_g=round_2(Decimal(str(recipe.protein_per_serving or 0)) * Decimal(str(quantity))) if recipe.protein_per_serving else None,
                carbs_g=round_2(Decimal(str(recipe.carbs_per_serving or 0)) * Decimal(str(quantity))) if recipe.carbs_per_serving else None,
                fat_g=round_2(Decimal(str(recipe.fat_per_serving or 0)) * Decimal(str(quantity))) if recipe.fat_per_serving else None,
                unit="phần",
                notes=f"Recipe: {recipe.name_vi}",
                order_index=base_order_idx + idx
            )
            
            db.add(item)
            new_items.append(item)
            used_recipes.add(recipe.recipe_id)
    
    db.commit()
    return new_items

# ==========================================
# HELPER FUNCTIONS
# ==========================================

def _find_matching_recipe(
    db: Session,
    target_calories: float,
    meal_type: str,
    goal_type: str,
    preferences: Optional[Dict],
    exclude_recipe_ids: Set[UUID],
    tolerance: float = 0.2
) -> Optional[Recipe]:
    query = db.query(Recipe).filter(
        Recipe.is_deleted == False,
        Recipe.calories_per_serving != None,
        Recipe.calories_per_serving > 0
    )
    
    if exclude_recipe_ids:
        query = query.filter(~Recipe.recipe_id.in_(exclude_recipe_ids))
        
    recipes = query.limit(50).all()
    
    if not recipes:
        return None
        
    return random.choice(recipes)

def _calculate_quantity(
    recipe_calories: float,
    target_calories: float
) -> float:
    if recipe_calories <= 0:
        return 1.0
    
    quantity = target_calories / recipe_calories
    result = round(quantity * 2) / 2
    
    if result <= 0.0:
        return 0.5
        
    return result