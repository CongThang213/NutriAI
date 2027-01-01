"""Hardening batch 1 regression tests:
1. Admin deleting a user must NOT delete foods/recipes they created (nor recipe_ingredients / portion_presets).
2. generate_meal_plan commits once, computes calories = calories_per_serving * quantity, and rolls back on failure.
3. Water tracking uses Asia/Ho_Chi_Minh timezone consistently.
4. mark_water_nudge_sent(..., commit=False) commits/rolls back atomically with ChatHistory (verified via a fresh session).
"""

from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
import os
from uuid import uuid4

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.models.chat_history import ChatHistory
from app.models.food import Food, PortionPreset
from app.models.meal_plan import MealPlan, MealPlanItem
from app.models.recipe import Recipe, RecipeIngredient
from app.models.user import User, UserGoal
from app.models.user_memory import UserMemory
from app.schemas.meal_plan import MealPlanCreate
from app.services import chat_service, meal_plan_generator, user_memory_service
from app.services.meal_plan_service import create_meal_plan
from app.services.user_memory_service import (
    APP_TZ,
    add_water_log,
    get_water_summary,
)
from app.utils.security import create_access_token, get_password_hash


def _auth(user: User) -> dict[str, str]:
    return {"Authorization": f"Bearer {create_access_token({'sub': str(user.user_id)})}"}


def _real_session_factory():
    url = os.getenv("TEST_DATABASE_URL")
    if not url:
        pytest.fail("TEST_DATABASE_URL must be set to run hardening tests (no skipping).")
    db_name = url.rsplit("/", 1)[-1].split("?")[0]
    if "test" not in db_name and not os.getenv("CI"):
        pytest.fail(f"Refusing to run test on non-test database '{db_name}'.")
    engine = create_engine(url, pool_pre_ping=True)
    return engine, sessionmaker(autocommit=False, autoflush=False, bind=engine)


# ==========================================
# 1. Admin delete user preserves foods/recipes/ingredients/presets
# ==========================================

def test_admin_delete_user_preserves_created_foods_recipes_and_children(
    client, db_session, test_superuser, test_user
):
    food = Food(
        food_id=uuid4(),
        name_vi="Thực phẩm test giữ lại",
        category="protein",
        calories_per_100g=Decimal("150"),
        protein_per_100g=Decimal("20"),
        carbs_per_100g=Decimal("0"),
        fat_per_100g=Decimal("7"),
        is_verified=True,
        created_by=test_user.user_id,
    )
    db_session.add(food)
    db_session.flush()

    food_preset = PortionPreset(
        preset_id=uuid4(),
        food_id=food.food_id,
        size_label="standard",
        display_name_vi="1 phần",
        unit_type="piece",
        unit_display_vi="phần",
        grams=100,
    )
    db_session.add(food_preset)

    recipe = Recipe(
        recipe_id=uuid4(),
        name_vi="Công thức test giữ lại",
        category="Main dish",
        servings=1,
        calories_per_serving=Decimal("320"),
        is_public=True,
        is_verified=True,
        created_by=test_user.user_id,
    )
    db_session.add(recipe)
    db_session.flush()

    ingredient = RecipeIngredient(
        ingredient_id=uuid4(),
        recipe_id=recipe.recipe_id,
        food_id=food.food_id,
        ingredient_name="Thực phẩm test giữ lại",
        quantity=Decimal("100"),
        unit="gram",
    )
    recipe_preset = PortionPreset(
        preset_id=uuid4(),
        recipe_id=recipe.recipe_id,
        size_label="medium",
        display_name_vi="1 tô vừa",
        unit_type="bowl",
        unit_display_vi="tô",
        grams=400,
    )
    db_session.add_all([ingredient, recipe_preset])
    db_session.commit()

    food_id = food.food_id
    recipe_id = recipe.recipe_id
    ingredient_id = ingredient.ingredient_id
    food_preset_id = food_preset.preset_id
    recipe_preset_id = recipe_preset.preset_id
    target_user_id = test_user.user_id

    resp = client.delete(
        f"/api/v1/admin/users/{target_user_id}",
        headers=_auth(test_superuser),
    )
    assert resp.status_code == 204, resp.text

    db_session.expire_all()
    assert db_session.query(User).filter(User.user_id == target_user_id).first() is None

    kept_food = db_session.query(Food).filter(Food.food_id == food_id).first()
    kept_recipe = db_session.query(Recipe).filter(Recipe.recipe_id == recipe_id).first()
    kept_ingredient = (
        db_session.query(RecipeIngredient)
        .filter(RecipeIngredient.ingredient_id == ingredient_id)
        .first()
    )
    kept_food_preset = (
        db_session.query(PortionPreset)
        .filter(PortionPreset.preset_id == food_preset_id)
        .first()
    )
    kept_recipe_preset = (
        db_session.query(PortionPreset)
        .filter(PortionPreset.preset_id == recipe_preset_id)
        .first()
    )

    assert kept_food is not None
    assert kept_food.created_by is None
    assert kept_recipe is not None
    assert kept_recipe.created_by is None
    assert kept_ingredient is not None
    assert kept_food_preset is not None
    assert kept_recipe_preset is not None


