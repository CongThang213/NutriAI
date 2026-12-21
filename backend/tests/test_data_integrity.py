"""Regressions: analytics ignores soft-deleted food logs; water log is persisted."""
from datetime import date
from decimal import Decimal

from app.models.food import Food
from app.utils.security import create_access_token


def _auth(user):
    return {"Authorization": f"Bearer {create_access_token({'sub': str(user.user_id)})}"}


def test_nutrition_trends_exclude_deleted_logs(client, db_session, test_user):
    food = Food(name_vi="Món analytics pytest", category="protein", calories_per_100g=Decimal("100"),
                protein_per_100g=Decimal("10"), carbs_per_100g=Decimal("0"),
                fat_per_100g=Decimal("0"), is_verified=True)
    db_session.add(food)
    db_session.commit()
    today = date.today().isoformat()
    headers = _auth(test_user)

    ids = []
    for _ in range(2):
        r = client.post("/api/v1/food-logs/", headers=headers, json={
            "item_id": str(food.food_id), "item_type": "food", "meal_type": "lunch",
            "meal_date": today, "portion_grams": 100, "quantity": 1})
        assert r.status_code == 201, r.text
        ids.append(r.json()["log_id"])

    params = {"start_date": today, "end_date": today, "group_by": "day"}
    before = client.get("/api/v1/analytics/nutrition-trends", headers=headers, params=params).json()["trends"]
    assert before[0]["meal_count"] == 2

    assert client.delete(f"/api/v1/food-logs/{ids[0]}", headers=headers).status_code in (200, 204)

    after = client.get("/api/v1/analytics/nutrition-trends", headers=headers, params=params).json()["trends"]
    assert after[0]["meal_count"] == 1
    assert after[0]["total_calories"] == 100


def test_water_log_is_persisted(client, test_user):
    """Regression: JSON column mutated in place was never saved, so water always read 0."""
    headers = _auth(test_user)
    first = client.post("/api/v1/chat/water-log", headers=headers, json={"amount_ml": 250})
    assert first.status_code == 200, first.text
    assert first.json()["total_water_ml"] == 250
    second = client.post("/api/v1/chat/water-log", headers=headers, json={"amount_ml": 500})
    assert second.json()["total_water_ml"] == 750
    summary = client.get("/api/v1/chat/water-summary", headers=headers).json()
    assert summary["total_water_ml"] == 750
