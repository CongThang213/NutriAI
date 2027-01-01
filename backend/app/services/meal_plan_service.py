"""
Meal Plan Service - CRUD Operations
Handles database operations for meal plans and items with Decimal-safe snapshot nutrition.
"""

from sqlalchemy.orm import Session, joinedload, with_loader_criteria
from sqlalchemy.exc import IntegrityError
from typing import List, Optional, Union
from uuid import UUID
from decimal import Decimal, ROUND_HALF_UP

from app.models.meal_plan import MealPlan, MealPlanItem
from app.models.food import Food, PortionPreset
from app.models.recipe import Recipe
from app.schemas.meal_plan import (
    MealPlanCreate,
    MealPlanUpdate,
    MealPlanItemCreate,
    MealPlanItemUpdate,
)


# ==========================================
# CONSTANTS & DECIMAL HELPERS
# ==========================================

DECIMAL_0 = Decimal("0")
DECIMAL_100 = Decimal("100")
DEFAULT_RECIPE_PORTION_G = Decimal("400")


def round_2(value: Optional[Decimal]) -> Decimal:
    """Round Decimal to 2 decimal places using standard ROUND_HALF_UP."""
    if value is None:
        return DECIMAL_0
    return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def get_recipe_reference_portion(db: Session, recipe_id: UUID) -> tuple[Decimal, str]:
    """
    Get reference portion in grams for a recipe from PortionPreset or fallback to 400g.
    """
    preset = db.query(PortionPreset).filter(
        PortionPreset.recipe_id == recipe_id
    ).order_by(
        PortionPreset.is_default.desc(),
        PortionPreset.sort_order.asc()
    ).first()

    if preset and preset.grams:
        return Decimal(str(preset.grams)), preset.display_name_vi or "Khẩu phần mặc định"

    return DEFAULT_RECIPE_PORTION_G, "Khẩu phần ước lượng"


def calculate_food_item_nutrition(
    food: Food,
    serving_size_g: Decimal,
    quantity: Decimal
) -> dict[str, Decimal]:
    """Calculate snapshot nutrition for a Food item based on per-100g values."""
    ratio = (serving_size_g * quantity) / DECIMAL_100
    return {
        "calories": round_2(Decimal(food.calories_per_100g) * ratio),
        "protein_g": round_2(Decimal(food.protein_per_100g or 0) * ratio),
        "carbs_g": round_2(Decimal(food.carbs_per_100g or 0) * ratio),
        "fat_g": round_2(Decimal(food.fat_per_100g or 0) * ratio),
    }


def calculate_recipe_item_nutrition(
    db: Session,
    recipe: Recipe,
    serving_size_g: Decimal,
    quantity: Decimal,
    reference_portion_g: Decimal
) -> dict[str, Decimal]:
    """Calculate snapshot nutrition for a Recipe item based on per-serving values."""
    if recipe.calories_per_serving is None:
        from app.services.recipe_service import calculate_recipe_nutrition
        calculate_recipe_nutrition(db, recipe)
        db.refresh(recipe)

    ratio = (serving_size_g * quantity) / reference_portion_g if reference_portion_g > 0 else quantity
    return {
        "calories": round_2(Decimal(recipe.calories_per_serving or 0) * ratio),
        "protein_g": round_2(Decimal(recipe.protein_per_serving or 0) * ratio),
        "carbs_g": round_2(Decimal(recipe.carbs_per_serving or 0) * ratio),
        "fat_g": round_2(Decimal(recipe.fat_per_serving or 0) * ratio),
    }


def _deactivate_user_active_plans(db: Session, user_id: UUID) -> None:
    """Deactivate any currently active, non-deleted meal plans for the user."""
    db.query(MealPlan).filter(
        MealPlan.user_id == user_id,
        MealPlan.is_active == True,
        MealPlan.is_deleted == False
    ).update({"is_active": False}, synchronize_session=False)


# ==========================================
# MEAL PLAN CRUD
# ==========================================