# ==========================================
# 2. generate_meal_plan single commit, calories formula, rollback on error
# ==========================================

def _create_goal(db, user_id, daily_calories: int = 1500):
    goal = UserGoal(
        goal_id=uuid4(),
        user_id=user_id,
        goal_type="weight_loss",
        current_weight_kg=Decimal("70"),
        target_weight_kg=Decimal("65"),
        daily_calorie_target=daily_calories,
        is_active=True,
    )
    db.add(goal)
    db.commit()
    return goal


def test_generate_meal_plan_commits_once_and_computes_actual_calories(db_session, test_user, monkeypatch):
    _create_goal(db_session, test_user.user_id, daily_calories=1500)
    # Breakfast target for weight_loss (30%) = 450 kcal.
    # Recipe 510 kcal is within +-20% (360..540).
    recipe = Recipe(
        recipe_id=uuid4(),
        name_vi="Món test calo thực tế",
        category="Main dish",
        servings=1,
        calories_per_serving=Decimal("510.00"),
        protein_per_serving=Decimal("25.00"),
        carbs_per_serving=Decimal("50.00"),
        fat_per_serving=Decimal("15.00"),
        is_public=True,
        is_verified=True,
    )
    db_session.add(recipe)
    db_session.commit()

    def fake_find_matching_recipe(**kwargs):
        if kwargs.get("meal_type") == "breakfast":
            return recipe
        return None

    monkeypatch.setattr(meal_plan_generator, "_find_matching_recipe", fake_find_matching_recipe)
    # Force a quantity whose product differs from target_calories (450 != 510 * 1.0)
    monkeypatch.setattr(meal_plan_generator, "_calculate_quantity", lambda **kwargs: 1.0)

    commit_calls = 0
    real_commit = db_session.commit

    def counting_commit():
        nonlocal commit_calls
        commit_calls += 1
        return real_commit()

    monkeypatch.setattr(db_session, "commit", counting_commit)

    plan = meal_plan_generator.generate_meal_plan(
        db=db_session,
        user_id=test_user.user_id,
        plan_name="Single Commit Plan",
        days=1,
    )

    assert commit_calls == 1
    items = (
        db_session.query(MealPlanItem)
        .filter(MealPlanItem.meal_plan_id == plan.plan_id)
        .all()
    )
    assert len(items) == 1
    item = items[0]
    expected_calories = meal_plan_generator.round_2(recipe.calories_per_serving * item.quantity)
    assert item.calories == expected_calories
    assert item.calories == Decimal("510.00")


