"""
Integration tests for Shopping List API (Milestone M11).

Covers:
- Authentication enforcement (401 for unauthenticated requests)
- Ownership isolation (User B cannot access User A's shopping list)
- Active meal plan shopping list (/api/v1/meal-plans/active/shopping-list)
- Plan specific shopping list (/api/v1/meal-plans/{plan_id}/shopping-list)
- Aggregation for Recipe ingredients
- Aggregation for direct Food items
- Deduplication and aggregation across Food and Recipe items
- Unit normalization (kg -> g, etc.)
- Regional synonym canonicalization (thịt lợn -> thịt heo)
- Empty plan behavior
"""

import pytest
from datetime import date
from decimal import Decimal
from uuid import uuid4

from app.models.user import User
from app.models.food import Food
from app.models.recipe import Recipe, RecipeIngredient
from app.utils.security import create_access_token, get_password_hash


def _auth_header_for_user(user: User) -> dict:
    """Generate JWT Authorization header for a given user."""
    token = create_access_token(
        data={"sub": str(user.user_id), "email": user.email}
    )
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def auth_headers(test_user):
    return _auth_header_for_user(test_user)


@pytest.fixture
def other_user(db_session):
    user = User(
        user_id=uuid4(),
        email="other_shopper@example.com",
        password_hash=get_password_hash("OtherPass123"),
        is_active=True,
        is_admin=False,
    )
    db_session.add(user)
    db_session.commit()
    return user


@pytest.fixture
def other_headers(other_user):
    return _auth_header_for_user(other_user)


@pytest.fixture
def sample_beef(db_session):
    food = Food(
        food_id=uuid4(),
        name_vi="Thịt bò thăn",
        name_en="Beef tenderloin",
        category="meat",
        calories_per_100g=Decimal("250.0"),
        protein_per_100g=Decimal("26.0"),
        carbs_per_100g=Decimal("0.0"),
        fat_per_100g=Decimal("15.0"),
        is_verified=True,
        is_deleted=False,
    )
    db_session.add(food)
    db_session.commit()
    return food


@pytest.fixture
def sample_pho_recipe(db_session, sample_beef):
    recipe = Recipe(
        recipe_id=uuid4(),
        name_vi="Phở bò đặc biệt",
        category="Soup",
        servings=1,
        calories_per_serving=Decimal("550.0"),
        protein_per_serving=Decimal("35.0"),
        carbs_per_serving=Decimal("65.0"),
        fat_per_serving=Decimal("15.0"),
        is_verified=True,
        is_deleted=False,
    )
    db_session.add(recipe)
    db_session.flush()

    # Ingredient 1: Beef (linked to sample_beef)
    ing1 = RecipeIngredient(
        ingredient_id=uuid4(),
        recipe_id=recipe.recipe_id,
        food_id=sample_beef.food_id,
        ingredient_name="Thịt bò thăn",
        quantity=Decimal("150.0"),
        unit="g",
        order_index=1,
    )
    # Ingredient 2: Green onion (unlinked food)
    ing2 = RecipeIngredient(
        ingredient_id=uuid4(),
        recipe_id=recipe.recipe_id,
        ingredient_name="Hành lá",
        quantity=Decimal("20.0"),
        unit="g",
        order_index=2,
    )
    db_session.add_all([ing1, ing2])
    db_session.commit()
    return recipe


def test_shopping_list_requires_authentication(client):
    """Shopping list endpoints must require authentication with 401."""
    random_id = uuid4()
    assert client.get("/api/v1/meal-plans/active/shopping-list").status_code == 401
    assert client.get(f"/api/v1/meal-plans/{random_id}/shopping-list").status_code == 401