def create_meal_plan(
    db: Session,
    user_id: UUID,
    plan_data: Union[MealPlanCreate, dict],
    commit: bool = True
) -> MealPlan:
    """
    Create a new meal plan for a user.

    If is_active is True, automatically deactivates any existing active plan
    to enforce the single-active-plan invariant.
    """
    if isinstance(plan_data, dict):
        plan_data = MealPlanCreate(**plan_data)

    if plan_data.end_date < plan_data.start_date:
        raise ValueError("End date must be after or equal to start date")

    duration = (plan_data.end_date - plan_data.start_date).days + 1
    if duration > 90:
        raise ValueError("Meal plan cannot exceed 90 days")

    try:
        if plan_data.is_active:
            _deactivate_user_active_plans(db, user_id)

        meal_plan = MealPlan(
            user_id=user_id,
            plan_name=plan_data.plan_name,
            start_date=plan_data.start_date,
            end_date=plan_data.end_date,
            prep_time_minutes=plan_data.prep_time_minutes,
            cook_time_minutes=plan_data.cook_time_minutes,
            servings=plan_data.servings,
            difficulty_level=plan_data.difficulty_level,
            preferences=plan_data.preferences or {},
            is_active=plan_data.is_active,
            is_completed=False
        )

        db.add(meal_plan)
        if commit:
            db.commit()
            db.refresh(meal_plan)
        else:
            db.flush()
        return meal_plan

    except IntegrityError as e:
        db.rollback()
        raise ValueError(f"Database error: {str(e)}")


def get_meal_plan(
    db: Session,
    user_id: UUID,
    plan_id: UUID
) -> Optional[MealPlan]:
    """Get a single meal plan owned by user (excluding soft-deleted)."""
    return db.query(MealPlan).filter(
        MealPlan.plan_id == plan_id,
        MealPlan.user_id == user_id,
        MealPlan.is_deleted == False
    ).first()


def get_active_meal_plan(
    db: Session,
    user_id: UUID
) -> Optional[MealPlan]:
    """Get user's current active meal plan (excluding soft-deleted)."""
    return db.query(MealPlan).options(
        joinedload(MealPlan.items).joinedload(MealPlanItem.food),
        joinedload(MealPlan.items).joinedload(MealPlanItem.recipe),
        with_loader_criteria(MealPlanItem, MealPlanItem.is_deleted == False)
    ).filter(
        MealPlan.user_id == user_id,
        MealPlan.is_active == True,
        MealPlan.is_deleted == False
    ).first()


def get_user_meal_plans(
    db: Session,
    user_id: UUID,
    active_only: bool = False,
    skip: int = 0,
    limit: int = 50
) -> List[MealPlan]:
    """
    Get user's meal plans with soft delete filtering.
    """
    query = db.query(MealPlan).filter(
        MealPlan.user_id == user_id,
        MealPlan.is_deleted == False
    )

    if active_only:
        query = query.filter(MealPlan.is_active == True)

    query = query.order_by(MealPlan.created_at.desc())
    return query.offset(skip).limit(limit).all()


def get_meal_plan_with_items(
    db: Session,
    user_id: UUID,
    plan_id: UUID
) -> Optional[MealPlan]:
    """
    Get meal plan with all active items loaded.
    """
    meal_plan = db.query(MealPlan).options(
        joinedload(MealPlan.items).joinedload(MealPlanItem.food),
        joinedload(MealPlan.items).joinedload(MealPlanItem.recipe),
        with_loader_criteria(MealPlanItem, MealPlanItem.is_deleted == False)
    ).filter(
        MealPlan.plan_id == plan_id,
        MealPlan.user_id == user_id,
        MealPlan.is_deleted == False
    ).first()

    return meal_plan


def activate_meal_plan(
    db: Session,
    user_id: UUID,
    plan_id: UUID
) -> MealPlan:
    """
    Activate a meal plan.
    Enforces the invariant that exactly one plan is active at a time by
    deactivating previous active plans before setting the new one active.
    """
    meal_plan = get_meal_plan(db, user_id, plan_id)
    if not meal_plan:
        raise ValueError("Meal plan not found or access denied")

    if meal_plan.is_active:
        return meal_plan

    try:
        _deactivate_user_active_plans(db, user_id)
        meal_plan.is_active = True
        db.commit()
        db.refresh(meal_plan)
        return meal_plan
    except Exception as e:
        db.rollback()
        raise ValueError(f"Activation failed: {str(e)}")


