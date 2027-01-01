"""
Meal Plan Generator - AI-like Meal Plan Generation
Handles intelligent meal plan creation with recipe recommendations
"""

from sqlalchemy.orm import Session
from typing import List, Dict, Optional, Set, Tuple
from uuid import UUID
from decimal import Decimal, ROUND_HALF_UP
from datetime import date, timedelta
import random
import logging
import re

logger = logging.getLogger(__name__)

from app.models.user import UserGoal
from app.models.recipe import Recipe
from app.models.meal_plan import MealPlan, MealPlanItem
from app.models.food import Food
from app.services.ingredient_matcher_service import REGIONAL_SYNONYMS


# ==========================================
# CONSTANTS
# ==========================================

# Goal-specific meal calorie distributions (as percentage of daily total)
# Based on nutrition science and goal optimization
MEAL_DISTRIBUTIONS = {
    "weight_loss": {
        "breakfast": Decimal("0.30"),  # 30% - Higher morning for metabolism
        "lunch": Decimal("0.35"),      # 35% - Main meal when active
        "dinner": Decimal("0.25"),     # 25% - Lower evening to avoid fat storage
        "snack": Decimal("0.10")       # 10% - Fill gaps
    },
    "weight_gain": {  # For muscle gain / bulking
        "breakfast": Decimal("0.25"),  # 25% - Moderate start
        "lunch": Decimal("0.30"),      # 30% - Fuel for workout
        "dinner": Decimal("0.35"),     # 35% - Post-workout recovery
        "snack": Decimal("0.10")       # 10% - Pre/post workout
    },
    "maintain": {
        "breakfast": Decimal("0.25"),  # 25% - Standard
        "lunch": Decimal("0.35"),      # 35% - Standard
        "dinner": Decimal("0.30"),     # 30% - Standard
        "snack": Decimal("0.10")       # 10% - Standard
    },
    "healthy_lifestyle": {  # For general health
        "breakfast": Decimal("0.25"),
        "lunch": Decimal("0.35"),
        "dinner": Decimal("0.30"),
        "snack": Decimal("0.10")
    },
    "default": {
        "breakfast": Decimal("0.25"),
        "lunch": Decimal("0.35"),
        "dinner": Decimal("0.30"),
        "snack": Decimal("0.10")
    }
}

# Variety tracking constants
VARIETY_LOOKBACK_DAYS = 3  # Don't repeat recipes from last 3 days

# Decimal constants
DECIMAL_0 = Decimal("0")
DECIMAL_100 = Decimal("100")


def round_2(value: Decimal) -> Decimal:
    """Round Decimal to 2 decimal places"""
    if value is None:
        return DECIMAL_0
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


# ==========================================
# MAIN GENERATION FUNCTION
# ==========================================

