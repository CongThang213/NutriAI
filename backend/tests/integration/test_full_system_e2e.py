"""
Milestone M15: Full System End-to-End Regression & Integration Test Suite.

Validates the complete NutriAI integrated workflow:
1. Auth & Onboarding: Registration -> Login -> Profile update -> Goal configuration
2. Tracking: Food logging -> Daily nutrition summary -> Weight logging -> Goal sync
3. Intelligent features: Ingredient NLP matching -> 7-day Meal Plan -> Shopping list generation
4. Analytics & AI: Advanced analytics dashboards -> Chatbot inquiry & history
5. Security & Isolation: IDOR protection across all domains (User A vs User B)
6. Lifecycle & Revocation: Password rotation -> Token blacklisting -> Clean logout
"""

import pytest
from datetime import date, timedelta
from decimal import Decimal
from uuid import uuid4

from app.models.user import User, UserProfile, UserGoal
from app.models.food import Food
from app.models.recipe import Recipe
from app.models.meal_plan import MealPlan, MealPlanItem
from app.models.food_log import FoodLog, WeightLog
from app.models.chat_history import ChatHistory
from app.utils.security import create_access_token, get_password_hash


def _auth_header_for_user(user: User) -> dict:
    token = create_access_token(
        data={"sub": str(user.user_id), "email": user.email}
    )
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def user_a(db_session):
    user = User(
        user_id=uuid4(),
        email=f"e2e_user_a_{uuid4().hex[:6]}@example.com",
        password_hash=get_password_hash("Password123!"),
        full_name="Nguyễn Văn A",
        is_active=True,
        is_admin=False,
    )
    db_session.add(user)
    db_session.commit()
    return user


@pytest.fixture
def user_b(db_session):
    user = User(
        user_id=uuid4(),
        email=f"e2e_user_b_{uuid4().hex[:6]}@example.com",
        password_hash=get_password_hash("Password123!"),
        full_name="Trần Thị B",
        is_active=True,
        is_admin=False,
    )
    db_session.add(user)
    db_session.commit()
    return user


@pytest.fixture
def verified_food(db_session):
    food = Food(
        food_id=uuid4(),
        name_vi="Thịt lợn nạc luộc",
        name_en="Boiled lean pork",
        category="protein",
        calories_per_100g=Decimal("145.0"),
        protein_per_100g=Decimal("26.0"),
        carbs_per_100g=Decimal("0.5"),
        fat_per_100g=Decimal("4.0"),
        is_verified=True,
        is_deleted=False,
    )
    db_session.add(food)
    db_session.commit()
    return food


@pytest.fixture
def verified_recipe(db_session):
    recipe = Recipe(
        recipe_id=uuid4(),
        name_vi="Canh bí đỏ thịt heo",
        category="Mon canh",
        servings=2,
        calories_per_serving=Decimal("250.0"),
        protein_per_serving=Decimal("18.0"),
        carbs_per_serving=Decimal("20.0"),
        fat_per_serving=Decimal("8.0"),
        is_verified=True,
        is_deleted=False,
    )
    db_session.add(recipe)
    db_session.commit()
    return recipe