def update_meal_plan(
    db: Session,
    user_id: UUID,
    plan_id: UUID,
    update_data: Union[MealPlanUpdate, dict]
) -> MealPlan:
    """
    Update meal plan metadata and dates.

    Enforces date range validity and verifies that existing items remain
    within the updated date bounds.
    """
    meal_plan = get_meal_plan(db, user_id, plan_id)
    if not meal_plan:
        raise ValueError("Meal plan not found or access denied")

    if isinstance(update_data, MealPlanUpdate):
        data_dict = update_data.model_dump(exclude_unset=True)
    else:
        data_dict = dict(update_data)

    new_start = data_dict.get('start_date', meal_plan.start_date)
    new_end = data_dict.get('end_date', meal_plan.end_date)

    if new_end < new_start:
        raise ValueError("End date must be after or equal to start date")

    duration = (new_end - new_start).days + 1
    if duration > 90:
        raise ValueError("Meal plan cannot exceed 90 days")

    # Verify that existing non-deleted items remain within the new date range
    active_items = [it for it in meal_plan.items if not it.is_deleted]
    out_of_bounds = [
        it for it in active_items
        if it.day_date < new_start or it.day_date > new_end
    ]
    if out_of_bounds:
        raise ValueError("Cannot update meal plan dates: existing planned meals fall outside the new date range.")

    try:
        if data_dict.get('is_active') is True and not meal_plan.is_active:
            _deactivate_user_active_plans(db, user_id)

        for field, value in data_dict.items():
            if hasattr(meal_plan, field) and field not in ['plan_id', 'user_id', 'created_at']:
                setattr(meal_plan, field, value)

        db.commit()
        db.refresh(meal_plan)
        return meal_plan
    except IntegrityError as e:
        db.rollback()
        raise ValueError(f"Update failed: {str(e)}")


def delete_meal_plan(
    db: Session,
    user_id: UUID,
    plan_id: UUID,
    soft_delete: bool = True
) -> bool:
    """
    Delete meal plan (soft or hard delete).
    When deleted, is_active is set to False to release active status.
    """
    meal_plan = get_meal_plan(db, user_id, plan_id)
    if not meal_plan:
        return False

    try:
        if soft_delete:
            meal_plan.soft_delete()
            meal_plan.is_active = False
            for item in meal_plan.items:
                item.soft_delete()
        else:
            db.delete(meal_plan)

        db.commit()
        return True
    except Exception as e:
        db.rollback()
        raise ValueError(f"Delete failed: {str(e)}")


def mark_plan_completed(
    db: Session,
    user_id: UUID,
    plan_id: UUID
) -> MealPlan:
    """
    Mark meal plan as completed.
    Completing a plan automatically sets is_active = False.
    """
    meal_plan = get_meal_plan(db, user_id, plan_id)
    if not meal_plan:
        raise ValueError("Meal plan not found or access denied")

    meal_plan.is_completed = True
    meal_plan.is_active = False

    db.commit()
    db.refresh(meal_plan)
    return meal_plan


# ==========================================
# MEAL PLAN ITEM CRUD
# ==========================================

