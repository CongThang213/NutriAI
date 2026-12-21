"""Regression tests: admin can create foods, recipe nutrition is computed on create."""
from decimal import Decimal

from app.models.food import Food
from app.utils.security import create_access_token


def _auth(user):
    return {"Authorization": f"Bearer {create_access_token({'sub': str(user.user_id)})}"}


def test_admin_can_create_food_and_it_is_verified(client, test_superuser):
    response = client.post(
        "/api/v1/foods",
        headers=_auth(test_superuser),
        json={
            "name_vi": "Ức gà luộc (pytest)",
            "name_en": "Boiled chicken breast",
            "category": "protein",
            "calories_per_100g": 165,
            "protein_per_100g": 31,
            "carbs_per_100g": 0,
            "fat_per_100g": 3.6,
        },
    )
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["is_verified"] is True
    assert body["source"] == "admin"
    assert body["created_by"] == str(test_superuser.user_id)


def test_regular_user_cannot_create_food(client, test_user):
    response = client.post(
        "/api/v1/foods",
        headers=_auth(test_user),
        json={"name_vi": "X", "category": "protein", "calories_per_100g": 1},
    )
    assert response.status_code == 403


def test_recipe_nutrition_is_calculated_from_linked_foods(client, db_session, test_superuser):
    chicken = Food(name_vi="Gà pytest", category="protein", calories_per_100g=Decimal("165"),
                   protein_per_100g=Decimal("31"), carbs_per_100g=Decimal("0"),
                   fat_per_100g=Decimal("3.6"), is_verified=True)
    lettuce = Food(name_vi="Xà lách pytest", category="vegetables", calories_per_100g=Decimal("15"),
                   protein_per_100g=Decimal("1"), carbs_per_100g=Decimal("3"),
                   fat_per_100g=Decimal("0"), is_verified=True)
    db_session.add_all([chicken, lettuce])
    db_session.commit()

    response = client.post(
        "/api/v1/recipes",
        headers=_auth(test_superuser),
        json={
            "name_vi": "Salad pytest",
            "category": "Salad",
            "servings": 2,
            "ingredients": [
                {"ingredient_name": "Gà", "quantity": 300, "unit": "gram", "food_id": str(chicken.food_id)},
                {"ingredient_name": "Xà lách", "quantity": 150, "unit": "gram", "food_id": str(lettuce.food_id)},
            ],
        },
    )
    assert response.status_code == 201, response.text
    # (165*3 + 15*1.5) / 2 servings = 258.75
    assert float(response.json()["calories_per_serving"]) == 258.75
