"""
Cross-tenant (IDOR) regression tests at HTTP level.

User B must never read, modify or delete user A's data, and must not see
private recipes. Meal plans, shopping lists, analytics and chat already have
isolation tests elsewhere; this file covers the remaining routes.
"""
from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest

from app.models.food import Food
from app.models.recipe import Recipe
from app.models.user import User
from app.utils.security import create_access_token, get_password_hash


def _make_user(db_session, email, is_admin=False):
    user = User(
        user_id=uuid4(),
        email=email,
        password_hash=get_password_hash("TestPass123"),
        is_active=True,
        is_admin=is_admin,
    )
    db_session.add(user)
    db_session.commit()
    return user


def _auth(user):
    return {"Authorization": f"Bearer {create_access_token({'sub': str(user.user_id)})}"}


@pytest.fixture
def alice(db_session):
    return _make_user(db_session, "alice@example.com")


@pytest.fixture
def bob(db_session):
    return _make_user(db_session, "bob@example.com")


@pytest.fixture
def food(db_session):
    f = Food(name_vi="Cơm test", category="grains", calories_per_100g=Decimal("130"),
             protein_per_100g=Decimal("2.7"), carbs_per_100g=Decimal("28"),
             fat_per_100g=Decimal("0.3"), is_verified=True)
    db_session.add(f)
    db_session.commit()
    return f


# ---------------------------------------------------------------- food logs

def _create_log(client, user, food):
    r = client.post(
        "/api/v1/food-logs/",
        headers=_auth(user),
        json={"food_id": str(food.food_id), "meal_type": "lunch",
              "meal_date": date.today().isoformat(), "quantity": 1, "portion_grams": 100},
    )
    assert r.status_code == 201, r.text
    return r.json()


def _log_id(log):
    return log.get("log_id") or log.get("id")


def test_food_logs_are_not_listed_for_other_users(client, alice, bob, food):
    _create_log(client, alice, food)
    r = client.get(f"/api/v1/food-logs/?meal_date={date.today().isoformat()}", headers=_auth(bob))
    assert r.status_code == 200
    assert r.json() == []


def test_food_log_update_and_delete_blocked_for_other_user(client, alice, bob, food):
    log_id = _log_id(_create_log(client, alice, food))

    patch = client.patch(f"/api/v1/food-logs/{log_id}", headers=_auth(bob), json={"quantity": 5})
    assert patch.status_code in (403, 404)

    delete = client.delete(f"/api/v1/food-logs/{log_id}", headers=_auth(bob))
    assert delete.status_code in (403, 404)

    # owner still sees it, untouched
    mine = client.get(f"/api/v1/food-logs/?meal_date={date.today().isoformat()}", headers=_auth(alice))
    assert len(mine.json()) == 1


# -------------------------------------------------------------------- goals

def _create_goal(client, user):
    r = client.post(
        "/api/v1/users/me/goals",
        headers=_auth(user),
        json={"goal_type": "maintain", "current_weight_kg": 80,
              "daily_calorie_target": 1800},
    )
    assert r.status_code == 201, r.text
    return r.json()["goal_id"]


def test_goal_update_and_deactivate_blocked_for_other_user(client, alice, bob):
    goal_id = _create_goal(client, alice)

    patch = client.patch(f"/api/v1/users/me/goals/{goal_id}", headers=_auth(bob),
                         json={"daily_calorie_target": 500})
    assert patch.status_code in (403, 404)

    delete = client.delete(f"/api/v1/users/me/goals/{goal_id}", headers=_auth(bob))
    assert delete.status_code in (403, 404)

    active = client.get("/api/v1/users/me/goals/active", headers=_auth(alice)).json()
    assert active["goal_id"] == goal_id and active["daily_calorie_target"] == 1800


def test_other_user_does_not_see_goals(client, alice, bob):
    _create_goal(client, alice)
    assert client.get("/api/v1/users/me/goals", headers=_auth(bob)).json() == []


# ------------------------------------------------------------------ memory

def test_user_memory_is_per_user(client, alice, bob):
    save = client.post("/api/v1/chat/memory/", headers=_auth(alice),
                       json={"knowledge": {"allergy": "tôm"}, "notes": "bí mật của alice"})
    assert save.status_code == 200, save.text

    seen_by_bob = client.get("/api/v1/chat/memory/", headers=_auth(bob))
    assert "bí mật của alice" not in seen_by_bob.text
    assert "tôm" not in seen_by_bob.text

    export_bob = client.get("/api/v1/chat/memory/export", headers=_auth(bob))
    assert "bí mật của alice" not in export_bob.text

    # Bob deleting his own memory must not delete Alice's
    client.delete("/api/v1/chat/memory/", headers=_auth(bob))
    assert "bí mật của alice" in client.get("/api/v1/chat/memory/", headers=_auth(alice)).text


# ----------------------------------------------------- chat-derived endpoints

@pytest.mark.parametrize("path", [
    "/api/v1/chat/history/search/?q=test",
    "/api/v1/chat/reminder/",
    "/api/v1/chat/insights/",
    "/api/v1/chat/memory/",
])
def test_chat_related_endpoints_require_authentication(client, path):
    assert client.get(path).status_code == 401


# ----------------------------------------------------------------- recipes

def _recipe(db_session, owner, **kw):
    r = Recipe(recipe_id=uuid4(), name_vi="Món riêng tư", category="Main", servings=1,
               created_by=owner.user_id, is_verified=True, **kw)
    db_session.add(r)
    db_session.commit()
    return r


def test_private_recipe_hidden_from_other_users_but_visible_to_owner_and_admin(
    client, db_session, alice, bob
):
    admin = _make_user(db_session, "root@example.com", is_admin=True)
    private = _recipe(db_session, alice, is_public=False)
    url = f"/api/v1/recipes/{private.recipe_id}"

    assert client.get(url, headers=_auth(bob)).status_code == 404
    assert client.get(f"{url}/substitutions", headers=_auth(bob)).status_code == 404
    assert client.get(f"{url}/portions").status_code == 404

    assert client.get(url, headers=_auth(alice)).status_code == 200
    assert client.get(url, headers=_auth(admin)).status_code == 200


def test_public_recipe_is_visible_to_everyone(client, db_session, alice, bob):
    public = _recipe(db_session, alice, is_public=True)
    assert client.get(f"/api/v1/recipes/{public.recipe_id}", headers=_auth(bob)).status_code == 200


def test_recipe_update_and_delete_only_by_creator(client, db_session, alice, bob):
    recipe = _recipe(db_session, alice, is_public=True)
    url = f"/api/v1/recipes/{recipe.recipe_id}"

    assert client.patch(url, headers=_auth(bob), json={"name_vi": "Bị đổi tên"}).status_code == 403
    assert client.delete(url, headers=_auth(bob)).status_code == 403

    assert client.get(url, headers=_auth(alice)).json()["name_vi"] == "Món riêng tư"