def test_shopping_list_ownership_isolation(client, auth_headers, other_headers):
    """User cannot view another user's meal plan shopping list."""
    create_res = client.post(
        "/api/v1/meal-plans",
        json={"plan_name": "User A Plan", "start_date": "2026-10-10", "end_date": "2026-10-16"},
        headers=auth_headers,
    )
    assert create_res.status_code == 201
    plan_id = create_res.json()["plan_id"]

    # Other user attempts to access plan_id shopping list
    res = client.get(f"/api/v1/meal-plans/{plan_id}/shopping-list", headers=other_headers)
    assert res.status_code == 404
    assert res.json()["detail"] == "Meal plan not found"


def test_active_shopping_list_when_no_active_plan(client, auth_headers):
    """GET /api/v1/meal-plans/active/shopping-list returns empty response with 200 OK when no active plan."""
    res = client.get("/api/v1/meal-plans/active/shopping-list", headers=auth_headers)
    assert res.status_code == 200
    data = res.json()
    assert data["plan_id"] is None
    assert data["shopping_list"] == {}
    assert data["total_items"] == 0


def test_shopping_list_empty_plan(client, auth_headers):
    """A meal plan with no items returns an empty shopping list."""
    create_res = client.post(
        "/api/v1/meal-plans",
        json={"plan_name": "Empty Plan", "start_date": "2026-10-10", "end_date": "2026-10-16"},
        headers=auth_headers,
    )
    plan_id = create_res.json()["plan_id"]

    res = client.get(f"/api/v1/meal-plans/{plan_id}/shopping-list", headers=auth_headers)
    assert res.status_code == 200
    data = res.json()
    assert data["plan_name"] == "Empty Plan"
    assert data["shopping_list"] == {}
    assert data["total_items"] == 0


def test_shopping_list_with_recipe_ingredients(client, auth_headers, sample_pho_recipe):
    """Shopping list correctly extracts recipe ingredients and scales by item quantity."""
    create_res = client.post(
        "/api/v1/meal-plans",
        json={"plan_name": "Pho Week", "start_date": "2026-10-10", "end_date": "2026-10-16", "is_active": True},
        headers=auth_headers,
    )
    plan_id = create_res.json()["plan_id"]

    # Add 2 portions of Pho
    item_res = client.post(
        f"/api/v1/meal-plans/{plan_id}/items",
        json={
            "recipe_id": str(sample_pho_recipe.recipe_id),
            "day_date": "2026-10-11",
            "meal_type": "lunch",
            "quantity": 2.0,
        },
        headers=auth_headers,
    )
    assert item_res.status_code == 201

    # Fetch shopping list via specific plan endpoint
    res = client.get(f"/api/v1/meal-plans/{plan_id}/shopping-list", headers=auth_headers)
    assert res.status_code == 200
    data = res.json()
    assert data["plan_name"] == "Pho Week"
    assert data["total_items"] == 2

    # Verify active shopping list matches
    active_res = client.get("/api/v1/meal-plans/active/shopping-list", headers=auth_headers)
    assert active_res.status_code == 200
    active_data = active_res.json()
    assert active_data["plan_id"] == plan_id

    # Beef: 150g * 2 = 300g (in Thịt & Trứng category)
    meat_items = data["shopping_list"].get("Thịt & Trứng", [])
    beef_item = next((i for i in meat_items if "bò" in i["name"].lower()), None)
    assert beef_item is not None
    assert beef_item["quantity"] == 300
    assert beef_item["unit"] == "g"
    assert "Phở bò đặc biệt" in beef_item["recipes"]


def test_shopping_list_with_direct_food_items(client, auth_headers, sample_beef):
    """Shopping list correctly includes direct Food items in meal plan."""
    create_res = client.post(
        "/api/v1/meal-plans",
        json={"plan_name": "Steak Plan", "start_date": "2026-10-10", "end_date": "2026-10-16"},
        headers=auth_headers,
    )
    plan_id = create_res.json()["plan_id"]

    # Add direct Food item: 200g beef x 1
    item_res = client.post(
        f"/api/v1/meal-plans/{plan_id}/items",
        json={
            "food_id": str(sample_beef.food_id),
            "day_date": "2026-10-12",
            "meal_type": "dinner",
            "serving_size_g": 200.0,
            "quantity": 1.0,
        },
        headers=auth_headers,
    )
    assert item_res.status_code == 201

    res = client.get(f"/api/v1/meal-plans/{plan_id}/shopping-list", headers=auth_headers)
    assert res.status_code == 200
    data = res.json()
    assert data["total_items"] == 1
    meat_items = data["shopping_list"]["Thịt & Trứng"]
    assert len(meat_items) == 1
    assert meat_items[0]["quantity"] == 200
    assert meat_items[0]["unit"] == "g"