class TestEndToEndUserJourney:
    """End-to-end full user journey from registration to analytics and session termination."""

    def test_complete_user_lifecycle_e2e(self, client, verified_food, verified_recipe):
        # -------------------------------------------------------------
        # STEP 1: Registration & Authentication
        # -------------------------------------------------------------
        unique_email = f"graduate_student_{uuid4().hex[:6]}@nutriai.vn"
        reg_payload = {
            "email": unique_email,
            "password": "InitialPassword123!",
            "full_name": "Lê Văn Tiến",
        }
        reg_res = client.post("/api/v1/auth/register", json=reg_payload)
        assert reg_res.status_code == 201
        registered_user = reg_res.json()
        assert registered_user["email"] == unique_email

        # Login
        login_res = client.post("/api/v1/auth/login", json={
            "email": unique_email,
            "password": "InitialPassword123!",
        })
        assert login_res.status_code == 200
        token_info = login_res.json()
        access_token = token_info["access_token"]
        refresh_token = token_info["refresh_token"]
        auth_headers = {"Authorization": f"Bearer {access_token}"}

        # -------------------------------------------------------------
        # STEP 2: Profile Setup
        # -------------------------------------------------------------
        profile_patch = {
            "gender": "male",
            "date_of_birth": "1998-04-12",
            "height_cm": 174.0,
            "activity_level": "moderately_active",
        }
        prof_res = client.patch("/api/v1/users/me/profile", json=profile_patch, headers=auth_headers)
        assert prof_res.status_code == 200
        prof_data = prof_res.json()
        assert prof_data["gender"] == "male"
        assert prof_data["height_cm"] == 174.0

        # -------------------------------------------------------------
        # STEP 3: Create Nutrition & Weight Goal
        # -------------------------------------------------------------
        target_date = date.today() + timedelta(days=60)
        goal_payload = {
            "goal_type": "weight_loss",
            "current_weight_kg": 76.0,
            "target_weight_kg": 70.0,
            "target_date": target_date.isoformat(),
            "daily_calorie_target": 1900,
            "protein_target_g": 130,
            "carbs_target_g": 190,
            "fat_target_g": 55,
        }
        goal_res = client.post("/api/v1/users/me/goals", json=goal_payload, headers=auth_headers)
        assert goal_res.status_code == 201
        active_goal = goal_res.json()
        assert active_goal["is_active"] is True
        assert active_goal["current_weight_kg"] == 76.0

        # Check initial sync status
        sync_res = client.get("/api/v1/users/me/goals/active/sync-status", headers=auth_headers)
        assert sync_res.status_code == 200
        sync_data = sync_res.json()
        assert sync_data["has_active_goal"] is True
        assert sync_data["starting_weight_kg"] == 76.0
        assert sync_data["current_weight_kg"] == 76.0
        assert sync_data["progress_percent"] == 0.0

        # -------------------------------------------------------------
        # STEP 4: Food Logging & Daily Summary
        # -------------------------------------------------------------
        today_str = date.today().isoformat()
        food_log_payload = {
            "food_id": str(verified_food.food_id),
            "meal_type": "lunch",
            "meal_date": today_str,
            "quantity": 1.5,
            "serving_size_g": 100.0,
            "notes": "Bữa trưa dinh dưỡng",
        }
        log_res = client.post("/api/v1/food-logs/", json=food_log_payload, headers=auth_headers)
        assert log_res.status_code == 201
        logged_item = log_res.json()
        assert logged_item["meal_type"] == "lunch"

        # Check daily summary
        summary_res = client.get(f"/api/v1/food-logs/summary?meal_date={today_str}", headers=auth_headers)
        assert summary_res.status_code == 200
        summary_data = summary_res.json()
        assert summary_data["total_calories"] > 0
        assert summary_data["total_protein_g"] > 0

        # -------------------------------------------------------------
        # STEP 5: Weight Logging & Goal Auto-Sync
        # -------------------------------------------------------------
        # Log progress measurement on tomorrow (73.0kg out of 76kg -> 70kg, exactly 50% done)
        tomorrow_str = (date.today() + timedelta(days=1)).isoformat()
        weight_res = client.post(
            "/api/v1/food-logs/weight",
            json={"weight_kg": 73.0, "measured_date": tomorrow_str, "notes": "Cân sáng"},
            headers=auth_headers,
        )
        assert weight_res.status_code == 201

        # Verify active goal and sync status updated
        sync_after_weight = client.get("/api/v1/users/me/goals/active/sync-status", headers=auth_headers)
        assert sync_after_weight.status_code == 200
        sync_metrics = sync_after_weight.json()
        assert sync_metrics["current_weight_kg"] == 73.0
        assert sync_metrics["progress_percent"] == 50.0

        # -------------------------------------------------------------
        # STEP 6: Ingredient Matcher (NLP & Synonyms)
        # -------------------------------------------------------------
        match_res = client.post(
            "/api/v1/ingredients/match",
            json={"query": "thịt lợn nạc"},
            headers=auth_headers,
        )
        assert match_res.status_code == 200
        match_data = match_res.json()
        assert match_data["matched_count"] >= 1
        assert len(match_data["results"]) >= 1
        assert match_data["results"][0]["matched"] is True

        # -------------------------------------------------------------
        # STEP 7: Meal Plan Management & Shopping List
        # -------------------------------------------------------------
        start_date = date.today()
        end_date = start_date + timedelta(days=6)
        plan_res = client.post(
            "/api/v1/meal-plans",
            json={
                "plan_name": "Kế hoạch dinh dưỡng tuần 1",
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
                "target_calories": 1900,
            },
            headers=auth_headers,
        )
        assert plan_res.status_code == 201
        plan_id = plan_res.json()["plan_id"]

        # Add food item to plan
        item1_res = client.post(
            f"/api/v1/meal-plans/{plan_id}/items",
            json={
                "food_id": str(verified_food.food_id),
                "day_date": start_date.isoformat(),
                "meal_type": "lunch",
                "quantity": 1.0,
                "serving_size_g": 150.0,
            },
            headers=auth_headers,
        )
        assert item1_res.status_code == 201

        # Add recipe item to plan
        item2_res = client.post(
            f"/api/v1/meal-plans/{plan_id}/items",
            json={
                "recipe_id": str(verified_recipe.recipe_id),
                "day_date": (start_date + timedelta(days=1)).isoformat(),
                "meal_type": "dinner",
                "quantity": 1.0,
            },
            headers=auth_headers,
        )
        assert item2_res.status_code == 201

        # Activate meal plan
        act_res = client.post(f"/api/v1/meal-plans/{plan_id}/activate", headers=auth_headers)
        assert act_res.status_code == 200
        assert act_res.json()["is_active"] is True

        # Generate shopping list from active meal plan
        shop_res = client.get("/api/v1/meal-plans/active/shopping-list", headers=auth_headers)
        assert shop_res.status_code == 200
        shop_data = shop_res.json()
        assert shop_data["plan_id"] == plan_id
        assert "shopping_list" in shop_data
        assert shop_data["total_items"] >= 1

        # -------------------------------------------------------------
        # STEP 8: Advanced Analytics Dashboards
        # -------------------------------------------------------------
        start_date_str = (date.today() - timedelta(days=6)).isoformat()
        end_date_str = date.today().isoformat()
        trends_res = client.get(
            f"/api/v1/analytics/nutrition-trends?start_date={start_date_str}&end_date={end_date_str}&group_by=day",
            headers=auth_headers,
        )
        assert trends_res.status_code == 200
        assert "trends" in trends_res.json()

        weekly_res = client.get("/api/v1/analytics/weekly-summary", headers=auth_headers)
        assert weekly_res.status_code == 200

        macro_res = client.get("/api/v1/analytics/macro-distribution", headers=auth_headers)
        assert macro_res.status_code == 200

        progress_res = client.get("/api/v1/analytics/goal-progress", headers=auth_headers)
        assert progress_res.status_code == 200

        # -------------------------------------------------------------
        # STEP 9: AI Chat & History
        # -------------------------------------------------------------
        chat_health = client.get("/api/v1/chat/health", headers=auth_headers)
        assert chat_health.status_code == 200

        chat_hist = client.get("/api/v1/chat/history", headers=auth_headers)
        assert chat_hist.status_code == 200
        assert isinstance(chat_hist.json(), list)

        # -------------------------------------------------------------
        # STEP 10: Auth Security, Refresh Rotation & Logout
        # -------------------------------------------------------------
        # Rotate refresh token
        rotate_res = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_token})
        assert rotate_res.status_code == 200
        new_tokens = rotate_res.json()
        new_access_token = new_tokens["access_token"]
        new_refresh_token = new_tokens["refresh_token"]

        # Ensure old refresh token is now dead
        replay_res = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_token})
        assert replay_res.status_code == 401

        # Change password
        new_auth_headers = {"Authorization": f"Bearer {new_access_token}"}
        change_res = client.post(
            "/api/v1/auth/change-password",
            json={
                "current_password": "InitialPassword123!",
                "new_password": "ChangedSecurePass456!",
            },
            headers=new_auth_headers,
        )
        assert change_res.status_code == 200

        # Old access token must now be blacklisted
        me_with_old_token = client.get("/api/v1/auth/me", headers=new_auth_headers)
        assert me_with_old_token.status_code == 401

        # Login with newly set password
        final_login = client.post("/api/v1/auth/login", json={
            "email": unique_email,
            "password": "ChangedSecurePass456!",
        })
        assert final_login.status_code == 200
        final_token = final_login.json()["access_token"]
        final_headers = {"Authorization": f"Bearer {final_token}"}

        # Logout & blacklist final token
        logout_res = client.post("/api/v1/auth/logout", headers=final_headers)
        assert logout_res.status_code == 200

        # Final verification: token invalid after logout
        me_after_logout = client.get("/api/v1/auth/me", headers=final_headers)
        assert me_after_logout.status_code == 401