def add_meal_plan_item(
    db: Session,
    user_id: UUID,
    plan_id: UUID,
    item_data: Union[MealPlanItemCreate, dict]
) -> MealPlanItem:
    """
    Add meal item to plan with snapshot nutrition.

    Supports both Food-based and Recipe-based items:
    - Enforces XOR constraint (food_id XOR recipe_id)
    - Validates item day_date is within plan start_date and end_date
    - Snapshots nutrition at creation time
    """
    meal_plan = get_meal_plan(db, user_id, plan_id)
    if not meal_plan:
        raise ValueError("Meal plan not found or access denied")

    if isinstance(item_data, dict):
        item_data = MealPlanItemCreate(**item_data)

    if item_data.day_date < meal_plan.start_date or item_data.day_date > meal_plan.end_date:
        raise ValueError(
            f"Date must be between {meal_plan.start_date} and {meal_plan.end_date}"
        )

    has_food = item_data.food_id is not None
    has_recipe = item_data.recipe_id is not None
    if not (has_food ^ has_recipe):
        raise ValueError("Must provide exactly one of food_id or recipe_id")

    quantity = Decimal(str(item_data.quantity))
    if quantity <= 0:
        raise ValueError("Quantity must be greater than 0")

    if has_food:
        food = db.query(Food).filter(
            Food.food_id == item_data.food_id,
            Food.is_deleted == False
        ).first()
        if not food:
            raise ValueError(f"Food with id {item_data.food_id} not found")

        serving_size_g = Decimal(str(item_data.serving_size_g)) if item_data.serving_size_g is not None else Decimal("100.0")
        if serving_size_g <= 0:
            raise ValueError("Serving size must be greater than 0")

        if item_data.calories is not None:
            nutrition = {
                "calories": round_2(Decimal(str(item_data.calories))),
                "protein_g": round_2(Decimal(str(item_data.protein_g or 0))),
                "carbs_g": round_2(Decimal(str(item_data.carbs_g or 0))),
                "fat_g": round_2(Decimal(str(item_data.fat_g or 0))),
            }
        else:
            nutrition = calculate_food_item_nutrition(food, serving_size_g, quantity)

        item = MealPlanItem(
            meal_plan_id=plan_id,
            food_id=food.food_id,
            recipe_id=None,
            day_date=item_data.day_date,
            meal_type=item_data.meal_type,
            serving_size_g=serving_size_g,
            quantity=quantity,
            unit=item_data.unit or "serving",
            calories=nutrition["calories"],
            protein_g=nutrition["protein_g"],
            carbs_g=nutrition["carbs_g"],
            fat_g=nutrition["fat_g"],
            order_index=item_data.order_index if item_data.order_index is not None else 0,
            notes=item_data.notes
        )

    else:
        recipe = db.query(Recipe).filter(
            Recipe.recipe_id == item_data.recipe_id,
            Recipe.is_deleted == False
        ).first()
        if not recipe:
            raise ValueError(f"Recipe with id {item_data.recipe_id} not found")

        ref_portion_g, _ = get_recipe_reference_portion(db, recipe.recipe_id)
        serving_size_g = Decimal(str(item_data.serving_size_g)) if item_data.serving_size_g is not None else ref_portion_g
        if serving_size_g <= 0:
            raise ValueError("Serving size must be greater than 0")

        if item_data.calories is not None:
            nutrition = {
                "calories": round_2(Decimal(str(item_data.calories))),
                "protein_g": round_2(Decimal(str(item_data.protein_g or 0))),
                "carbs_g": round_2(Decimal(str(item_data.carbs_g or 0))),
                "fat_g": round_2(Decimal(str(item_data.fat_g or 0))),
            }
        else:
            nutrition = calculate_recipe_item_nutrition(db, recipe, serving_size_g, quantity, ref_portion_g)

        item = MealPlanItem(
            meal_plan_id=plan_id,
            food_id=None,
            recipe_id=recipe.recipe_id,
            day_date=item_data.day_date,
            meal_type=item_data.meal_type,
            serving_size_g=serving_size_g,
            quantity=quantity,
            unit=item_data.unit or "serving",
            calories=nutrition["calories"],
            protein_g=nutrition["protein_g"],
            carbs_g=nutrition["carbs_g"],
            fat_g=nutrition["fat_g"],
            order_index=item_data.order_index if item_data.order_index is not None else 0,
            notes=item_data.notes
        )

    try:
        db.add(item)
        db.commit()
        db.refresh(item)
        return item
    except IntegrityError as e:
        db.rollback()
        raise ValueError(f"Database error: {str(e)}")