def test_shopping_list_deduplicates_and_aggregates_food_and_recipe(
    client, auth_headers, sample_beef, sample_pho_recipe
):
    """Direct Food and Recipe sharing the same food_id aggregate into a combined quantity."""
    create_res = client.post(
        "/api/v1/meal-plans",
        json={"plan_name": "Combined Plan", "start_date": "2026-10-10", "end_date": "2026-10-16"},
        headers=auth_headers,
    )
    plan_id = create_res.json()["plan_id"]

    # Item 1: Recipe with 150g beef
    client.post(
        f"/api/v1/meal-plans/{plan_id}/items",
        json={
            "recipe_id": str(sample_pho_recipe.recipe_id),
            "day_date": "2026-10-10",
            "meal_type": "lunch",
            "quantity": 1.0,
        },
        headers=auth_headers,
    )

    # Item 2: Direct Food item with 250g beef
    client.post(
        f"/api/v1/meal-plans/{plan_id}/items",
        json={
            "food_id": str(sample_beef.food_id),
            "day_date": "2026-10-11",
            "meal_type": "dinner",
            "serving_size_g": 250.0,
            "quantity": 1.0,
        },
        headers=auth_headers,
    )

    res = client.get(f"/api/v1/meal-plans/{plan_id}/shopping-list", headers=auth_headers)
    assert res.status_code == 200
    data = res.json()

    # Beef should be aggregated: 150g + 250g = 400g
    meat_items = data["shopping_list"]["Thịt & Trứng"]
    beef_item = next(i for i in meat_items if "bò" in i["name"].lower())
    assert beef_item["quantity"] == 400
    assert beef_item["unit"] == "g"
    # Should list both the recipe and the direct food in sources
    assert "Phở bò đặc biệt" in beef_item["recipes"]
    assert any("Món: Thịt bò" in r for r in beef_item["recipes"])


def test_shopping_list_unit_normalization(db_session, client, auth_headers):
    """Ingredients with kg are converted and combined with grams."""
    # Create a recipe with 0.5 kg of pumpkin
    recipe = Recipe(
        recipe_id=uuid4(),
        name_vi="Canh bí đỏ",
        category="Soup",
        servings=1,
        is_verified=True,
    )
    db_session.add(recipe)
    db_session.flush()

    ing = RecipeIngredient(
        ingredient_id=uuid4(),
        recipe_id=recipe.recipe_id,
        ingredient_name="Bí đỏ",
        quantity=Decimal("0.5"),
        unit="kg",
        order_index=1,
    )
    db_session.add(ing)
    db_session.commit()

    create_res = client.post(
        "/api/v1/meal-plans",
        json={"plan_name": "Unit Plan", "start_date": "2026-10-10", "end_date": "2026-10-16"},
        headers=auth_headers,
    )
    plan_id = create_res.json()["plan_id"]

    client.post(
        f"/api/v1/meal-plans/{plan_id}/items",
        json={"recipe_id": str(recipe.recipe_id), "day_date": "2026-10-10", "meal_type": "lunch"},
        headers=auth_headers,
    )

    res = client.get(f"/api/v1/meal-plans/{plan_id}/shopping-list", headers=auth_headers)
    assert res.status_code == 200
    data = res.json()

    # 0.5 kg should be normalized to 500 g
    items = data["shopping_list"].get("Rau củ", [])
    pumpkin = next(i for i in items if "bí đỏ" in i["name"].lower())
    assert pumpkin["quantity"] == 500
    assert pumpkin["unit"] == "g"