def generate_meal_plan(
    db: Session,
    user_id: UUID,
    plan_name: str,
    days: int = 7,
    preferences: Optional[Dict] = None
) -> MealPlan:
    """
    Generate intelligent meal plan from recipes

    ALGORITHM:
    1. Get user's active goal → Extract daily calorie target
    2. Calculate calories per meal type (breakfast, lunch, dinner, snack)
    3. For each day:
       - For each meal type:
         - Find matching recipe (calorie range ±20%)
         - Calculate quantity needed
         - Create MealPlanItem with snapshot nutrition
    4. Avoid repetition (track used recipes, reset every 3 days)

    Args:
        db: Database session
        user_id: User UUID
        plan_name: Name for the meal plan
        days: Number of days (default 7)
        preferences: Optional filters
            - categories: List[str] (e.g., ["Soup", "Main dish"])
            - tags: List[str] (e.g., ["vegetarian", "low-carb"])
            - max_cook_time: int (minutes)
            - exclude_ingredients: List[str]

    Returns:
        Generated MealPlan with MealPlanItems

    Raises:
        ValueError: If user has no active goal or insufficient recipes
    """

    # 1. Get user's active goal
    goal = db.query(UserGoal).filter(
        UserGoal.user_id == user_id,
        UserGoal.is_active == True,
        UserGoal.is_deleted == False
    ).first()

    if not goal or not goal.daily_calorie_target:
        raise ValueError(
            "User must have an active goal with daily calorie target. "
            "Please create a goal first via POST /api/v1/users/me/goals"
        )

    daily_calories = Decimal(str(goal.daily_calorie_target))

    # 2. Get goal-specific meal distribution
    goal_type_key = goal.goal_type if goal.goal_type in MEAL_DISTRIBUTIONS else "default"
    meal_distribution = MEAL_DISTRIBUTIONS[goal_type_key]

    logger.info(f"Meal plan generation: Using {goal_type_key} distribution for user {user_id}")

    # 3. Calculate meal calorie targets
    meal_targets = {
        meal_type: round_2(daily_calories * ratio)
        for meal_type, ratio in meal_distribution.items()
    }

    # 4. Create meal plan
    start_date = date.today()
    end_date = start_date + timedelta(days=days - 1)

    # Import meal_plan_service to avoid circular import
    from app.services.meal_plan_service import create_meal_plan
    from app.schemas.meal_plan import MealPlanCreate

    meal_plan_data = MealPlanCreate(
        plan_name=plan_name,
        start_date=start_date,
        end_date=end_date,
        servings=1,
        preferences=preferences or {}
    )

    try:
        meal_plan = create_meal_plan(db, user_id, meal_plan_data, commit=False)

        # 5. Generate meals for each day with improved variety tracking
        recipe_usage_by_date: Dict[date, Set[UUID]] = {}  # Track recipes by date
        recipe_frequency: Dict[UUID, int] = {}  # Track usage frequency

        for day_offset in range(days):
            current_date = start_date + timedelta(days=day_offset)
            recipe_usage_by_date[current_date] = set()

            # Calculate recipes to exclude (from last 3 days)
            exclude_recent = set()
            for lookback in range(1, VARIETY_LOOKBACK_DAYS + 1):
                lookback_date = current_date - timedelta(days=lookback)
                if lookback_date in recipe_usage_by_date:
                    exclude_recent.update(recipe_usage_by_date[lookback_date])

            logger.debug(f"Meal plan generation day {day_offset + 1}: excluding {len(exclude_recent)} recipes from variety lookback")

            for meal_type, target_calories in meal_targets.items():
                # Find suitable recipe (excluding recent ones)
                recipe = _find_matching_recipe(
                    db=db,
                    target_calories=float(target_calories),
                    meal_type=meal_type,
                    goal_type=goal.goal_type,
                    preferences=preferences,
                    exclude_recipe_ids=exclude_recent,
                    tolerance=0.2  # ±20% calorie tolerance
                )

                if not recipe:
                    # If no recipe found, skip this meal
                    continue

                # Calculate serving quantity to match target calories
                quantity = _calculate_quantity(
                    recipe_calories=float(recipe.calories_per_serving or 0),
                    target_calories=float(target_calories)
                )

                # Create meal plan item with snapshot nutrition
                item = MealPlanItem(
                    meal_plan_id=meal_plan.plan_id,
                    food_id=None,  # Recipe-based, not food-based
                    recipe_id=recipe.recipe_id,
                    day_date=current_date,
                    meal_type=meal_type,
                    serving_size_g=Decimal("100"),  # Placeholder
                    quantity=Decimal(str(quantity)),
                    calories=round_2(
                        Decimal(str(recipe.calories_per_serving or 0)) * Decimal(str(quantity))
                    ),
                    protein_g=round_2(
                        Decimal(str(recipe.protein_per_serving or 0)) * Decimal(str(quantity))
                    ) if recipe.protein_per_serving else None,
                    carbs_g=round_2(
                        Decimal(str(recipe.carbs_per_serving or 0)) * Decimal(str(quantity))
                    ) if recipe.carbs_per_serving else None,
                    fat_g=round_2(
                        Decimal(str(recipe.fat_per_serving or 0)) * Decimal(str(quantity))
                    ) if recipe.fat_per_serving else None,
                    unit="serving",
                    notes=f"Recipe: {recipe.name_vi}",
                    order_index=list(meal_distribution.keys()).index(meal_type)
                )

                db.add(item)

                # Track recipe usage
                recipe_usage_by_date[current_date].add(recipe.recipe_id)
                recipe_frequency[recipe.recipe_id] = recipe_frequency.get(recipe.recipe_id, 0) + 1

                logger.debug(f"Meal plan: assigned {meal_type} recipe {recipe.name_vi}")

        db.commit()
        db.refresh(meal_plan)
    except Exception:
        db.rollback()
        raise

    # Log variety statistics
    unique_recipes = len(recipe_frequency)
    total_meals = sum(recipe_frequency.values())
    variety_score = (unique_recipes / total_meals * 100) if total_meals > 0 else 0

    logger.info(f"Meal plan generation complete: {unique_recipes} unique recipes, {total_meals} total meals, variety score {variety_score:.1f}%")

    return meal_plan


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
    """
    Find recipe matching calorie target and preferences

    STRATEGY:
    1. Calculate calorie range (target ± tolerance)
    2. Filter recipes by:
       - Calorie range
       - Not in excluded list
       - User preferences (categories, tags, cook time)
    3. Prioritize verified recipes
    4. Randomly select from top matches for variety

    Args:
        db: Database session
        target_calories: Target calories for this meal
        meal_type: Meal type (breakfast, lunch, dinner, snack)
        goal_type: User's goal type
        preferences: User preferences (categories, tags, etc.)
        exclude_recipe_ids: Already used recipe IDs
        tolerance: Calorie tolerance (0.2 = ±20%)

    Returns:
        Matching Recipe or None if not found
    """

    # Calculate calorie range
    min_calories = target_calories * (1 - tolerance)
    max_calories = target_calories * (1 + tolerance)

    # Base query
    query = db.query(Recipe).filter(
        Recipe.is_deleted == False,
        Recipe.is_public == True,
        Recipe.calories_per_serving.isnot(None),
        Recipe.calories_per_serving >= min_calories,
        Recipe.calories_per_serving <= max_calories
    )

    # Exclude already used recipes
    if exclude_recipe_ids:
        query = query.filter(~Recipe.recipe_id.in_(exclude_recipe_ids))

    # Apply user preferences
    if preferences:
        # Filter by categories
        if preferences.get("categories"):
            query = query.filter(Recipe.category.in_(preferences["categories"]))

        # Filter by tags (ANY match)
        if preferences.get("tags"):
            query = query.filter(Recipe.tags.overlap(preferences["tags"]))

        # Filter by max cooking time
        if preferences.get("max_cook_time"):
            max_time = preferences["max_cook_time"]
            query = query.filter(
                (Recipe.prep_time_minutes + Recipe.cook_time_minutes) <= max_time
            )

    # Prioritize verified recipes
    query = query.order_by(
        Recipe.is_verified.desc(),
        Recipe.favorite_count.desc()
    )

    # Get top candidates
    recipes = query.limit(10).all()

    if not recipes:
        return None

    # Randomly select for variety
    return random.choice(recipes)


