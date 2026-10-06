"""
Unit tests for M10-A Meal Plan backend foundation.

Covers:
1. Pydantic schema validation (Food vs Recipe exclusivity, constraints)
2. Meal Plan CRUD operations
3. Active-plan invariant (service auto-deactivation and DB unique index)
4. Meal Plan Item CRUD and snapshot nutrition calculations (Food and Recipe)
5. Date bounds validation and item protection
6. User ownership isolation
"""

import pytest
from datetime import date, timedelta
from decimal import Decimal
from uuid import uuid4
from pydantic import ValidationError

from app.models.meal_plan import MealPlan, MealPlanItem
from app.models.food import Food, PortionPreset
from app.models.recipe import Recipe
from app.models.user import User
from app.utils.security import get_password_hash
from app.schemas.meal_plan import (
    MealPlanCreate,
    MealPlanUpdate,
    MealPlanItemCreate,
    MealPlanItemUpdate,
)
from app.services.meal_plan_service import (
    create_meal_plan,
    get_meal_plan,
    get_active_meal_plan,
    get_user_meal_plans,
    get_meal_plan_with_items,
    update_meal_plan,
    activate_meal_plan,
    mark_plan_completed,
    delete_meal_plan,
    add_meal_plan_item,
    update_meal_plan_item,
    delete_meal_plan_item,
)


# ==========================================
# TEST FIXTURES / HELPERS
# ==========================================

def _create_user(db_session, email: str = None) -> User:
    email = email or f"user_{uuid4().hex[:8]}@example.com"
    user = User(
        user_id=uuid4(),
        email=email,
        password_hash=get_password_hash("Secret123!"),
        is_active=True,
        is_admin=False,
    )
    db_session.add(user)
    db_session.commit()
    return user


def _create_food(db_session, name: str = "Gạo lứt") -> Food:
    food = Food(
        food_id=uuid4(),
        name_vi=name,
        category="Ngũ cốc",
        calories_per_100g=Decimal("111.00"),
        protein_per_100g=Decimal("2.60"),
        carbs_per_100g=Decimal("23.00"),
        fat_per_100g=Decimal("0.90"),
        is_verified=True,
    )
    db_session.add(food)
    db_session.commit()
    return food


def _create_recipe(db_session, name: str = "Phở bò", calories: Decimal = Decimal("450.00")) -> Recipe:
    recipe = Recipe(
        recipe_id=uuid4(),
        name_vi=name,
        category="Món chính",
        servings=1,
        calories_per_serving=calories,
        protein_per_serving=Decimal("25.00"),
        carbs_per_serving=Decimal("55.00"),
        fat_per_serving=Decimal("12.00"),
        is_verified=True,
    )
    db_session.add(recipe)
    db_session.commit()
    return recipe


# ==========================================
# 1. SCHEMA VALIDATION TESTS
# ==========================================

def test_meal_plan_item_schema_food_only_valid():
    food_id = uuid4()
    item = MealPlanItemCreate(
        food_id=food_id,
        day_date=date(2026, 10, 10),
        meal_type="breakfast",
        serving_size_g=Decimal("150.0"),
        quantity=Decimal("1.5"),
    )
    assert item.food_id == food_id
    assert item.recipe_id is None
    assert item.quantity == Decimal("1.5")


def test_meal_plan_item_schema_recipe_only_valid():
    recipe_id = uuid4()
    item = MealPlanItemCreate(
        recipe_id=recipe_id,
        day_date=date(2026, 10, 10),
        meal_type="lunch",
        quantity=Decimal("1.0"),
    )
    assert item.recipe_id == recipe_id
    assert item.food_id is None


def test_meal_plan_item_schema_both_rejected():
    with pytest.raises(ValidationError) as exc:
        MealPlanItemCreate(
            food_id=uuid4(),
            recipe_id=uuid4(),
            day_date=date(2026, 10, 10),
            meal_type="lunch",
        )
    assert "chính xác một trong hai" in str(exc.value)