class TestMultiUserSecurityAndIsolation:
    """Rigorous tenant isolation: User B cannot access or tamper with User A's data (chống IDOR)."""

    def test_meal_plan_and_shopping_list_isolation(self, client, user_a, user_b):
        headers_a = _auth_header_for_user(user_a)
        headers_b = _auth_header_for_user(user_b)

        # User A creates meal plan
        res_a = client.post(
            "/api/v1/meal-plans",
            json={
                "plan_name": "Plan của User A",
                "start_date": date.today().isoformat(),
                "end_date": (date.today() + timedelta(days=6)).isoformat(),
                "target_calories": 2000,
            },
            headers=headers_a,
        )
        assert res_a.status_code == 201
        plan_a_id = res_a.json()["plan_id"]

        # User B attempts to access User A's plan -> 404 (isolation)
        res_b_get = client.get(f"/api/v1/meal-plans/{plan_a_id}", headers=headers_b)
        assert res_b_get.status_code == 404

        # User B attempts to update User A's plan -> 404
        res_b_patch = client.patch(
            f"/api/v1/meal-plans/{plan_a_id}",
            json={"plan_name": "Hack bởi User B"},
            headers=headers_b,
        )
        assert res_b_patch.status_code == 404

        # User B attempts to access shopping list of User A's plan -> 404
        res_b_shop = client.get(f"/api/v1/meal-plans/{plan_a_id}/shopping-list", headers=headers_b)
        assert res_b_shop.status_code == 404

        # User B attempts to delete User A's plan -> 404
        res_b_del = client.delete(f"/api/v1/meal-plans/{plan_a_id}", headers=headers_b)
        assert res_b_del.status_code == 404

    def test_goal_and_weight_log_isolation(self, client, user_a, user_b):
        headers_a = _auth_header_for_user(user_a)
        headers_b = _auth_header_for_user(user_b)

        # User A creates goal
        target_date = date.today() + timedelta(days=60)
        res_a = client.post(
            "/api/v1/users/me/goals",
            json={
                "goal_type": "weight_loss",
                "current_weight_kg": 75.0,
                "target_weight_kg": 68.0,
                "target_date": target_date.isoformat(),
                "daily_calorie_target": 2000,
                "protein_target_g": 130,
                "carbs_target_g": 200,
                "fat_target_g": 60,
            },
            headers=headers_a,
        )
        assert res_a.status_code == 201
        goal_a_id = res_a.json()["goal_id"]

        # User B cannot update User A's goal
        res_b_update = client.patch(
            f"/api/v1/users/me/goals/{goal_a_id}",
            json={"daily_calorie_target": 3500},
            headers=headers_b,
        )
        assert res_b_update.status_code == 404

        # User B cannot deactivate User A's goal
        res_b_del = client.delete(f"/api/v1/users/me/goals/{goal_a_id}", headers=headers_b)
        assert res_b_del.status_code == 404

    def test_analytics_and_chat_isolation(self, client, user_a, user_b, db_session):
        headers_a = _auth_header_for_user(user_a)
        headers_b = _auth_header_for_user(user_b)

        # Seed private chat history for User A
        chat_a = ChatHistory(
            user_id=user_a.user_id,
            session_id=f"sess_{uuid4()}",
            message="Tin nhắn bí mật của User A",
            response="Câu trả lời bảo mật",
        )
        db_session.add(chat_a)
        db_session.commit()

        # User B queries chat history -> should NOT see User A's message
        res_b = client.get("/api/v1/chat/history", headers=headers_b)
        assert res_b.status_code == 200
        messages = [m["message"] for m in res_b.json()]
        assert "Tin nhắn bí mật của User A" not in messages