def _calculate_quantity(
    recipe_calories: float,
    target_calories: float
) -> float:
    """
    Calculate serving quantity to match target calories

    Formula: quantity = target_calories / recipe_calories
    Rounds to nearest 0.5 for practical serving sizes

    Args:
        recipe_calories: Calories per serving of recipe
        target_calories: Target calories for meal

    Returns:
        Number of servings (rounded to 0.5)

    Examples:
        recipe_calories=300, target=450 → 1.5 servings
        recipe_calories=250, target=500 → 2.0 servings
    """

    if recipe_calories <= 0:
        return 1.0

    quantity = target_calories / recipe_calories

    # Round to nearest 0.5
    return round(quantity * 2) / 2


# ==========================================
# SHOPPING LIST GENERATION
# ==========================================

# ==========================================
# SHOPPING LIST HELPERS & GENERATION
# ==========================================

CATEGORY_MAP_VI: Dict[str, str] = {
    "vegetables": "Rau củ",
    "vegetable": "Rau củ",
    "rau": "Rau củ",
    "meat": "Thịt & Trứng",
    "poultry": "Thịt & Trứng",
    "pork": "Thịt & Trứng",
    "beef": "Thịt & Trứng",
    "chicken": "Thịt & Trứng",
    "eggs": "Thịt & Trứng",
    "egg": "Thịt & Trứng",
    "thịt": "Thịt & Trứng",
    "seafood": "Thủy hải sản",
    "fish": "Thủy hải sản",
    "hải sản": "Thủy hải sản",
    "grains": "Ngũ cốc & Tinh bột",
    "grain": "Ngũ cốc & Tinh bột",
    "rice": "Ngũ cốc & Tinh bột",
    "noodles": "Ngũ cốc & Tinh bột",
    "tinh bột": "Ngũ cốc & Tinh bột",
    "carbs": "Ngũ cốc & Tinh bột",
    "carb": "Ngũ cốc & Tinh bột",
    "protein": "Thịt & Trứng",
    "fiber": "Rau củ",
    "sodium": "Gia vị & Nước sốt",
    "fat": "Gia vị & Nước sốt",
    "fruits": "Trái cây",
    "fruit": "Trái cây",
    "trái cây": "Trái cây",
    "hoa quả": "Trái cây",
    "dairy": "Sữa & Chế phẩm",
    "milk": "Sữa & Chế phẩm",
    "sữa": "Sữa & Chế phẩm",
    "spices": "Gia vị & Nước sốt",
    "spice": "Gia vị & Nước sốt",
    "condiments": "Gia vị & Nước sốt",
    "sauce": "Gia vị & Nước sốt",
    "gia vị": "Gia vị & Nước sốt",
    "other": "Khác",
    "khác": "Khác",
}