def test_meal_plan_item_schema_neither_rejected():
    with pytest.raises(ValidationError) as exc:
        MealPlanItemCreate(
            day_date=date(2026, 10, 10),
            meal_type="dinner",
        )
    assert "chính xác một trong hai" in str(exc.value)


def test_meal_plan_item_schema_invalid_quantity():
    with pytest.raises(ValidationError):
        MealPlanItemCreate(
            food_id=uuid4(),
            day_date=date(2026, 10, 10),
            meal_type="snack",
            quantity=Decimal("0"),
        )


def test_meal_plan_item_schema_invalid_serving_size():
    with pytest.raises(ValidationError):
        MealPlanItemCreate(
            food_id=uuid4(),
            day_date=date(2026, 10, 10),
            meal_type="breakfast",
            serving_size_g=Decimal("-10.0"),
        )


def test_meal_plan_item_schema_invalid_meal_type():
    with pytest.raises(ValidationError):
        MealPlanItemCreate(
            food_id=uuid4(),
            day_date=date(2026, 10, 10),
            meal_type="brunch",
        )


def test_meal_plan_create_schema_invalid_dates():
    with pytest.raises(ValidationError) as exc:
        MealPlanCreate(
            plan_name="Invalid Dates Plan",
            start_date=date(2026, 10, 20),
            end_date=date(2026, 10, 10),
        )
    assert "End date must be after or equal to start date" in str(exc.value)


def test_meal_plan_create_schema_duration_over_90_days():
    with pytest.raises(ValidationError) as exc:
        MealPlanCreate(
            plan_name="Too Long Plan",
            start_date=date(2026, 1, 1),
            end_date=date(2026, 5, 1),
        )
    assert "cannot exceed 90 days" in str(exc.value)


# ==========================================
# 2. MEAL PLAN CRUD TESTS
# ==========================================

def test_create_meal_plan_success(db_session, test_user):
    plan_data = MealPlanCreate(
        plan_name="My 7-Day Plan",
        start_date=date(2026, 10, 1),
        end_date=date(2026, 10, 7),
        prep_time_minutes=30,
        cook_time_minutes=45,
        servings=2,
        difficulty_level="easy",
        preferences={"tags": ["healthy"]},
        is_active=True,
    )
    plan = create_meal_plan(db_session, test_user.user_id, plan_data)
    assert plan.plan_id is not None
    assert plan.user_id == test_user.user_id
    assert plan.plan_name == "My 7-Day Plan"
    assert plan.duration_days == 7
    assert plan.is_active is True
    assert plan.is_completed is False


def test_update_meal_plan_metadata(db_session, test_user):
    plan = create_meal_plan(
        db_session,
        test_user.user_id,
        MealPlanCreate(
            plan_name="Initial Name",
            start_date=date(2026, 10, 1),
            end_date=date(2026, 10, 5),
        ),
    )

    updated = update_meal_plan(
        db_session,
        test_user.user_id,
        plan.plan_id,
        MealPlanUpdate(plan_name="Updated Name", difficulty_level="medium", servings=3),
    )
    assert updated.plan_name == "Updated Name"
    assert updated.difficulty_level == "medium"
    assert updated.servings == 3


def test_update_meal_plan_date_bounds_protection(db_session, test_user):
    food = _create_food(db_session)
    plan = create_meal_plan(
        db_session,
        test_user.user_id,
        MealPlanCreate(
            plan_name="Week Plan",
            start_date=date(2026, 10, 1),
            end_date=date(2026, 10, 7),
        ),
    )
    # Add an item on 2026-10-07
    add_meal_plan_item(
        db_session,
        test_user.user_id,
        plan.plan_id,
        MealPlanItemCreate(
            food_id=food.food_id,
            day_date=date(2026, 10, 7),
            meal_type="dinner",
            serving_size_g=Decimal("100"),
            quantity=Decimal("1"),
        ),
    )

    # Shortening plan to 2026-10-05 must be rejected because item on 10-07 would fall out of range
    with pytest.raises(ValueError, match="Cannot update meal plan dates"):
        update_meal_plan(
            db_session,
            test_user.user_id,
            plan.plan_id,
            MealPlanUpdate(end_date=date(2026, 10, 5)),
        )


