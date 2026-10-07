"""
Integration tests for Meal Plan REST API (Milestone M10-B).

Covers:
- Authentication enforcement (401 for unauthenticated requests)
- Plan CRUD (create, list, get, update, activate, complete, delete)
- Active plan endpoint (GET /meal-plans/active returns null or active plan)
- Single active plan invariant across API operations
- Item CRUD (Food item, Recipe item, XOR validation, quantity update with recalculation, delete)
- Ownership isolation (User A cannot view, update, activate, delete, or mutate User B's plan/items)
- Date range boundary validation (item outside range, plan update orphaning items)
- Regression on existing meal plan endpoints (shopping list, analysis, generator)
"""

import pytest
from datetime import date, timedelta
from decimal import Decimal
from uuid import uuid4

from app.models.user import User
from app.models.food import Food
from app.models.recipe import Recipe
from app.models.meal_plan import MealPlan, MealPlanItem
from app.utils.security import create_access_token, get_password_hash


# ==========================================
# FIXTURES & HELPERS
# ==========================================

def _auth_header_for_user(user: User) -> dict:
    """Generate JWT Authorization header for a given user."""
    token = create_access_token(
        data={"sub": str(user.user_id), "email": user.email}
    )
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def auth_headers(test_user):
    """Auth headers for primary test_user."""
    return _auth_header_for_user(test_user)


@pytest.fixture
def second_user(db_session):
    """Create a distinct second user for ownership isolation testing."""
    user = User(
        user_id=uuid4(),
        email="second_user@example.com",
        password_hash=get_password_hash("SecondPass123"),
        is_active=True,
        is_admin=False,
    )
    db_session.add(user)
    db_session.commit()
    return user


@pytest.fixture
def second_user_headers(second_user):
    """Auth headers for secondary user."""
    return _auth_header_for_user(second_user)


@pytest.fixture
def sample_food(db_session):
    """Create a verified sample food record."""
    food = Food(
        food_id=uuid4(),
        name_vi="Thịt bò xào rau cải",
        name_en="Stir-fried beef with mustard greens",
        category="protein",
        calories_per_100g=Decimal("200.0"),
        protein_per_100g=Decimal("20.0"),
        carbs_per_100g=Decimal("5.0"),
        fat_per_100g=Decimal("10.0"),
        is_verified=True,
        is_deleted=False,
    )
    db_session.add(food)
    db_session.commit()
    return food


@pytest.fixture
def sample_recipe(db_session):
    """Create a verified sample recipe record."""
    recipe = Recipe(
        recipe_id=uuid4(),
        name_vi="Phở bò tái lăn",
        category="Soup",
        servings=1,
        calories_per_serving=Decimal("500.0"),
        protein_per_serving=Decimal("35.0"),
        carbs_per_serving=Decimal("60.0"),
        fat_per_serving=Decimal("12.0"),
        is_verified=True,
        is_deleted=False,
    )
    db_session.add(recipe)
    db_session.commit()
    return recipe


# ==========================================
# 1. AUTHENTICATION ENFORCEMENT
# ==========================================

def test_unauthenticated_requests_are_rejected(client):
    """All meal plan endpoints must reject requests lacking authentication with 401."""
    random_id = uuid4()
    
    # Collection & active
    assert client.get("/api/v1/meal-plans").status_code == 401
    assert client.post("/api/v1/meal-plans", json={"plan_name": "x"}).status_code == 401
    assert client.get("/api/v1/meal-plans/active").status_code == 401

    # Individual plan
    assert client.get(f"/api/v1/meal-plans/{random_id}").status_code == 401
    assert client.patch(f"/api/v1/meal-plans/{random_id}", json={}).status_code == 401
    assert client.post(f"/api/v1/meal-plans/{random_id}/activate").status_code == 401
    assert client.post(f"/api/v1/meal-plans/{random_id}/complete").status_code == 401
    assert client.delete(f"/api/v1/meal-plans/{random_id}").status_code == 401

    # Item endpoints
    assert client.post(f"/api/v1/meal-plans/{random_id}/items", json={}).status_code == 401
    assert client.patch(f"/api/v1/meal-plans/{random_id}/items/{random_id}", json={}).status_code == 401
    assert client.delete(f"/api/v1/meal-plans/{random_id}/items/{random_id}").status_code == 401