def infer_category_from_name(name: str) -> Optional[str]:
    """Infer friendly Vietnamese category from common ingredient name keywords"""
    n = name.lower()
    if any(k in n for k in ["rau", "cải", "cà chua", "cà rốt", "bí", "hành", "tỏi", "ớt", "gừng", "nấm", "ngô", "bắp", "đậu", "dưa", "giá"]):
        return "Rau củ"
    if any(k in n for k in ["thịt", "heo", "lợn", "bò", "gà", "vịt", "trứng", "sườn", "chả", "giò"]):
        return "Thịt & Trứng"
    if any(k in n for k in ["cá", "tôm", "mực", "cua", "nghêu", "sò", "ốc", "hải sản"]):
        return "Thủy hải sản"
    if any(k in n for k in ["gạo", "cơm", "bún", "phở", "mì", "miến", "bánh mì", "khoai", "yến mạch"]):
        return "Ngũ cốc & Tinh bột"
    if any(k in n for k in ["chuối", "táo", "cam", "xoài", "dưa hấu", "thơm", "khóm", "nho"]):
        return "Trái cây"
    if any(k in n for k in ["sữa", "phô mai", "bơ", "yaourt", "sữa chua"]):
        return "Sữa & Chế phẩm"
    if any(k in n for k in ["nước mắm", "nước tương", "xì dầu", "muối", "đường", "tiêu", "hạt nêm", "bột ngọt", "mì chính", "dầu ăn"]):
        return "Gia vị & Nước sốt"
    return None


def map_to_vietnamese_category(cat: Optional[str], name: Optional[str] = None) -> str:
    """Map English/raw category string to standardized Vietnamese category with name inference fallback"""
    if cat and cat.strip().lower() not in ["other", "khác"]:
        c_lower = cat.strip().lower()
        for key, val in CATEGORY_MAP_VI.items():
            if key in c_lower:
                return val
        return cat.strip().capitalize()

    # Try name inference if category is Other or empty
    if name:
        inferred = infer_category_from_name(name)
        if inferred:
            return inferred

    return "Khác"

def normalize_unit_and_quantity(qty: float, unit: str) -> Tuple[float, str]:
    """Normalize common units (kg->g, l->ml) and standardize spellings"""
    if not unit:
        return qty, "phần"
    u = unit.strip().lower()
    if u in ["kg", "kilogram", "kilo"]:
        return qty * 1000.0, "g"
    elif u in ["gam", "gram", "gr", "g"]:
        return qty, "g"
    elif u in ["lít", "lit", "l"]:
        return qty * 1000.0, "ml"
    elif u in ["mililit", "ml"]:
        return qty, "ml"
    elif u in ["thìa canh", "muỗng canh", "tbsp"]:
        return qty, "thìa canh"
    elif u in ["thìa cà phê", "muỗng cà phê", "tsp"]:
        return qty, "thìa cà phê"
    elif u in ["chén", "bát"]:
        return qty, "bát"
    return qty, unit.strip()

def canonicalize_ingredient_name(raw_name: str) -> str:
    """Normalize ingredient name using regional synonym mappings from M9"""
    if not raw_name:
        return "Nguyên liệu"
    cleaned = raw_name.strip()
    lower_name = cleaned.lower()
    if lower_name in REGIONAL_SYNONYMS:
        return REGIONAL_SYNONYMS[lower_name].capitalize()
    for syn, canonical in REGIONAL_SYNONYMS.items():
        if lower_name.startswith(syn + " "):
            remainder = lower_name[len(syn):]
            return (canonical + remainder).capitalize()
    return cleaned