def test_generate_meal_plan_rolls_back_and_keeps_old_plan_active_on_error(monkeypatch):
    engine, SessionLocal = _real_session_factory()
    user_id = uuid4()
    recipe_id = uuid4()
    email = f"mp-rollback-{user_id.hex[:8]}@example.com"

    setup_db = SessionLocal()
    try:
        user = User(
            user_id=user_id,
            email=email,
            password_hash=get_password_hash("testpassword123"),
            is_active=True,
            is_admin=False,
        )
        setup_db.add(user)
        setup_db.flush()

        goal = UserGoal(
            goal_id=uuid4(),
            user_id=user_id,
            goal_type="weight_loss",
            current_weight_kg=Decimal("70"),
            target_weight_kg=Decimal("65"),
            daily_calorie_target=1800,
            is_active=True,
        )
        recipe = Recipe(
            recipe_id=recipe_id,
            name_vi="Món test lỗi giữa chừng",
            category="Main dish",
            servings=1,
            calories_per_serving=Decimal("500.00"),
            is_public=True,
            is_verified=True,
        )
        setup_db.add_all([goal, recipe])
        setup_db.commit()

        old_plan = create_meal_plan(
            setup_db,
            user_id,
            MealPlanCreate(
                plan_name="Old Active Plan",
                start_date=date.today(),
                end_date=date.today() + timedelta(days=6),
                is_active=True,
            ),
        )
        old_plan_id = old_plan.plan_id
    finally:
        setup_db.close()

    try:
        run_db = SessionLocal()
        try:
            real_recipe = run_db.query(Recipe).filter(Recipe.recipe_id == recipe_id).first()
            monkeypatch.setattr(meal_plan_generator, "_find_matching_recipe", lambda **kwargs: real_recipe)

            def boom(**kwargs):
                raise RuntimeError("simulated mid-generation failure")

            monkeypatch.setattr(meal_plan_generator, "_calculate_quantity", boom)

            with pytest.raises(RuntimeError, match="simulated mid-generation failure"):
                meal_plan_generator.generate_meal_plan(
                    db=run_db,
                    user_id=user_id,
                    plan_name="Broken Plan",
                    days=2,
                )
        finally:
            run_db.close()

        verify_db = SessionLocal()
        try:
            plans = verify_db.query(MealPlan).filter(MealPlan.user_id == user_id).all()
            assert len(plans) == 1
            assert plans[0].plan_id == old_plan_id
            assert plans[0].is_active is True
        finally:
            verify_db.close()
    finally:
        cleanup_db = SessionLocal()
        try:
            target_user = cleanup_db.query(User).filter(User.user_id == user_id).first()
            if target_user is not None:
                cleanup_db.delete(target_user)
            target_recipe = cleanup_db.query(Recipe).filter(Recipe.recipe_id == recipe_id).first()
            if target_recipe is not None:
                cleanup_db.delete(target_recipe)
            cleanup_db.commit()
        finally:
            cleanup_db.close()
        engine.dispose()


# ==========================================
# 3. Water tracking uses Asia/Ho_Chi_Minh timezone
# ==========================================

def test_water_log_and_summary_use_ho_chi_minh_timezone(db_session, test_user, monkeypatch):
    # 2026-04-25 18:00 UTC == 2026-04-26 01:00 Asia/Ho_Chi_Minh
    late_night_vn_utc = datetime(2026, 4, 25, 18, 0, tzinfo=timezone.utc)
    assert late_night_vn_utc.astimezone(APP_TZ).date() == date(2026, 4, 26)

    result = add_water_log(
        db_session,
        test_user.user_id,
        amount_ml=300,
        logged_at=late_night_vn_utc,
    )
    assert result["total_water_ml"] == 300

    summary_vn_day = get_water_summary(db_session, test_user.user_id, summary_date=date(2026, 4, 26))
    summary_utc_day = get_water_summary(db_session, test_user.user_id, summary_date=date(2026, 4, 25))
    assert summary_vn_day["total_water_ml"] == 300
    assert summary_utc_day["total_water_ml"] == 0

    class FrozenDateTime(datetime):
        @classmethod
        def now(cls, tz=None):
            return late_night_vn_utc.astimezone(tz) if tz else late_night_vn_utc.replace(tzinfo=None)

    monkeypatch.setattr(user_memory_service, "datetime", FrozenDateTime)
    default_summary = get_water_summary(db_session, test_user.user_id)
    assert default_summary["date"] == date(2026, 4, 26)
    assert default_summary["total_water_ml"] == 300


# ==========================================
# 4. mark_water_nudge_sent(commit=False) commits/rolls back with ChatHistory
# ==========================================