def test_delete_meal_plan_soft_delete(db_session, test_user):
    plan = create_meal_plan(
        db_session,
        test_user.user_id,
        MealPlanCreate(
            plan_name="Plan to Delete",
            start_date=date(2026, 10, 1),
            end_date=date(2026, 10, 3),
            is_active=True,
        ),
    )
    success = delete_meal_plan(db_session, test_user.user_id, plan.plan_id)
    assert success is True

    # Plan is marked deleted and active status released
    deleted_plan = db_session.query(MealPlan).filter(MealPlan.plan_id == plan.plan_id).first()
    assert deleted_plan.is_deleted is True
    assert deleted_plan.is_active is False

    # Not found via service getter
    assert get_meal_plan(db_session, test_user.user_id, plan.plan_id) is None


def test_mark_plan_completed(db_session, test_user):
    plan = create_meal_plan(
        db_session,
        test_user.user_id,
        MealPlanCreate(
            plan_name="Plan to Complete",
            start_date=date(2026, 10, 1),
            end_date=date(2026, 10, 3),
            is_active=True,
        ),
    )
    completed = mark_plan_completed(db_session, test_user.user_id, plan.plan_id)
    assert completed.is_completed is True
    assert completed.is_active is False


# ==========================================
# 3. ACTIVE-PLAN INVARIANT TESTS
# ==========================================

def test_activating_plan_deactivates_previous_active_plan(db_session, test_user):
    plan1 = create_meal_plan(
        db_session,
        test_user.user_id,
        MealPlanCreate(
            plan_name="Plan 1",
            start_date=date(2026, 10, 1),
            end_date=date(2026, 10, 7),
            is_active=True,
        ),
    )
    plan2 = create_meal_plan(
        db_session,
        test_user.user_id,
        MealPlanCreate(
            plan_name="Plan 2",
            start_date=date(2026, 10, 8),
            end_date=date(2026, 10, 14),
            is_active=False,
        ),
    )

    assert plan1.is_active is True
    assert plan2.is_active is False

    # Activate Plan 2
    activate_meal_plan(db_session, test_user.user_id, plan2.plan_id)

    db_session.refresh(plan1)
    db_session.refresh(plan2)
    assert plan1.is_active is False
    assert plan2.is_active is True
    assert get_active_meal_plan(db_session, test_user.user_id).plan_id == plan2.plan_id


def test_creating_active_plan_deactivates_previous_active_plan(db_session, test_user):
    plan1 = create_meal_plan(
        db_session,
        test_user.user_id,
        MealPlanCreate(
            plan_name="Plan 1",
            start_date=date(2026, 10, 1),
            end_date=date(2026, 10, 7),
            is_active=True,
        ),
    )
    assert plan1.is_active is True

    # Create Plan 2 with is_active=True
    plan2 = create_meal_plan(
        db_session,
        test_user.user_id,
        MealPlanCreate(
            plan_name="Plan 2",
            start_date=date(2026, 10, 8),
            end_date=date(2026, 10, 14),
            is_active=True,
        ),
    )

    db_session.refresh(plan1)
    assert plan1.is_active is False
    assert plan2.is_active is True


def test_completing_active_plan_leaves_zero_active_plans(db_session, test_user):
    plan = create_meal_plan(
        db_session,
        test_user.user_id,
        MealPlanCreate(
            plan_name="Active Plan",
            start_date=date(2026, 10, 1),
            end_date=date(2026, 10, 7),
            is_active=True,
        ),
    )
    mark_plan_completed(db_session, test_user.user_id, plan.plan_id)
    assert get_active_meal_plan(db_session, test_user.user_id) is None


def test_deleting_active_plan_leaves_zero_active_plans(db_session, test_user):
    plan = create_meal_plan(
        db_session,
        test_user.user_id,
        MealPlanCreate(
            plan_name="Active Plan",
            start_date=date(2026, 10, 1),
            end_date=date(2026, 10, 7),
            is_active=True,
        ),
    )
    delete_meal_plan(db_session, test_user.user_id, plan.plan_id)
    assert get_active_meal_plan(db_session, test_user.user_id) is None