def make_item_key(name: str, unit: str) -> str:
    """Create a URL/DOM friendly key for checkbox state tracking"""
    safe_name = re.sub(r'[^a-zA-Z0-9]', '_', name.lower()).strip('_')
    safe_unit = re.sub(r'[^a-zA-Z0-9]', '_', unit.lower()).strip('_')
    return f"{safe_name}_{safe_unit}" if safe_name else f"item_{safe_unit}"


def generate_shopping_list(
    db: Session,
    meal_plan_id: UUID,
    user_id: UUID
) -> Dict[str, List[Dict]]:
    """
    Generate shopping list from meal plan supporting BOTH Food and Recipe items,
    with unit normalization, M9 ingredient deduplication, and Vietnamese categorization.
    """
    meal_plan = db.query(MealPlan).filter(
        MealPlan.plan_id == meal_plan_id,
        MealPlan.user_id == user_id,
        MealPlan.is_deleted == False
    ).first()

    if not meal_plan:
        raise ValueError("Meal plan not found")

    items = db.query(MealPlanItem).filter(
        MealPlanItem.meal_plan_id == meal_plan_id,
        MealPlanItem.is_deleted == False
    ).all()

    if not items:
        return {}

    ingredient_totals: Dict[str, Dict] = {}

    for item in items:
        # 1. Direct Food Item
        if item.food_id:
            food = db.query(Food).filter(
                Food.food_id == item.food_id,
                Food.is_deleted == False
            ).first()
            if food:
                if item.serving_size_g and float(item.serving_size_g) > 0:
                    raw_qty = float(item.serving_size_g) * float(item.quantity or 1.0)
                    raw_unit = "g"
                else:
                    raw_qty = float(item.quantity or 1.0)
                    raw_unit = "phần"

                norm_qty, norm_unit = normalize_unit_and_quantity(raw_qty, raw_unit)
                canonical_name = canonicalize_ingredient_name(food.name_vi)
                cat_vi = map_to_vietnamese_category(food.category, food.name_vi)
                source = f"Món: {food.name_vi}"

                key = f"food_{food.food_id}_{norm_unit}"
                if key in ingredient_totals:
                    ingredient_totals[key]["quantity"] += norm_qty
                    if source not in ingredient_totals[key]["recipes"]:
                        ingredient_totals[key]["recipes"].append(source)
                else:
                    ingredient_totals[key] = {
                        "name": canonical_name,
                        "quantity": norm_qty,
                        "unit": norm_unit,
                        "category": cat_vi,
                        "recipes": [source],
                        "food_id": str(food.food_id),
                    }

        # 2. Recipe Item
        elif item.recipe_id or (item.notes and item.notes.startswith("Recipe: ")):
            recipe = None
            if item.recipe_id:
                recipe = db.query(Recipe).filter(
                    Recipe.recipe_id == item.recipe_id,
                    Recipe.is_deleted == False
                ).first()
            elif item.notes and item.notes.startswith("Recipe: "):
                recipe_name = item.notes.replace("Recipe: ", "")
                recipe = db.query(Recipe).filter(
                    Recipe.name_vi == recipe_name,
                    Recipe.is_deleted == False
                ).first()

            if not recipe:
                continue

            for ingredient in recipe.ingredients:
                if ingredient.is_deleted:
                    continue

                base_qty = float(ingredient.quantity or 0) * float(item.quantity or 1.0)
                norm_qty, norm_unit = normalize_unit_and_quantity(base_qty, ingredient.unit or "phần")

                cat = "Other"
                food_id_str = None
                if ingredient.food_id:
                    food = db.query(Food).filter(Food.food_id == ingredient.food_id).first()
                    if food:
                        cat = food.category
                        food_id_str = str(food.food_id)

                cat_vi = map_to_vietnamese_category(cat, ingredient.ingredient_name)
                canonical_name = canonicalize_ingredient_name(ingredient.ingredient_name)
                source = recipe.name_vi

                if food_id_str:
                    key = f"food_{food_id_str}_{norm_unit}"
                else:
                    key = f"name_{canonical_name.lower()}_{norm_unit}"

                if key in ingredient_totals:
                    ingredient_totals[key]["quantity"] += norm_qty
                    if source not in ingredient_totals[key]["recipes"]:
                        ingredient_totals[key]["recipes"].append(source)
                else:
                    ingredient_totals[key] = {
                        "name": canonical_name,
                        "quantity": norm_qty,
                        "unit": norm_unit,
                        "category": cat_vi,
                        "recipes": [source],
                        "food_id": food_id_str,
                    }

    # Group by category
    shopping_list: Dict[str, List[Dict]] = {}
    for ingredient in ingredient_totals.values():
        category = ingredient["category"]
        if category not in shopping_list:
            shopping_list[category] = []

        qty_display = round(ingredient["quantity"], 1)
        if qty_display == int(qty_display):
            qty_display = int(qty_display)

        shopping_list[category].append({
            "item_key": make_item_key(ingredient["name"], ingredient["unit"]),
            "name": ingredient["name"],
            "quantity": qty_display,
            "unit": ingredient["unit"],
            "category": category,
            "recipes": ingredient["recipes"],
            "food_id": ingredient["food_id"],
        })

    # Sort items alphabetically within each category
    for category in shopping_list:
        shopping_list[category].sort(key=lambda x: x["name"])

    # Order categories logically for shopping
    preferred_order = [
        "Rau củ",
        "Thịt & Trứng",
        "Thủy hải sản",
        "Ngũ cốc & Tinh bột",
        "Trái cây",
        "Sữa & Chế phẩm",
        "Gia vị & Nước sốt",
        "Khác"
    ]
    ordered_shopping_list: Dict[str, List[Dict]] = {}
    for cat in preferred_order:
        if cat in shopping_list:
            ordered_shopping_list[cat] = shopping_list[cat]
    for cat, items_list in shopping_list.items():
        if cat not in ordered_shopping_list:
            ordered_shopping_list[cat] = items_list

    return ordered_shopping_list



