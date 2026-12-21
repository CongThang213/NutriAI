"""Security and business-rule regression tests for meal plans and goals."""

from datetime import date, timedelta
from decimal import Decimal
from uuid import uuid4

import pytest


def _create_user(db_session, email: str):
    from app.models.user import User
    from app.utils.security import get_password_hash

    user = User(
        user_id=uuid4(),
        email=email,
        password_hash=get_password_hash("TestPass123"),
        is_active=True,
        is_admin=False,
    )
    db_session.add(user)
    db_session.commit()
    return user


def test_meal_plan_analysis_and_regeneration_are_owner_scoped(db_session, test_user):
    from app.models.meal_plan import MealPlan, MealPlanItem
    from app.models.recipe import Recipe
    from app.services.meal_plan_generator import analyze_meal_plan, regenerate_day, generate_shopping_list

    other_user = _create_user(db_session, "other@example.com")

    recipe = Recipe(
        recipe_id=uuid4(),
        name_vi="Test",
        category="Mon chinh",
        servings=1,
        calories_per_serving=Decimal("500"),
        protein_per_serving=Decimal("30"),
        carbs_per_serving=Decimal("40"),
        fat_per_serving=Decimal("15"),
        is_verified=True,
    )
    db_session.add(recipe)
    db_session.commit()

    meal_plan = MealPlan(
        user_id=test_user.user_id,
        plan_name="Owner Plan",
        start_date=date.today(),
        end_date=date.today(),
        is_active=True,
        is_completed=False,
    )
    db_session.add(meal_plan)
    db_session.commit()

    db_session.add(
        MealPlanItem(
            meal_plan_id=meal_plan.plan_id,
            recipe_id=recipe.recipe_id,
            day_date=date.today(),
            meal_type="lunch",
            serving_size_g=Decimal("100"),
            quantity=Decimal("1"),
            calories=Decimal("500"),
            protein_g=Decimal("30"),
            carbs_g=Decimal("40"),
            fat_g=Decimal("15"),
            unit="serving",
            notes="Recipe: Test",
            order_index=0,
        )
    )
    db_session.commit()

    with pytest.raises(ValueError, match="Meal plan not found"):
        analyze_meal_plan(db_session, meal_plan.plan_id, other_user.user_id)

    with pytest.raises(ValueError, match="Meal plan not found"):
        regenerate_day(db_session, meal_plan.plan_id, other_user.user_id, date.today())

    with pytest.raises(ValueError, match="Meal plan not found"):
        generate_shopping_list(db_session, meal_plan.plan_id, other_user.user_id)


def test_goal_update_recalculates_targets_when_weight_or_type_changes(db_session, test_user):
    from app.models.user import UserGoal, UserProfile
    from app.schemas.user import UserGoalUpdate
    from app.services.goal_service import update_goal

    profile = UserProfile(
        user_id=test_user.user_id,
        date_of_birth=date(1990, 1, 1),
        gender="male",
        height_cm=175,
        activity_level="moderately_active",
    )
    db_session.add(profile)

    goal = UserGoal(
        user_id=test_user.user_id,
        goal_type="maintain",
        current_weight_kg=Decimal("70"),
        target_weight_kg=Decimal("70"),
        daily_calorie_target=2200,
        protein_target_g=150,
        carbs_target_g=220,
        fat_target_g=70,
        is_active=True,
    )
    db_session.add(goal)
    db_session.commit()

    updated = update_goal(
        db_session,
        test_user.user_id,
        goal.goal_id,
        UserGoalUpdate(
            goal_type="weight_loss",
            current_weight_kg=Decimal("80"),
            target_date=date.today() + timedelta(days=60),
        ),
    )

    assert updated.goal_type == "weight_loss"
    assert updated.current_weight_kg == Decimal("80")
    assert updated.daily_calorie_target != 2200
    assert updated.protein_target_g is not None
    assert updated.carbs_target_g is not None
    assert updated.fat_target_g is not None