def test_database_partial_unique_index_enforces_single_active_plan(db_session, test_user):
    from sqlalchemy.exc import IntegrityError

    plan1 = MealPlan(
        user_id=test_user.user_id,
        plan_name="Plan Direct 1",
        start_date=date(2026, 10, 1),
        end_date=date(2026, 10, 7),
        is_active=True,
        is_completed=False,
    )
    db_session.add(plan1)
    db_session.commit()

    # Bypassing service layer and attempting to insert a 2nd active plan for the same user
    plan2 = MealPlan(
        user_id=test_user.user_id,
        plan_name="Plan Direct 2",
        start_date=date(2026, 10, 8),
        end_date=date(2026, 10, 14),
        is_active=True,
        is_completed=False,
    )
    db_session.add(plan2)
    with pytest.raises(IntegrityError) as exc:
        db_session.commit()
    assert "one_active_meal_plan_per_user_idx" in str(exc.value)
    db_session.rollback()


# ==========================================
# 4. MEAL PLAN ITEM & NUTRITION SNAPSHOT TESTS
# ==========================================

def test_add_food_item_snapshot_nutrition(db_session, test_user):
    food = _create_food(db_session)
    plan = create_meal_plan(
        db_session,
        test_user.user_id,
        MealPlanCreate(
            plan_name="Nutrition Test Plan",
            start_date=date(2026, 10, 1),
            end_date=date(2026, 10, 7),
        ),
    )

    # 150g x 1.0 servings = 150g total
    # ratio = 150 / 100 = 1.5
    # calories = 111.00 * 1.5 = 166.50
    # protein = 2.60 * 1.5 = 3.90
    # carbs = 23.00 * 1.5 = 34.50
    # fat = 0.90 * 1.5 = 1.35
    item = add_meal_plan_item(
        db_session,
        test_user.user_id,
        plan.plan_id,
        MealPlanItemCreate(
            food_id=food.food_id,
            day_date=date(2026, 10, 2),
            meal_type="breakfast",
            serving_size_g=Decimal("150.0"),
            quantity=Decimal("1.0"),
        ),
    )

    assert item.food_id == food.food_id
    assert item.recipe_id is None
    assert item.calories == Decimal("166.50")
    assert item.protein_g == Decimal("3.90")
    assert item.carbs_g == Decimal("34.50")
    assert item.fat_g == Decimal("1.35")


def test_add_recipe_item_snapshot_nutrition(db_session, test_user):
    recipe = _create_recipe(db_session, name="Phở bò tái", calories=Decimal("450.00"))
    plan = create_meal_plan(
        db_session,
        test_user.user_id,
        MealPlanCreate(
            plan_name="Recipe Plan",
            start_date=date(2026, 10, 1),
            end_date=date(2026, 10, 7),
        ),
    )

    # Default reference portion for recipe without preset is 400g
    # 2 servings of 400g -> ratio = (400 * 2.0) / 400 = 2.0
    # calories = 450 * 2 = 900.00
    # protein = 25 * 2 = 50.00
    # carbs = 55 * 2 = 110.00
    # fat = 12 * 2 = 24.00
    item = add_meal_plan_item(
        db_session,
        test_user.user_id,
        plan.plan_id,
        MealPlanItemCreate(
            recipe_id=recipe.recipe_id,
            day_date=date(2026, 10, 3),
            meal_type="lunch",
            quantity=Decimal("2.0"),
        ),
    )

    assert item.recipe_id == recipe.recipe_id
    assert item.food_id is None
    assert item.serving_size_g == Decimal("400")
    assert item.calories == Decimal("900.00")
    assert item.protein_g == Decimal("50.00")
    assert item.carbs_g == Decimal("110.00")
    assert item.fat_g == Decimal("24.00")