# ==========================================
# MEAL PLAN ANALYSIS
# ==========================================

def analyze_meal_plan(
    db: Session,
    meal_plan_id: UUID,
    user_id: UUID
) -> Dict:
    """
    Analyze meal plan nutrition and balance

    ANALYSIS:
    1. Daily averages (calories, protein, carbs, fat)
    2. Macro distribution (% from protein, carbs, fat)
    3. Meal balance (count by type)
    4. Variety score (unique recipes / total meals)

    Args:
        meal_plan_id: Meal plan UUID

    Returns:
        Analysis report with:
        {
            "plan_name": str,
            "days": int,
            "total_meals": int,
            "daily_averages": {
                "calories": float,
                "protein_g": float,
                "carbs_g": float,
                "fat_g": float
            },
            "macro_distribution": {
                "protein_percent": float,
                "carbs_percent": float,
                "fat_percent": float
            },
            "meal_balance": {
                "breakfast": int,
                "lunch": int,
                ...
            },
            "variety_score": float,
            "unique_recipes": int
        }
    """

    meal_plan = db.query(MealPlan).filter(
        MealPlan.plan_id == meal_plan_id,
        MealPlan.user_id == user_id,
        MealPlan.is_deleted == False
    ).first()

    if not meal_plan:
        raise ValueError("Meal plan not found")

    items = meal_plan.items

    if not items:
        return {"error": "Meal plan has no items"}

    # Calculate totals
    total_days = (meal_plan.end_date - meal_plan.start_date).days + 1

    total_calories = sum(float(item.calories or 0) for item in items)
    total_protein = sum(float(item.protein_g or 0) for item in items)
    total_carbs = sum(float(item.carbs_g or 0) for item in items)
    total_fat = sum(float(item.fat_g or 0) for item in items)

    # Calculate daily averages
    avg_daily_calories = total_calories / total_days
    avg_daily_protein = total_protein / total_days
    avg_daily_carbs = total_carbs / total_days
    avg_daily_fat = total_fat / total_days

    # Calculate macro distribution (calories from each macro)
    # Protein: 4 cal/g, Carbs: 4 cal/g, Fat: 9 cal/g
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

    # Meal balance
    meal_counts = {}
    for item in items:
        meal_type = item.meal_type
        meal_counts[meal_type] = meal_counts.get(meal_type, 0) + 1

    # Variety score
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
    user_id: UUID,
    target_date: date,
    preferences: Optional[Dict] = None
) -> List[MealPlanItem]:
    """
    Regenerate meals for a specific day

    PROCESS:
    1. Verify meal plan exists
    2. Delete existing items for target date
    3. Get user goal for calorie targets
    4. Generate new meals using same algorithm

    Args:
        meal_plan_id: Meal plan UUID
        target_date: Date to regenerate
        preferences: Optional new preferences

    Returns:
        List of new MealPlanItem objects

    Raises:
        ValueError: If plan not found or date out of range
    """

    meal_plan = db.query(MealPlan).filter(
        MealPlan.plan_id == meal_plan_id,
        MealPlan.user_id == user_id,
        MealPlan.is_deleted == False
    ).first()

    if not meal_plan:
        raise ValueError("Meal plan not found")

    # Validate date
    if target_date < meal_plan.start_date or target_date > meal_plan.end_date:
        raise ValueError(
            f"Date must be between {meal_plan.start_date} and {meal_plan.end_date}"
        )

    # Delete existing items for this date
    db.query(MealPlanItem).filter(
        MealPlanItem.meal_plan_id == meal_plan_id,
        MealPlanItem.day_date == target_date,
        MealPlanItem.is_deleted == False
    ).delete()

    db.commit()

    # Get user goal
    goal = db.query(UserGoal).filter(
        UserGoal.user_id == meal_plan.user_id,
        UserGoal.is_active == True,
        UserGoal.is_deleted == False
    ).first()

    if not goal:
        raise ValueError("User has no active goal")

    daily_calories = Decimal(str(goal.daily_calorie_target))

    # Get goal-specific meal distribution
    goal_type_key = goal.goal_type if goal.goal_type in MEAL_DISTRIBUTIONS else "default"
    meal_distribution = MEAL_DISTRIBUTIONS[goal_type_key]

    logger.info(f"Regenerating day {target_date} with {goal_type_key} distribution for meal plan {meal_plan_id}")

    # Calculate meal targets
    meal_targets = {
        meal_type: round_2(daily_calories * ratio)
        for meal_type, ratio in meal_distribution.items()
    }

    # Get recipes used in nearby dates (for variety)
    exclude_recent = set()
    for lookback in range(1, VARIETY_LOOKBACK_DAYS + 1):
        nearby_date = target_date - timedelta(days=lookback)
        nearby_items = db.query(MealPlanItem).filter(
            MealPlanItem.meal_plan_id == meal_plan_id,
            MealPlanItem.day_date == nearby_date,
            MealPlanItem.is_deleted == False
        ).all()

        for item in nearby_items:
            if item.recipe_id:
                exclude_recent.add(item.recipe_id)
            elif item.notes and item.notes.startswith("Recipe: "):
                recipe_name = item.notes.replace("Recipe: ", "")
                recipe = db.query(Recipe).filter(
                    Recipe.name_vi == recipe_name,
                    Recipe.is_deleted == False
                ).first()
                if recipe:
                    exclude_recent.add(recipe.recipe_id)

    logger.debug(f"Day regeneration: excluding {len(exclude_recent)} recipes from variety lookback")

    # Generate new meals
    new_items = []

    for meal_type, target_calories in meal_targets.items():
        recipe = _find_matching_recipe(
            db=db,
            target_calories=float(target_calories),
            meal_type=meal_type,
            goal_type=goal.goal_type,
            preferences=preferences or meal_plan.preferences,
            exclude_recipe_ids=exclude_recent,
            tolerance=0.2
        )

        if not recipe:
            continue

        quantity = _calculate_quantity(
            recipe_calories=float(recipe.calories_per_serving or 0),
            target_calories=float(target_calories)
        )

        item = MealPlanItem(
            meal_plan_id=meal_plan_id,
            food_id=None,
            recipe_id=recipe.recipe_id,
            day_date=target_date,
            meal_type=meal_type,
            serving_size_g=Decimal("100"),
            quantity=Decimal(str(quantity)),
            calories=round_2(target_calories),
            protein_g=round_2(
                Decimal(str(recipe.protein_per_serving or 0)) * Decimal(str(quantity))
            ) if recipe.protein_per_serving else None,
            carbs_g=round_2(
                Decimal(str(recipe.carbs_per_serving or 0)) * Decimal(str(quantity))
            ) if recipe.carbs_per_serving else None,
            fat_g=round_2(
                Decimal(str(recipe.fat_per_serving or 0)) * Decimal(str(quantity))
            ) if recipe.fat_per_serving else None,
            unit="serving",
            notes=f"Recipe: {recipe.name_vi}",
            order_index=list(meal_distribution.keys()).index(meal_type)
        )

        db.add(item)
        new_items.append(item)
        logger.debug(f"Day regeneration: assigned {meal_type} recipe {recipe.name_vi}")

    db.commit()

    return new_items