class _DummyAsyncResponse:
    status_code = 200

    def json(self):
        return {
            "answer": "Đây là câu trả lời thử nghiệm.",
            "session_id": "sess-hardening-test",
            "sources": [],
            "processing_time_ms": 12,
        }


class _DummyAsyncClient:
    def __init__(self, *args, **kwargs):
        pass

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        return False

    async def post(self, *args, **kwargs):
        return _DummyAsyncResponse()


@pytest.mark.asyncio
async def test_water_nudge_rolls_back_and_commits_atomically_with_chat_history(monkeypatch):
    engine, SessionLocal = _real_session_factory()
    user_id = uuid4()
    email = f"nudge-atomic-{user_id.hex[:8]}@example.com"

    # Setup real committed user + memory
    setup_db = SessionLocal()
    try:
        user = User(
            user_id=user_id,
            email=email,
            password_hash=get_password_hash("testpassword123"),
            is_active=True,
            is_admin=False,
        )
        memory = UserMemory(
            user_id=user_id,
            knowledge={
                "water_tracking": {"daily_target_ml": 2200, "logs_by_date": {}},
                "health_status": "normal",
                "water_nudge": {
                    "enabled": True,
                    "timezone": "Asia/Ho_Chi_Minh",
                    "max_daily": 3,
                    "sent_by_date": {},
                },
            },
            notes=None,
        )
        setup_db.add_all([user, memory])
        setup_db.commit()
    finally:
        setup_db.close()

    monkeypatch.setattr(chat_service.httpx, "AsyncClient", _DummyAsyncClient)

    try:
        # Case A: ChatHistory commit fails -> water nudge counter must NOT be persisted in a fresh session
        fail_db = SessionLocal()
        try:
            fail_user = fail_db.query(User).filter(User.user_id == user_id).first()

            def failing_commit():
                raise RuntimeError("simulated chat history commit failure")

            monkeypatch.setattr(fail_db, "commit", failing_commit)

            with pytest.raises(RuntimeError, match="simulated chat history commit failure"):
                await chat_service.process_user_message(
                    db=fail_db,
                    user=fail_user,
                    question="Hôm nay tôi nên ăn gì?",
                    session_id="sess-hardening-test",
                )
            fail_db.rollback()
        finally:
            fail_db.close()

        verify_fail_db = SessionLocal()
        try:
            chat_count = (
                verify_fail_db.query(ChatHistory)
                .filter(ChatHistory.user_id == user_id)
                .count()
            )
            mem = (
                verify_fail_db.query(UserMemory)
                .filter(UserMemory.user_id == user_id)
                .first()
            )
            assert chat_count == 0
            assert mem.knowledge["water_nudge"]["sent_by_date"] == {}
        finally:
            verify_fail_db.close()

        # Case B: Normal commit -> BOTH ChatHistory and water nudge counter exist in a fresh session
        monkeypatch.undo()
        monkeypatch.setattr(chat_service.httpx, "AsyncClient", _DummyAsyncClient)

        ok_db = SessionLocal()
        try:
            ok_user = ok_db.query(User).filter(User.user_id == user_id).first()
            result = await chat_service.process_user_message(
                db=ok_db,
                user=ok_user,
                question="Hôm nay tôi nên ăn gì?",
                session_id="sess-hardening-test",
            )
            assert result["history_id"] is not None
        finally:
            ok_db.close()

        verify_ok_db = SessionLocal()
        try:
            chat_count = (
                verify_ok_db.query(ChatHistory)
                .filter(ChatHistory.user_id == user_id)
                .count()
            )
            mem = (
                verify_ok_db.query(UserMemory)
                .filter(UserMemory.user_id == user_id)
                .first()
            )
            sent_by_date = mem.knowledge["water_nudge"]["sent_by_date"]
            assert chat_count == 1
            assert sum(sent_by_date.values()) == 1
        finally:
            verify_ok_db.close()
    finally:
        cleanup_db = SessionLocal()
        try:
            target = cleanup_db.query(User).filter(User.user_id == user_id).first()
            if target is not None:
                cleanup_db.delete(target)
                cleanup_db.commit()
        finally:
            cleanup_db.close()
        engine.dispose()