def test_item_date_bounds_validation(db_session, test_user):
    food = _create_food(db_session)
    plan = create_meal_plan(
        db_session,
        test_user.user_id,
        MealPlanCreate(
            plan_name="Bounds Plan",
            start_date=date(2026, 10, 3),
            end_date=date(2026, 10, 5),
        ),
    )

    # Date before start_date rejected
    with pytest.raises(ValueError, match="Date must be between"):
        add_meal_plan_item(
            db_session,
            test_user.user_id,
            plan.plan_id,
            MealPlanItemCreate(
                food_id=food.food_id,
                day_date=date(2026, 10, 2),
                meal_type="breakfast",
            ),
        )

    # Date after end_date rejected
    with pytest.raises(ValueError, match="Date must be between"):
        add_meal_plan_item(
            db_session,
            test_user.user_id,
            plan.plan_id,
            MealPlanItemCreate(
                food_id=food.food_id,
                day_date=date(2026, 10, 6),
                meal_type="dinner",
            ),
        )

    # Inside range accepted
    valid_item = add_meal_plan_item(
        db_session,
        test_user.user_id,
        plan.plan_id,
        MealPlanItemCreate(
            food_id=food.food_id,
            day_date=date(2026, 10, 4),
            meal_type="lunch",
        ),
    )
    assert valid_item.item_id is not None


def test_item_quantity_update_recalculates_snapshot(db_session, test_user):
    recipe = _create_recipe(db_session, name="Cơm tấm", calories=Decimal("600.00"))
    plan = create_meal_plan(
        db_session,
        test_user.user_id,
        MealPlanCreate(
            plan_name="Update Qty Plan",
            start_date=date(2026, 10, 1),
            end_date=date(2026, 10, 7),
        ),
    )

    item = add_meal_plan_item(
        db_session,
        test_user.user_id,
        plan.plan_id,
        MealPlanItemCreate(
            recipe_id=recipe.recipe_id,
            day_date=date(2026, 10, 2),
            meal_type="lunch",
            quantity=Decimal("1.0"),
        ),
    )
    assert item.calories == Decimal("600.00")

    # Update quantity to 1.5
    updated = update_meal_plan_item(
        db_session,
        test_user.user_id,
        plan.plan_id,
        item.item_id,
        MealPlanItemUpdate(quantity=Decimal("1.5")),
    )
    assert updated.quantity == Decimal("1.5")
    assert updated.calories == Decimal("900.00")
    assert updated.protein_g == Decimal("37.50")


def test_item_serving_size_update_recalculates_snapshot(db_session, test_user):
    food = _create_food(db_session, name="Ức gà luộc")
    # 100g ức gà: 111 kcal
    plan = create_meal_plan(
        db_session,
        test_user.user_id,
        MealPlanCreate(
            plan_name="Portion Test",
            start_date=date(2026, 10, 1),
            end_date=date(2026, 10, 7),
        ),
    )

    item = add_meal_plan_item(
        db_session,
        test_user.user_id,
        plan.plan_id,
        MealPlanItemCreate(
            food_id=food.food_id,
            day_date=date(2026, 10, 2),
            meal_type="lunch",
            serving_size_g=Decimal("100.0"),
            quantity=Decimal("1.0"),
        ),
    )
    assert item.calories == Decimal("111.00")

    # Update serving size to 200g
    updated = update_meal_plan_item(
        db_session,
        test_user.user_id,
        plan.plan_id,
        item.item_id,
        MealPlanItemUpdate(serving_size_g=Decimal("200.0")),
    )
    assert updated.serving_size_g == Decimal("200.0")
    assert updated.calories == Decimal("222.00")
    assert updated.protein_g == Decimal("5.20")