def update_meal_plan_item(
    db: Session,
    user_id: UUID,
    plan_id: UUID,
    item_id: UUID,
    update_data: Union[MealPlanItemUpdate, dict]
) -> MealPlanItem:
    """
    Update a meal plan item.
    Recalculates snapshot nutrition if quantity or serving_size_g changes.
    """
    meal_plan = get_meal_plan(db, user_id, plan_id)
    if not meal_plan:
        raise ValueError("Meal plan not found or access denied")

    item = db.query(MealPlanItem).filter(
        MealPlanItem.item_id == item_id,
        MealPlanItem.meal_plan_id == plan_id,
        MealPlanItem.is_deleted == False
    ).first()
    if not item:
        raise ValueError("Meal plan item not found or access denied")

    if isinstance(update_data, MealPlanItemUpdate):
        data_dict = update_data.model_dump(exclude_unset=True)
    else:
        data_dict = dict(update_data)

    if 'day_date' in data_dict:
        new_date = data_dict['day_date']
        if new_date < meal_plan.start_date or new_date > meal_plan.end_date:
            raise ValueError(f"Date must be between {meal_plan.start_date} and {meal_plan.end_date}")
        item.day_date = new_date

    if 'meal_type' in data_dict:
        item.meal_type = data_dict['meal_type']
    if 'order_index' in data_dict:
        item.order_index = data_dict['order_index']
    if 'notes' in data_dict:
        item.notes = data_dict['notes']
    if 'unit' in data_dict:
        item.unit = data_dict['unit']

    recalculate_nutrition = False
    new_serving_size = item.serving_size_g
    new_quantity = item.quantity

    if 'serving_size_g' in data_dict:
        new_serving_size = Decimal(str(data_dict['serving_size_g']))
        if new_serving_size <= 0:
            raise ValueError("serving_size_g must be greater than 0")
        item.serving_size_g = new_serving_size
        recalculate_nutrition = True

    if 'quantity' in data_dict:
        new_quantity = Decimal(str(data_dict['quantity']))
        if new_quantity <= 0:
            raise ValueError("quantity must be greater than 0")
        item.quantity = new_quantity
        recalculate_nutrition = True

    if recalculate_nutrition:
        if item.food_id:
            food = db.query(Food).filter(Food.food_id == item.food_id).first()
            if not food:
                raise ValueError("Food record not found")
            nutrition = calculate_food_item_nutrition(food, new_serving_size, new_quantity)
        else:
            recipe = db.query(Recipe).filter(Recipe.recipe_id == item.recipe_id).first()
            if not recipe:
                raise ValueError("Recipe record not found")
            ref_portion_g, _ = get_recipe_reference_portion(db, recipe.recipe_id)
            nutrition = calculate_recipe_item_nutrition(db, recipe, new_serving_size, new_quantity, ref_portion_g)

        item.calories = nutrition["calories"]
        item.protein_g = nutrition["protein_g"]
        item.carbs_g = nutrition["carbs_g"]
        item.fat_g = nutrition["fat_g"]

    try:
        db.commit()
        db.refresh(item)
        return item
    except IntegrityError as e:
        db.rollback()
        raise ValueError(f"Update failed: {str(e)}")


def delete_meal_plan_item(
    db: Session,
    user_id: UUID,
    item_id: UUID,
    plan_id: Optional[UUID] = None,
    soft_delete: bool = True
) -> bool:
    """
    Delete a meal plan item (soft or hard delete).
    Verifies user ownership via the parent meal plan.
    """
    query = db.query(MealPlanItem).join(MealPlan).filter(
        MealPlanItem.item_id == item_id,
        MealPlan.user_id == user_id,
        MealPlan.is_deleted == False,
        MealPlanItem.is_deleted == False
    )

    if plan_id is not None:
        query = query.filter(MealPlanItem.meal_plan_id == plan_id)

    item = query.first()
    if not item:
        return False

    try:
        if soft_delete:
            item.soft_delete()
        else:
            db.delete(item)

        db.commit()
        return True
    except Exception as e:
        db.rollback()
        raise ValueError(f"Delete failed: {str(e)}")