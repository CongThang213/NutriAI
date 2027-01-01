"""Tests for uq_portion_preset_item_size UNIQUE NULLS NOT DISTINCT (PostgreSQL 15+)."""

from decimal import Decimal
import os
from uuid import uuid4

import pytest
from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker

from app.models.food import Food, PortionPreset
from app.models.recipe import Recipe


def _real_session_factory():
    url = os.getenv("TEST_DATABASE_URL")
    if not url:
        pytest.fail("TEST_DATABASE_URL must be set to run portion preset uniqueness tests (no skipping).")
    db_name = url.rsplit("/", 1)[-1].split("?")[0]
    if "test" not in db_name and not os.getenv("CI"):
        pytest.fail(f"Refusing to run test on non-test database '{db_name}'.")
    engine = create_engine(url, pool_pre_ping=True)
    return engine, sessionmaker(autocommit=False, autoflush=False, bind=engine)


def test_duplicate_food_preset_with_null_recipe_is_rejected():
    engine, SessionLocal = _real_session_factory()
    food_id = uuid4()

    db = SessionLocal()
    try:
        food = Food(
            food_id=food_id,
            name_vi="Food test unique preset",
            category="protein",
            calories_per_100g=Decimal("100"),
            protein_per_100g=Decimal("10"),
            carbs_per_100g=Decimal("5"),
            fat_per_100g=Decimal("2"),
            is_verified=True,
        )
        db.add(food)
        db.flush()

        p1 = PortionPreset(
            preset_id=uuid4(),
            food_id=food_id,
            recipe_id=None,
            size_label="medium",
            display_name_vi="1 phần vừa",
            unit_type="piece",
            unit_display_vi="phần",
            grams=100,
        )
        db.add(p1)
        db.commit()

        p2 = PortionPreset(
            preset_id=uuid4(),
            food_id=food_id,
            recipe_id=None,
            size_label="medium",
            display_name_vi="1 phần vừa trùng",
            unit_type="piece",
            unit_display_vi="phần",
            grams=120,
        )
        db.add(p2)
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()
    finally:
        cleanup = db.query(Food).filter(Food.food_id == food_id).first()
        if cleanup is not None:
            db.delete(cleanup)
            db.commit()
        db.close()
        engine.dispose()


def test_duplicate_recipe_preset_with_null_food_is_rejected():
    engine, SessionLocal = _real_session_factory()
    recipe_id = uuid4()

    db = SessionLocal()
    try:
        recipe = Recipe(
            recipe_id=recipe_id,
            name_vi="Recipe test unique preset",
            category="Main dish",
            servings=1,
            calories_per_serving=Decimal("350"),
            is_public=True,
            is_verified=True,
        )
        db.add(recipe)
        db.flush()

        p1 = PortionPreset(
            preset_id=uuid4(),
            food_id=None,
            recipe_id=recipe_id,
            size_label="large",
            display_name_vi="1 tô lớn",
            unit_type="bowl",
            unit_display_vi="tô",
            grams=600,
        )
        db.add(p1)
        db.commit()

        p2 = PortionPreset(
            preset_id=uuid4(),
            food_id=None,
            recipe_id=recipe_id,
            size_label="large",
            display_name_vi="1 tô lớn trùng",
            unit_type="bowl",
            unit_display_vi="tô",
            grams=650,
        )
        db.add(p2)
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()
    finally:
        cleanup = db.query(Recipe).filter(Recipe.recipe_id == recipe_id).first()
        if cleanup is not None:
            db.delete(cleanup)
            db.commit()
        db.close()
        engine.dispose()


def test_same_size_label_on_different_foods_is_allowed():
    engine, SessionLocal = _real_session_factory()
    food_a_id = uuid4()
    food_b_id = uuid4()

    db = SessionLocal()
    try:
        food_a = Food(
            food_id=food_a_id,
            name_vi="Food A same size",
            category="protein",
            calories_per_100g=Decimal("100"),
            protein_per_100g=Decimal("10"),
            carbs_per_100g=Decimal("5"),
            fat_per_100g=Decimal("2"),
            is_verified=True,
        )
        food_b = Food(
            food_id=food_b_id,
            name_vi="Food B same size",
            category="protein",
            calories_per_100g=Decimal("120"),
            protein_per_100g=Decimal("12"),
            carbs_per_100g=Decimal("4"),
            fat_per_100g=Decimal("3"),
            is_verified=True,
        )
        db.add_all([food_a, food_b])
        db.flush()

        p_a = PortionPreset(
            preset_id=uuid4(),
            food_id=food_a_id,
            recipe_id=None,
            size_label="medium",
            display_name_vi="1 phần vừa A",
            unit_type="piece",
            unit_display_vi="phần",
            grams=100,
        )
        p_b = PortionPreset(
            preset_id=uuid4(),
            food_id=food_b_id,
            recipe_id=None,
            size_label="medium",
            display_name_vi="1 phần vừa B",
            unit_type="piece",
            unit_display_vi="phần",
            grams=110,
        )
        db.add_all([p_a, p_b])
        db.commit()

        count = (
            db.query(PortionPreset)
            .filter(PortionPreset.food_id.in_([food_a_id, food_b_id]))
            .count()
        )
        assert count == 2
    finally:
        for fid in (food_a_id, food_b_id):
            cleanup = db.query(Food).filter(Food.food_id == fid).first()
            if cleanup is not None:
                db.delete(cleanup)
        db.commit()
        db.close()
        engine.dispose()