def test_item_delete_operation(db_session, test_user):
    food = _create_food(db_session)
    plan = create_meal_plan(
        db_session,
        test_user.user_id,
        MealPlanCreate(
            plan_name="Item Delete Plan",
            start_date=date(2026, 10, 1),
            end_date=date(2026, 10, 7),
        ),
    )
    item = add_meal_plan_item(
        db_session,
        test_user.user_id,
        plan.plan_id,
        MealPlanItemCreate(
            food_id=food.food_id,
            day_date=date(2026, 10, 2),
            meal_type="snack",
        ),
    )

    deleted = delete_meal_plan_item(db_session, test_user.user_id, item.item_id, plan.plan_id)
    assert deleted is True

    # Item is marked deleted
    db_item = db_session.query(MealPlanItem).filter(MealPlanItem.item_id == item.item_id).first()
    assert db_item.is_deleted is True


# ==========================================
# 5. USER OWNERSHIP ISOLATION TESTS
# ==========================================

def test_meal_plan_user_ownership_isolation(db_session, test_user):
    other_user = _create_user(db_session, "stranger@example.com")
    food = _create_food(db_session)

    # test_user owns plan
    plan = create_meal_plan(
        db_session,
        test_user.user_id,
        MealPlanCreate(
            plan_name="Secret Plan",
            start_date=date(2026, 10, 1),
            end_date=date(2026, 10, 7),
        ),
    )
    item = add_meal_plan_item(
        db_session,
        test_user.user_id,
        plan.plan_id,
        MealPlanItemCreate(
            food_id=food.food_id,
            day_date=date(2026, 10, 2),
            meal_type="breakfast",
        ),
    )

    # other_user cannot view plan
    assert get_meal_plan(db_session, other_user.user_id, plan.plan_id) is None
    assert get_meal_plan_with_items(db_session, other_user.user_id, plan.plan_id) is None

    # other_user cannot update plan
    with pytest.raises(ValueError, match="Meal plan not found or access denied"):
        update_meal_plan(db_session, other_user.user_id, plan.plan_id, {"plan_name": "Hacked"})

    # other_user cannot activate plan
    with pytest.raises(ValueError, match="Meal plan not found or access denied"):
        activate_meal_plan(db_session, other_user.user_id, plan.plan_id)

    # other_user cannot add items to plan
    with pytest.raises(ValueError, match="Meal plan not found or access denied"):
        add_meal_plan_item(
            db_session,
            other_user.user_id,
            plan.plan_id,
            MealPlanItemCreate(
                food_id=food.food_id,
                day_date=date(2026, 10, 3),
                meal_type="lunch",
            ),
        )

    # other_user cannot update item
    with pytest.raises(ValueError, match="Meal plan not found or access denied"):
        update_meal_plan_item(
            db_session,
            other_user.user_id,
            plan.plan_id,
            item.item_id,
            MealPlanItemUpdate(quantity=Decimal("5.0")),
        )

    # other_user cannot delete item
    assert delete_meal_plan_item(db_session, other_user.user_id, item.item_id, plan.plan_id) is False

    # other_user cannot complete plan
    with pytest.raises(ValueError, match="Meal plan not found or access denied"):
        mark_plan_completed(db_session, other_user.user_id, plan.plan_id)

    # other_user cannot delete plan
    assert delete_meal_plan(db_session, other_user.user_id, plan.plan_id) is False

    # other_user listing plans does not leak test_user's plan
    other_plans = get_user_meal_plans(db_session, other_user.user_id)
    assert plan.plan_id not in [p.plan_id for p in other_plans]

    # test_user active plan is not returned as other_user's active plan
    assert get_active_meal_plan(db_session, other_user.user_id) is None

    # Cross-plan tampering: other_user owns their own plan, but tries to access/modify test_user's item
    other_plan = create_meal_plan(
        db_session,
        other_user.user_id,
        MealPlanCreate(
            plan_name="Other's Own Plan",
            start_date=date(2026, 10, 1),
            end_date=date(2026, 10, 7),
        ),
    )
    with pytest.raises(ValueError, match="Meal plan item not found or access denied"):
        update_meal_plan_item(
            db_session,
            other_user.user_id,
            other_plan.plan_id,
            item.item_id,
            MealPlanItemUpdate(quantity=Decimal("3.0")),
        )
    assert delete_meal_plan_item(db_session, other_user.user_id, item.item_id, other_plan.plan_id) is False