class TestDataIntegrityAndSoftDelete:
    """Verify soft-delete semantics and database constraint integrity."""

    def test_meal_plan_soft_delete_preserves_records(self, client, user_a, db_session):
        headers_a = _auth_header_for_user(user_a)

        # Create plan
        res = client.post(
            "/api/v1/meal-plans",
            json={
                "plan_name": "Kế hoạch kiểm tra Soft Delete",
                "start_date": date.today().isoformat(),
                "end_date": (date.today() + timedelta(days=6)).isoformat(),
                "target_calories": 2000,
            },
            headers=headers_a,
        )
        assert res.status_code == 201
        plan_id = res.json()["plan_id"]

        # Delete plan via API (soft delete)
        del_res = client.delete(f"/api/v1/meal-plans/{plan_id}", headers=headers_a)
        assert del_res.status_code == 204

        # API returns 404 on subsequent get
        get_res = client.get(f"/api/v1/meal-plans/{plan_id}", headers=headers_a)
        assert get_res.status_code == 404

        # Database record still exists with is_deleted = True
        db_plan = db_session.query(MealPlan).filter(MealPlan.plan_id == plan_id).first()
        assert db_plan is not None
        assert db_plan.is_deleted is True

    def test_single_active_goal_invariant(self, client, user_a, db_session):
        headers_a = _auth_header_for_user(user_a)
        target_date = date.today() + timedelta(days=60)

        # Create goal 1
        res1 = client.post(
            "/api/v1/users/me/goals",
            json={
                "goal_type": "weight_loss",
                "current_weight_kg": 80.0,
                "target_weight_kg": 72.0,
                "target_date": target_date.isoformat(),
                "daily_calorie_target": 2000,
                "protein_target_g": 130,
                "carbs_target_g": 200,
                "fat_target_g": 60,
            },
            headers=headers_a,
        )
        assert res1.status_code == 201
        goal1_id = res1.json()["goal_id"]

        # Create goal 2
        res2 = client.post(
            "/api/v1/users/me/goals",
            json={
                "goal_type": "weight_gain",
                "current_weight_kg": 72.0,
                "target_weight_kg": 76.0,
                "target_date": target_date.isoformat(),
                "daily_calorie_target": 2400,
                "protein_target_g": 160,
                "carbs_target_g": 250,
                "fat_target_g": 70,
            },
            headers=headers_a,
        )
        assert res2.status_code == 201
        goal2_id = res2.json()["goal_id"]

        # Verify only goal 2 is active, goal 1 was automatically deactivated
        active_goals = db_session.query(UserGoal).filter(
            UserGoal.user_id == user_a.user_id,
            UserGoal.is_active == True,
            UserGoal.is_deleted == False,
        ).all()
        assert len(active_goals) == 1
        assert str(active_goals[0].goal_id) == str(goal2_id)
