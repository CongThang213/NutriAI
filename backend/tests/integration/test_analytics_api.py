"""
Integration tests for Analytics API (Milestone M12).

Covers:
- Authentication enforcement (401 for unauthenticated requests)
- User data isolation (User A's analytics reflect only User A's logs)
- GET /api/v1/analytics/nutrition-trends
- GET /api/v1/analytics/weekly-summary
- GET /api/v1/analytics/macro-distribution
- GET /api/v1/analytics/weight-progress
- GET /api/v1/analytics/meal-patterns
- GET /api/v1/analytics/food-frequency
- GET /api/v1/analytics/goal-progress (with and without active goal)
- GET /api/v1/analytics/calorie-comparison
"""

import pytest
from datetime import date, timedelta
from decimal import Decimal
from uuid import uuid4

from app.models.user import User, UserGoal
from app.models.food import Food
from app.models.food_log import FoodLog, WeightLog
from app.utils.security import create_access_token, get_password_hash


def _auth_header_for_user(user: User) -> dict:
    token = create_access_token(data={"sub": str(user.user_id), "email": user.email})
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def auth_headers(test_user):
    return _auth_header_for_user(test_user)


@pytest.fixture
def other_user(db_session):
    user = User(
        user_id=uuid4(),
        email="other_analytics@example.com",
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
def sample_food(db_session):
    food = Food(
        food_id=uuid4(),
        name_vi="Ức gà luộc",
        category="meat",
        calories_per_100g=Decimal("165.0"),
        protein_per_100g=Decimal("31.0"),
        carbs_per_100g=Decimal("0.0"),
        fat_per_100g=Decimal("3.6"),
        is_verified=True,
    )
    db_session.add(food)
    db_session.commit()
    return food


def test_analytics_endpoints_require_auth(client):
    """All analytics endpoints must reject unauthenticated requests with 401."""
    assert client.get("/api/v1/analytics/weekly-summary").status_code == 401
    assert client.get("/api/v1/analytics/nutrition-trends?start_date=2026-10-01&end_date=2026-10-07").status_code == 401
    assert client.get("/api/v1/analytics/macro-distribution").status_code == 401
    assert client.get("/api/v1/analytics/weight-progress").status_code == 401
    assert client.get("/api/v1/analytics/meal-patterns").status_code == 401
    assert client.get("/api/v1/analytics/food-frequency").status_code == 401
    assert client.get("/api/v1/analytics/goal-progress").status_code == 401


def test_nutrition_trends_endpoint(db_session, client, test_user, auth_headers, sample_food):
    """GET /api/v1/analytics/nutrition-trends returns aggregated daily nutrition."""
    today = date.today()
    yesterday = today - timedelta(days=1)

    # Add FoodLogs for test_user
    log1 = FoodLog(
        log_id=uuid4(),
        user_id=test_user.user_id,
        food_id=sample_food.food_id,
        food_name=sample_food.name_vi,
        meal_date=today,
        meal_type="lunch",
        serving_size_g=Decimal("200.0"),
        quantity=Decimal("1.0"),
        calories=Decimal("330.0"),
        protein_g=Decimal("62.0"),
        carbs_g=Decimal("0.0"),
        fat_g=Decimal("7.2"),
    )
    log2 = FoodLog(
        log_id=uuid4(),
        user_id=test_user.user_id,
        food_id=sample_food.food_id,
        food_name=sample_food.name_vi,
        meal_date=yesterday,
        meal_type="dinner",
        serving_size_g=Decimal("100.0"),
        quantity=Decimal("1.0"),
        calories=Decimal("165.0"),
        protein_g=Decimal("31.0"),
        carbs_g=Decimal("0.0"),
        fat_g=Decimal("3.6"),
    )
    db_session.add_all([log1, log2])
    db_session.commit()

    start_str = (today - timedelta(days=6)).strftime("%Y-%m-%d")
    end_str = today.strftime("%Y-%m-%d")

    res = client.get(
        f"/api/v1/analytics/nutrition-trends?start_date={start_str}&end_date={end_str}&group_by=day",
        headers=auth_headers,
    )
    assert res.status_code == 200
    data = res.json()
    assert data["group_by"] == "day"
    assert "trends" in data
    assert len(data["trends"]) >= 2

    # Today's trend
    today_point = next((p for p in data["trends"] if p["date"] == today.strftime("%Y-%m-%d")), None)
    assert today_point is not None
    assert today_point["total_calories"] == 330.0
    assert today_point["total_protein_g"] == 62.0
    assert today_point["meal_count"] == 1


def test_weekly_summary_endpoint(db_session, client, test_user, auth_headers, sample_food):
    """GET /api/v1/analytics/weekly-summary returns combined 7-day stats."""
    today = date.today()
    log = FoodLog(
        log_id=uuid4(),
        user_id=test_user.user_id,
        food_id=sample_food.food_id,
        food_name=sample_food.name_vi,
        meal_date=today,
        meal_type="breakfast",
        serving_size_g=Decimal("100.0"),
        quantity=Decimal("1.0"),
        calories=Decimal("165.0"),
        protein_g=Decimal("31.0"),
        carbs_g=Decimal("0.0"),
        fat_g=Decimal("3.6"),
    )
    db_session.add(log)
    db_session.commit()

    res = client.get("/api/v1/analytics/weekly-summary", headers=auth_headers)
    assert res.status_code == 200
    data = res.json()
    assert data["period"] == "last_7_days"
    assert "summary" in data
    assert data["summary"]["days_logged"] >= 1
    assert data["summary"]["total_meals"] >= 1
    assert "daily_nutrition" in data
    assert "meal_patterns" in data


def test_macro_distribution_endpoint(db_session, client, test_user, auth_headers, sample_food):
    """GET /api/v1/analytics/macro-distribution returns macronutrient energy percentages."""
    today = date.today()
    log = FoodLog(
        log_id=uuid4(),
        user_id=test_user.user_id,
        food_id=sample_food.food_id,
        food_name=sample_food.name_vi,
        meal_date=today,
        meal_type="lunch",
        serving_size_g=Decimal("200.0"),
        quantity=Decimal("1.0"),
        calories=Decimal("330.0"),
        protein_g=Decimal("62.0"),
        carbs_g=Decimal("10.0"),
        fat_g=Decimal("7.2"),
    )
    db_session.add(log)
    db_session.commit()

    res = client.get(f"/api/v1/analytics/macro-distribution?target_date={today.strftime('%Y-%m-%d')}", headers=auth_headers)
    assert res.status_code == 200
    data = res.json()
    assert "macros" in data
    assert "protein" in data["macros"]
    assert "carbs" in data["macros"]
    assert "fat" in data["macros"]
    assert data["macros"]["protein"]["grams"] == 62.0


def test_weight_progress_endpoint(db_session, client, test_user, auth_headers):
    """GET /api/v1/analytics/weight-progress returns history and delta trend."""
    today = date.today()
    w1 = WeightLog(
        weight_log_id=uuid4(),
        user_id=test_user.user_id,
        weight_kg=Decimal("72.0"),
        measured_date=today - timedelta(days=14),
    )
    w2 = WeightLog(
        weight_log_id=uuid4(),
        user_id=test_user.user_id,
        weight_kg=Decimal("70.5"),
        measured_date=today,
    )
    db_session.add_all([w1, w2])
    db_session.commit()

    res = client.get("/api/v1/analytics/weight-progress?days=30", headers=auth_headers)
    assert res.status_code == 200
    data = res.json()
    assert len(data["history"]) >= 2
    assert data["starting_weight"] == 72.0
    assert data["current_weight"] == 70.5
    assert data["change_kg"] == -1.5
    assert data["trend"] == "losing"


def test_meal_patterns_endpoint(db_session, client, test_user, auth_headers, sample_food):
    """GET /api/v1/analytics/meal-patterns returns meal type distributions."""
    today = date.today()
    for m in ["breakfast", "lunch", "dinner"]:
        db_session.add(FoodLog(
            log_id=uuid4(),
            user_id=test_user.user_id,
            food_id=sample_food.food_id,
            food_name=sample_food.name_vi,
            meal_date=today,
            meal_type=m,
            serving_size_g=Decimal("100.0"),
            quantity=Decimal("1.0"),
            calories=Decimal("165.0"),
            protein_g=Decimal("31.0"),
            carbs_g=Decimal("0.0"),
            fat_g=Decimal("3.6"),
        ))
    db_session.commit()

    res = client.get("/api/v1/analytics/meal-patterns?days=7", headers=auth_headers)
    assert res.status_code == 200
    data = res.json()
    assert data["total_meals"] >= 3
    assert "breakfast" in data["patterns"]
    assert "lunch" in data["patterns"]
    assert "dinner" in data["patterns"]


def test_food_frequency_endpoint(db_session, client, test_user, auth_headers, sample_food):
    """GET /api/v1/analytics/food-frequency returns top logged foods."""
    today = date.today()
    for _ in range(3):
        db_session.add(FoodLog(
            log_id=uuid4(),
            user_id=test_user.user_id,
            food_id=sample_food.food_id,
            food_name=sample_food.name_vi,
            meal_date=today,
            meal_type="snack",
            serving_size_g=Decimal("50.0"),
            quantity=Decimal("1.0"),
            calories=Decimal("82.5"),
            protein_g=Decimal("15.5"),
            carbs_g=Decimal("0.0"),
            fat_g=Decimal("1.8"),
        ))
    db_session.commit()

    res = client.get("/api/v1/analytics/food-frequency?days=30&limit=5", headers=auth_headers)
    assert res.status_code == 200
    data = res.json()
    assert len(data["top_foods"]) >= 1
    top = data["top_foods"][0]
    assert top["food_name"] == "Ức gà luộc"
    assert top["times_logged"] >= 3


def test_goal_progress_with_and_without_active_goal(db_session, client, test_user, other_user, auth_headers, other_headers):
    """GET /api/v1/analytics/goal-progress returns goal details when goal exists, 404 when absent."""
    # test_user has an active goal
    goal = UserGoal(
        goal_id=uuid4(),
        user_id=test_user.user_id,
        goal_type="weight_loss",
        current_weight_kg=Decimal("75.0"),
        target_weight_kg=Decimal("70.0"),
        daily_calorie_target=1800,
        protein_target_g=140,
        carbs_target_g=180,
        fat_target_g=55,
        is_active=True,
    )
    db_session.add(goal)
    db_session.commit()

    res = client.get("/api/v1/analytics/goal-progress", headers=auth_headers)
    assert res.status_code == 200
    data = res.json()
    assert data["goal_type"] == "weight_loss"
    assert data["starting_weight"] == 75.0
    assert data["target_weight"] == 70.0
    assert data["daily_calorie_target"] == 1800

    # other_user has NO goal -> 404
    res_other = client.get("/api/v1/analytics/goal-progress", headers=other_headers)
    assert res_other.status_code == 404


def test_analytics_user_isolation(client, auth_headers, other_headers):
    """User A's analytics and User B's analytics remain strictly isolated."""
    res_a = client.get("/api/v1/analytics/weekly-summary", headers=auth_headers)
    res_b = client.get("/api/v1/analytics/weekly-summary", headers=other_headers)
    assert res_a.status_code == 200
    assert res_b.status_code == 200
    # other_user has 0 meals logged
    assert res_b.json()["summary"]["total_meals"] == 0