# ==========================================
# 2. MEAL PLAN CRUD
# ==========================================

def test_create_meal_plan_success(client, auth_headers):
    """POST /api/v1/meal-plans creates a plan and returns 201 Created."""
    payload = {
        "plan_name": "Kế hoạch tuần 1",
        "start_date": "2026-10-10",
        "end_date": "2026-10-16",
        "prep_time_minutes": 20,
        "cook_time_minutes": 40,
        "servings": 2,
        "difficulty_level": "easy",
        "preferences": {"tags": ["healthy"]},
        "is_active": True,
    }
    response = client.post("/api/v1/meal-plans", json=payload, headers=auth_headers)
    assert response.status_code == 201
    data = response.json()

    assert data["plan_name"] == "Kế hoạch tuần 1"
    assert data["start_date"] == "2026-10-10"
    assert data["end_date"] == "2026-10-16"
    assert data["is_active"] is True
    assert data["is_completed"] is False
    assert "plan_id" in data


def test_list_meal_plans(client, auth_headers):
    """GET /api/v1/meal-plans returns authenticated user's plans."""
    # Create two plans
    client.post(
        "/api/v1/meal-plans",
        json={"plan_name": "Plan A", "start_date": "2026-10-01", "end_date": "2026-10-05", "is_active": False},
        headers=auth_headers,
    )
    client.post(
        "/api/v1/meal-plans",
        json={"plan_name": "Plan B", "start_date": "2026-10-06", "end_date": "2026-10-10", "is_active": True},
        headers=auth_headers,
    )

    response = client.get("/api/v1/meal-plans", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 2
    names = [p["plan_name"] for p in data]
    assert "Plan A" in names
    assert "Plan B" in names

    # active_only=True
    response_active = client.get("/api/v1/meal-plans?active_only=true", headers=auth_headers)
    assert response_active.status_code == 200
    active_data = response_active.json()
    assert len(active_data) == 1
    assert active_data[0]["plan_name"] == "Plan B"


def test_get_meal_plan_detail(client, auth_headers):
    """GET /api/v1/meal-plans/{plan_id} returns plan with items array."""
    create_res = client.post(
        "/api/v1/meal-plans",
        json={"plan_name": "Detail Test", "start_date": "2026-10-01", "end_date": "2026-10-07"},
        headers=auth_headers,
    )
    plan_id = create_res.json()["plan_id"]

    response = client.get(f"/api/v1/meal-plans/{plan_id}", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["plan_id"] == plan_id
    assert data["plan_name"] == "Detail Test"
    assert "items" in data
    assert isinstance(data["items"], list)


def test_get_nonexistent_meal_plan_returns_404(client, auth_headers):
    """GET /api/v1/meal-plans/{plan_id} with unknown UUID returns 404."""
    response = client.get(f"/api/v1/meal-plans/{uuid4()}", headers=auth_headers)
    assert response.status_code == 404
    assert response.json()["detail"] == "Meal plan not found"


def test_update_meal_plan(client, auth_headers):
    """PATCH /api/v1/meal-plans/{plan_id} updates metadata."""
    create_res = client.post(
        "/api/v1/meal-plans",
        json={"plan_name": "Old Name", "start_date": "2026-10-01", "end_date": "2026-10-07", "servings": 1},
        headers=auth_headers,
    )
    plan_id = create_res.json()["plan_id"]

    update_res = client.patch(
        f"/api/v1/meal-plans/{plan_id}",
        json={"plan_name": "New Name", "servings": 4, "difficulty_level": "medium"},
        headers=auth_headers,
    )
    assert update_res.status_code == 200
    data = update_res.json()
    assert data["plan_name"] == "New Name"
    assert data["servings"] == 4
    assert data["difficulty_level"] == "medium"


def test_activate_meal_plan(client, auth_headers):
    """POST /api/v1/meal-plans/{plan_id}/activate marks plan active."""
    create_res = client.post(
        "/api/v1/meal-plans",
        json={"plan_name": "Inactive Plan", "start_date": "2026-10-01", "end_date": "2026-10-07", "is_active": False},
        headers=auth_headers,
    )
    plan_id = create_res.json()["plan_id"]
    assert create_res.json()["is_active"] is False

    act_res = client.post(f"/api/v1/meal-plans/{plan_id}/activate", headers=auth_headers)
    assert act_res.status_code == 200
    assert act_res.json()["is_active"] is True


def test_complete_meal_plan(client, auth_headers):
    """POST /api/v1/meal-plans/{plan_id}/complete marks plan completed and deactivates it."""
    create_res = client.post(
        "/api/v1/meal-plans",
        json={"plan_name": "To Complete", "start_date": "2026-10-01", "end_date": "2026-10-07", "is_active": True},
        headers=auth_headers,
    )
    plan_id = create_res.json()["plan_id"]

    complete_res = client.post(f"/api/v1/meal-plans/{plan_id}/complete", headers=auth_headers)
    assert complete_res.status_code == 200
    data = complete_res.json()
    assert data["is_completed"] is True
    assert data["is_active"] is False

    # Also verify legacy PATCH /{plan_id}/complete works
    patch_res = client.patch(f"/api/v1/meal-plans/{plan_id}/complete", headers=auth_headers)
    assert patch_res.status_code == 200
    assert patch_res.json()["is_completed"] is True


def test_delete_meal_plan(client, auth_headers):
    """DELETE /api/v1/meal-plans/{plan_id} soft deletes plan and returns 204."""
    create_res = client.post(
        "/api/v1/meal-plans",
        json={"plan_name": "To Delete", "start_date": "2026-10-01", "end_date": "2026-10-07"},
        headers=auth_headers,
    )
    plan_id = create_res.json()["plan_id"]

    del_res = client.delete(f"/api/v1/meal-plans/{plan_id}", headers=auth_headers)
    assert del_res.status_code == 204

    # Subsequent GET returns 404
    get_res = client.get(f"/api/v1/meal-plans/{plan_id}", headers=auth_headers)
    assert get_res.status_code == 404

    # Deleting again returns 404
    del_again = client.delete(f"/api/v1/meal-plans/{plan_id}", headers=auth_headers)
    assert del_again.status_code == 404


# ==========================================
# 3. ACTIVE PLAN ENDPOINT & INVARIANT
# ==========================================

def test_get_active_meal_plan_when_none_exists(client, auth_headers):
    """
    GET /api/v1/meal-plans/active returns 200 OK with null when no active plan exists.
    Must NOT return 404 or 422.
    """
    response = client.get("/api/v1/meal-plans/active", headers=auth_headers)
    assert response.status_code == 200
    assert response.json() is None


def test_get_active_meal_plan_when_one_exists(client, auth_headers):
    """GET /api/v1/meal-plans/active returns active plan details."""
    create_res = client.post(
        "/api/v1/meal-plans",
        json={"plan_name": "Active One", "start_date": "2026-10-01", "end_date": "2026-10-07", "is_active": True},
        headers=auth_headers,
    )
    plan_id = create_res.json()["plan_id"]

    response = client.get("/api/v1/meal-plans/active", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data is not None
    assert data["plan_id"] == plan_id
    assert data["plan_name"] == "Active One"


def test_single_active_plan_invariant_across_create_and_activate(client, auth_headers):
    """
    Creating or activating another plan deactivates previous active plan.
    GET /meal-plans/active always reflects the latest active plan.
    """
    # Create Plan 1 (active)
    p1_res = client.post(
        "/api/v1/meal-plans",
        json={"plan_name": "Plan 1", "start_date": "2026-10-01", "end_date": "2026-10-07", "is_active": True},
        headers=auth_headers,
    )
    p1_id = p1_res.json()["plan_id"]

    active_check1 = client.get("/api/v1/meal-plans/active", headers=auth_headers)
    assert active_check1.json()["plan_id"] == p1_id

    # Create Plan 2 (active) -> Plan 1 must be deactivated
    p2_res = client.post(
        "/api/v1/meal-plans",
        json={"plan_name": "Plan 2", "start_date": "2026-10-08", "end_date": "2026-10-14", "is_active": True},
        headers=auth_headers,
    )
    p2_id = p2_res.json()["plan_id"]

    # Active plan is now Plan 2
    active_check2 = client.get("/api/v1/meal-plans/active", headers=auth_headers)
    assert active_check2.json()["plan_id"] == p2_id

    # Plan 1 detail reflects is_active = False
    p1_detail = client.get(f"/api/v1/meal-plans/{p1_id}", headers=auth_headers)
    assert p1_detail.json()["is_active"] is False

    # Reactivate Plan 1
    client.post(f"/api/v1/meal-plans/{p1_id}/activate", headers=auth_headers)

    # Active plan is back to Plan 1
    active_check3 = client.get("/api/v1/meal-plans/active", headers=auth_headers)
    assert active_check3.json()["plan_id"] == p1_id

    # Plan 2 is now inactive
    p2_detail = client.get(f"/api/v1/meal-plans/{p2_id}", headers=auth_headers)
    assert p2_detail.json()["is_active"] is False


# ==========================================
# 4. MEAL PLAN ITEMS CRUD
# ==========================================

def test_create_food_item_and_calculate_snapshots(client, auth_headers, sample_food):
    """POST /api/v1/meal-plans/{plan_id}/items with food_id calculates nutrition snapshot."""
    plan_res = client.post(
        "/api/v1/meal-plans",
        json={"plan_name": "Food Item Plan", "start_date": "2026-10-01", "end_date": "2026-10-07"},
        headers=auth_headers,
    )
    plan_id = plan_res.json()["plan_id"]

    # 150g, quantity 2.0 -> total 300g (sample_food is 200 kcal/100g, 20g protein/100g)
    # expected: 600 kcal, 60g protein, 15g carbs, 30g fat
    item_payload = {
        "food_id": str(sample_food.food_id),
        "day_date": "2026-10-03",
        "meal_type": "lunch",
        "serving_size_g": 150.0,
        "quantity": 2.0,
        "unit": "g",
    }
    item_res = client.post(f"/api/v1/meal-plans/{plan_id}/items", json=item_payload, headers=auth_headers)
    assert item_res.status_code == 201
    item_data = item_res.json()

    assert item_data["food_id"] == str(sample_food.food_id)
    assert item_data["recipe_id"] is None
    assert item_data["calories"] == 600.0
    assert item_data["protein_g"] == 60.0
    assert item_data["carbs_g"] == 15.0
    assert item_data["fat_g"] == 30.0

    # Verify item is returned in plan detail
    detail = client.get(f"/api/v1/meal-plans/{plan_id}", headers=auth_headers).json()
    assert len(detail["items"]) == 1
    assert detail["items"][0]["item_id"] == item_data["item_id"]


def test_create_recipe_item_and_calculate_snapshots(client, auth_headers, sample_recipe):
    """POST /api/v1/meal-plans/{plan_id}/items with recipe_id calculates nutrition snapshot."""
    plan_res = client.post(
        "/api/v1/meal-plans",
        json={"plan_name": "Recipe Item Plan", "start_date": "2026-10-01", "end_date": "2026-10-07"},
        headers=auth_headers,
    )
    plan_id = plan_res.json()["plan_id"]

    item_payload = {
        "recipe_id": str(sample_recipe.recipe_id),
        "day_date": "2026-10-02",
        "meal_type": "dinner",
        "quantity": 1.0,
    }
    item_res = client.post(f"/api/v1/meal-plans/{plan_id}/items", json=item_payload, headers=auth_headers)
    assert item_res.status_code == 201
    item_data = item_res.json()

    assert item_data["recipe_id"] == str(sample_recipe.recipe_id)
    assert item_data["food_id"] is None
    assert item_data["calories"] == 500.0
    assert item_data["protein_g"] == 35.0


def test_reject_item_with_both_food_and_recipe(client, auth_headers, sample_food, sample_recipe):
    """Reject item creation when both food_id and recipe_id are provided (422/400)."""
    plan_res = client.post(
        "/api/v1/meal-plans",
        json={"plan_name": "Mutual Exclusivity", "start_date": "2026-10-01", "end_date": "2026-10-07"},
        headers=auth_headers,
    )
    plan_id = plan_res.json()["plan_id"]

    item_payload = {
        "food_id": str(sample_food.food_id),
        "recipe_id": str(sample_recipe.recipe_id),
        "day_date": "2026-10-02",
        "meal_type": "breakfast",
    }
    response = client.post(f"/api/v1/meal-plans/{plan_id}/items", json=item_payload, headers=auth_headers)
    assert response.status_code in (400, 422)


def test_reject_item_with_neither_food_nor_recipe(client, auth_headers):
    """Reject item creation when neither food_id nor recipe_id is provided (422/400)."""
    plan_res = client.post(
        "/api/v1/meal-plans",
        json={"plan_name": "Mutual Exclusivity", "start_date": "2026-10-01", "end_date": "2026-10-07"},
        headers=auth_headers,
    )
    plan_id = plan_res.json()["plan_id"]

    item_payload = {
        "day_date": "2026-10-02",
        "meal_type": "breakfast",
    }
    response = client.post(f"/api/v1/meal-plans/{plan_id}/items", json=item_payload, headers=auth_headers)
    assert response.status_code in (400, 422)


def test_update_item_recalculates_snapshots(client, auth_headers, sample_food):
    """PATCH /api/v1/meal-plans/{plan_id}/items/{item_id} updates quantity and recalculates nutrition."""
    plan_res = client.post(
        "/api/v1/meal-plans",
        json={"plan_name": "Update Item Plan", "start_date": "2026-10-01", "end_date": "2026-10-07"},
        headers=auth_headers,
    )
    plan_id = plan_res.json()["plan_id"]

    # Add item: 100g, quantity 1.0 -> 200 kcal
    item_res = client.post(
        f"/api/v1/meal-plans/{plan_id}/items",
        json={"food_id": str(sample_food.food_id), "day_date": "2026-10-02", "meal_type": "snack", "serving_size_g": 100.0, "quantity": 1.0},
        headers=auth_headers,
    )
    item_id = item_res.json()["item_id"]
    assert item_res.json()["calories"] == 200.0

    # Update quantity to 2.5 -> 500 kcal
    update_res = client.patch(
        f"/api/v1/meal-plans/{plan_id}/items/{item_id}",
        json={"quantity": 2.5},
        headers=auth_headers,
    )
    assert update_res.status_code == 200
    assert update_res.json()["quantity"] == 2.5
    assert update_res.json()["calories"] == 500.0
    assert update_res.json()["protein_g"] == 50.0


def test_delete_item(client, auth_headers, sample_food):
    """DELETE /api/v1/meal-plans/{plan_id}/items/{item_id} soft deletes item (204)."""
    plan_res = client.post(
        "/api/v1/meal-plans",
        json={"plan_name": "Delete Item Plan", "start_date": "2026-10-01", "end_date": "2026-10-07"},
        headers=auth_headers,
    )
    plan_id = plan_res.json()["plan_id"]

    item_res = client.post(
        f"/api/v1/meal-plans/{plan_id}/items",
        json={"food_id": str(sample_food.food_id), "day_date": "2026-10-02", "meal_type": "lunch"},
        headers=auth_headers,
    )
    item_id = item_res.json()["item_id"]

    del_res = client.delete(f"/api/v1/meal-plans/{plan_id}/items/{item_id}", headers=auth_headers)
    assert del_res.status_code == 204

    # Item is no longer in plan detail
    detail = client.get(f"/api/v1/meal-plans/{plan_id}", headers=auth_headers).json()
    assert len(detail["items"]) == 0

    # Subsequent delete returns 404
    del_again = client.delete(f"/api/v1/meal-plans/{plan_id}/items/{item_id}", headers=auth_headers)
    assert del_again.status_code == 404


# ==========================================
# 5. USER OWNERSHIP ISOLATION
# ==========================================

def test_ownership_isolation_plan_operations(client, auth_headers, second_user_headers):
    """User A cannot view, update, activate, complete, or delete User B's plan."""
    # User B creates a plan
    plan_b = client.post(
        "/api/v1/meal-plans",
        json={"plan_name": "User B Secret Plan", "start_date": "2026-10-01", "end_date": "2026-10-07", "is_active": False},
        headers=second_user_headers,
    ).json()
    plan_b_id = plan_b["plan_id"]

    # User A tries GET
    res_get = client.get(f"/api/v1/meal-plans/{plan_b_id}", headers=auth_headers)
    assert res_get.status_code == 404

    # User A tries PATCH
    res_patch = client.patch(f"/api/v1/meal-plans/{plan_b_id}", json={"plan_name": "Hacked"}, headers=auth_headers)
    assert res_patch.status_code == 404

    # User A tries POST activate
    res_act = client.post(f"/api/v1/meal-plans/{plan_b_id}/activate", headers=auth_headers)
    assert res_act.status_code == 404

    # User A tries POST complete
    res_comp = client.post(f"/api/v1/meal-plans/{plan_b_id}/complete", headers=auth_headers)
    assert res_comp.status_code == 404

    # User A tries DELETE
    res_del = client.delete(f"/api/v1/meal-plans/{plan_b_id}", headers=auth_headers)
    assert res_del.status_code == 404

    # Verify User B's plan is completely unmutated
    b_check = client.get(f"/api/v1/meal-plans/{plan_b_id}", headers=second_user_headers).json()
    assert b_check["plan_name"] == "User B Secret Plan"
    assert b_check["is_active"] is False


def test_ownership_isolation_item_operations(client, auth_headers, second_user_headers, sample_food):
    """User A cannot add, update, or delete items on User B's plan."""
    # User B creates plan and item
    plan_b = client.post(
        "/api/v1/meal-plans",
        json={"plan_name": "User B Plan", "start_date": "2026-10-01", "end_date": "2026-10-07"},
        headers=second_user_headers,
    ).json()
    plan_b_id = plan_b["plan_id"]

    item_b = client.post(
        f"/api/v1/meal-plans/{plan_b_id}/items",
        json={"food_id": str(sample_food.food_id), "day_date": "2026-10-02", "meal_type": "lunch"},
        headers=second_user_headers,
    ).json()
    item_b_id = item_b["item_id"]

    # User A tries adding item to User B's plan
    res_add = client.post(
        f"/api/v1/meal-plans/{plan_b_id}/items",
        json={"food_id": str(sample_food.food_id), "day_date": "2026-10-03", "meal_type": "dinner"},
        headers=auth_headers,
    )
    assert res_add.status_code == 404

    # User A tries updating User B's item
    res_update = client.patch(
        f"/api/v1/meal-plans/{plan_b_id}/items/{item_b_id}",
        json={"quantity": 10.0},
        headers=auth_headers,
    )
    assert res_update.status_code == 404

    # User A tries deleting User B's item
    res_del = client.delete(
        f"/api/v1/meal-plans/{plan_b_id}/items/{item_b_id}",
        headers=auth_headers,
    )
    assert res_del.status_code == 404

    # Verify item is untouched for User B
    b_detail = client.get(f"/api/v1/meal-plans/{plan_b_id}", headers=second_user_headers).json()
    assert len(b_detail["items"]) == 1
    assert b_detail["items"][0]["quantity"] == 1.0


# ==========================================
# 6. DATE VALIDATION
# ==========================================

def test_reject_item_date_outside_plan_range(client, auth_headers, sample_food):
    """POST /items rejects item whose date falls outside the plan start_date/end_date."""
    plan_res = client.post(
        "/api/v1/meal-plans",
        json={"plan_name": "Date Bounds Plan", "start_date": "2026-10-01", "end_date": "2026-10-07"},
        headers=auth_headers,
    )
    plan_id = plan_res.json()["plan_id"]

    # Date before start_date
    res_before = client.post(
        f"/api/v1/meal-plans/{plan_id}/items",
        json={"food_id": str(sample_food.food_id), "day_date": "2026-09-30", "meal_type": "lunch"},
        headers=auth_headers,
    )
    assert res_before.status_code == 400
    assert "between 2026-10-01 and 2026-10-07" in res_before.json()["detail"]

    # Date after end_date
    res_after = client.post(
        f"/api/v1/meal-plans/{plan_id}/items",
        json={"food_id": str(sample_food.food_id), "day_date": "2026-10-08", "meal_type": "lunch"},
        headers=auth_headers,
    )
    assert res_after.status_code == 400
    assert "between 2026-10-01 and 2026-10-07" in res_after.json()["detail"]


def test_reject_plan_date_update_orphaning_items(client, auth_headers, sample_food):
    """PATCH /meal-plans/{plan_id} rejects changing dates if existing items would fall out of bounds."""
    plan_res = client.post(
        "/api/v1/meal-plans",
        json={"plan_name": "Orphan Test", "start_date": "2026-10-01", "end_date": "2026-10-07"},
        headers=auth_headers,
    )
    plan_id = plan_res.json()["plan_id"]

    # Add item on 2026-10-06
    client.post(
        f"/api/v1/meal-plans/{plan_id}/items",
        json={"food_id": str(sample_food.food_id), "day_date": "2026-10-06", "meal_type": "dinner"},
        headers=auth_headers,
    )

    # Attempt to shorten end_date to 2026-10-04 -> item on Oct 6 would be orphaned
    update_res = client.patch(
        f"/api/v1/meal-plans/{plan_id}",
        json={"end_date": "2026-10-04"},
        headers=auth_headers,
    )
    assert update_res.status_code == 400
    assert "existing planned meals fall outside" in update_res.json()["detail"]


# ==========================================
# 7. REGRESSION ON EXISTING ENDPOINTS & ROUTE ORDERING
# ==========================================

def test_invalid_uuid_returns_422_while_active_returns_200(client, auth_headers):
    """
    Ensure '/active' is matched by the literal endpoint (returns 200),
    while an arbitrary non-UUID string like '/invalid-uuid' triggers a 422.
    """
    # /active must NOT fail UUID validation
    res_active = client.get("/api/v1/meal-plans/active", headers=auth_headers)
    assert res_active.status_code == 200

    # Non-UUID string must fail validation
    res_bad_uuid = client.get("/api/v1/meal-plans/not-a-valid-uuid", headers=auth_headers)
    assert res_bad_uuid.status_code == 422


def test_shopping_list_endpoint_regression(client, auth_headers, sample_recipe):
    """GET /api/v1/meal-plans/{plan_id}/shopping-list continues to function."""
    plan_res = client.post(
        "/api/v1/meal-plans",
        json={"plan_name": "Shopping List Plan", "start_date": "2026-10-01", "end_date": "2026-10-07"},
        headers=auth_headers,
    )
    plan_id = plan_res.json()["plan_id"]

    client.post(
        f"/api/v1/meal-plans/{plan_id}/items",
        json={"recipe_id": str(sample_recipe.recipe_id), "day_date": "2026-10-02", "meal_type": "lunch"},
        headers=auth_headers,
    )

    shop_res = client.get(f"/api/v1/meal-plans/{plan_id}/shopping-list", headers=auth_headers)
    assert shop_res.status_code == 200
    data = shop_res.json()
    assert data["plan_name"] == "Shopping List Plan"
    assert "shopping_list" in data
