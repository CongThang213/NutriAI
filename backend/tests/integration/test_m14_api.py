"""
Integration tests for Milestone M14: Goal <-> WeightLog sync + Auth Security.

Covers:
- Goal creation automatically creates initial WeightLog if current_weight_kg is provided.
- Logging a new weight updates active goal's current_weight_kg.
- Logging a backdated weight does not overwrite newer current_weight_kg.
- GET /api/v1/users/me/goals/active/sync-status returns accurate metrics.
- POST /api/v1/auth/logout revokes access token (subsequent calls return 401).
- POST /api/v1/auth/refresh rotates refresh token and prevents replay attack.
- POST /api/v1/auth/change-password validates current password, enforces complexity,
  updates password hash, revokes old access token, and permits login with new password.
"""

import pytest
from datetime import date, timedelta
from decimal import Decimal
from uuid import uuid4

from app.models.user import User, UserGoal
from app.models.food_log import WeightLog
from app.utils.security import (
    create_access_token,
    create_refresh_token,
    get_password_hash,
)
from app.services.token_blacklist import is_token_blacklisted


def _auth_header_for_user(user: User) -> tuple[str, dict]:
    """Generate raw token and Bearer header."""
    token = create_access_token(
        data={"sub": str(user.user_id), "email": user.email}
    )
    return token, {"Authorization": f"Bearer {token}"}


@pytest.fixture
def m14_user(db_session):
    user = User(
        user_id=uuid4(),
        email=f"m14_{uuid4().hex[:8]}@example.com",
        password_hash=get_password_hash("Password123"),
        full_name="M14 Security User",
        is_active=True,
        is_admin=False,
    )
    db_session.add(user)
    db_session.commit()
    return user


class TestGoalWeightLogSync:
    """Test sync between weight logs and active nutrition goal."""

    def test_create_goal_initializes_weight_log(self, client, m14_user, db_session):
        _, headers = _auth_header_for_user(m14_user)
        target_date = date.today() + timedelta(days=60)
        payload = {
            "goal_type": "weight_loss",
            "current_weight_kg": 75.5,
            "target_weight_kg": 70.0,
            "target_date": target_date.isoformat(),
            "daily_calorie_target": 2000,
            "protein_target_g": 130,
            "carbs_target_g": 200,
            "fat_target_g": 60,
        }
        res = client.post("/api/v1/users/me/goals", json=payload, headers=headers)
        assert res.status_code == 201
        data = res.json()
        assert data["current_weight_kg"] == 75.5

        # Verify WeightLog was automatically created
        weight_log = db_session.query(WeightLog).filter(
            WeightLog.user_id == m14_user.user_id,
            WeightLog.measured_date == date.today(),
            WeightLog.is_deleted == False
        ).first()
        assert weight_log is not None
        assert float(weight_log.weight_kg) == 75.5

    def test_log_weight_updates_active_goal(self, client, m14_user, db_session):
        _, headers = _auth_header_for_user(m14_user)
        target_date = date.today() + timedelta(days=60)
        client.post("/api/v1/users/me/goals", json={
            "goal_type": "weight_loss",
            "current_weight_kg": 80.0,
            "target_weight_kg": 72.0,
            "target_date": target_date.isoformat(),
            "daily_calorie_target": 2000,
            "protein_target_g": 130,
            "carbs_target_g": 200,
            "fat_target_g": 60,
        }, headers=headers)

        # Log new weight for tomorrow
        tomorrow = date.today() + timedelta(days=1)
        res = client.post(
            "/api/v1/food-logs/weight",
            json={
                "weight_kg": 78.5,
                "measured_date": tomorrow.isoformat(),
                "notes": "After workout",
            },
            headers=headers
        )
        assert res.status_code == 201

        # Verify active goal has updated current_weight_kg
        goal_res = client.get("/api/v1/users/me/goals/active", headers=headers)
        assert goal_res.status_code == 200
        assert goal_res.json()["current_weight_kg"] == 78.5

    def test_backdated_weight_does_not_overwrite_newer_goal_weight(self, client, m14_user, db_session):
        _, headers = _auth_header_for_user(m14_user)
        target_date = date.today() + timedelta(days=60)
        client.post("/api/v1/users/me/goals", json={
            "goal_type": "weight_loss",
            "current_weight_kg": 75.0,
            "target_weight_kg": 70.0,
            "target_date": target_date.isoformat(),
            "daily_calorie_target": 2000,
            "protein_target_g": 130,
            "carbs_target_g": 200,
            "fat_target_g": 60,
        }, headers=headers)

        # Log backdated weight 10 days ago
        ten_days_ago = date.today() - timedelta(days=10)
        res = client.post(
            "/api/v1/food-logs/weight",
            json={
                "weight_kg": 85.0,
                "measured_date": ten_days_ago.isoformat(),
                "notes": "Historical record",
            },
            headers=headers
        )
        assert res.status_code == 201

        # Goal's current weight should remain 75.0 (the newer measurement)
        goal_res = client.get("/api/v1/users/me/goals/active", headers=headers)
        assert goal_res.status_code == 200
        assert goal_res.json()["current_weight_kg"] == 75.0

    def test_goal_sync_status_endpoint(self, client, m14_user):
        _, headers = _auth_header_for_user(m14_user)

        # 1. No active goal initially
        res_no_goal = client.get("/api/v1/users/me/goals/active/sync-status", headers=headers)
        assert res_no_goal.status_code == 200
        data_no_goal = res_no_goal.json()
        assert data_no_goal["has_active_goal"] is False

        # 2. Create weight loss goal: start 80kg -> target 70kg
        target_date = date.today() + timedelta(days=70)
        client.post("/api/v1/users/me/goals", json={
            "goal_type": "weight_loss",
            "current_weight_kg": 80.0,
            "target_weight_kg": 70.0,
            "target_date": target_date.isoformat(),
            "daily_calorie_target": 2000,
            "protein_target_g": 130,
            "carbs_target_g": 200,
            "fat_target_g": 60,
        }, headers=headers)

        # 3. Log a progress weight: 75kg
        tomorrow = date.today() + timedelta(days=1)
        client.post(
            "/api/v1/food-logs/weight",
            json={
                "weight_kg": 75.0,
                "measured_date": tomorrow.isoformat(),
                "notes": "Halfway check",
            },
            headers=headers
        )

        # Check sync status: lost 5kg out of 10kg => 50%
        sync_res = client.get("/api/v1/users/me/goals/active/sync-status", headers=headers)
        assert sync_res.status_code == 200
        sync_data = sync_res.json()
        assert sync_data["has_active_goal"] is True
        assert sync_data["starting_weight_kg"] == 80.0
        assert sync_data["current_weight_kg"] == 75.0
        assert sync_data["target_weight_kg"] == 70.0
        assert sync_data["progress_percent"] == 50.0
        assert sync_data["is_target_reached"] is False
        assert sync_data["total_weight_logs"] >= 2


class TestAuthSecurityAndBlacklist:
    """Test auth token revocation, logout, and password change."""

    def test_logout_revokes_token(self, client, m14_user):
        token, headers = _auth_header_for_user(m14_user)

        # Verify token works initially
        me_res = client.get("/api/v1/auth/me", headers=headers)
        assert me_res.status_code == 200

        # Logout
        logout_res = client.post("/api/v1/auth/logout", headers=headers)
        assert logout_res.status_code == 200
        assert "Đăng xuất thành công" in logout_res.json()["message"]

        # Subsequent call with same token must fail with 401
        after_logout = client.get("/api/v1/auth/me", headers=headers)
        assert after_logout.status_code == 401
        assert "Token đã bị vô hiệu hóa" in after_logout.json()["detail"]

    def test_refresh_token_rotation_and_replay_prevention(self, client, m14_user):
        # Create refresh token
        refresh_token = create_refresh_token(data={"sub": str(m14_user.user_id)})

        # First refresh succeeds
        res1 = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_token})
        assert res1.status_code == 200
        new_tokens = res1.json()
        assert "access_token" in new_tokens
        assert "refresh_token" in new_tokens

        # Attempt to replay the old refresh token must fail with 401
        res2 = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_token})
        assert res2.status_code == 401
        assert "Refresh token đã bị vô hiệu hóa" in res2.json()["detail"]

    def test_change_password_flow(self, client, m14_user):
        token, headers = _auth_header_for_user(m14_user)

        # 1. Reject incorrect current password
        bad_req = client.post("/api/v1/auth/change-password", json={
            "current_password": "WrongPassword999",
            "new_password": "NewSecretPassword123",
        }, headers=headers)
        assert bad_req.status_code == 400
        assert "Mật khẩu hiện tại không chính xác" in bad_req.json()["detail"]

        # 2. Reject same password
        same_req = client.post("/api/v1/auth/change-password", json={
            "current_password": "Password123",
            "new_password": "Password123",
        }, headers=headers)
        assert same_req.status_code == 400
        assert "Mật khẩu mới không được trùng" in same_req.json()["detail"]

        # 3. Successful password change
        change_res = client.post("/api/v1/auth/change-password", json={
            "current_password": "Password123",
            "new_password": "NewSecurePassword888",
        }, headers=headers)
        assert change_res.status_code == 200

        # 4. Old access token is now blacklisted
        me_after = client.get("/api/v1/auth/me", headers=headers)
        assert me_after.status_code == 401

        # 5. Can login with new password
        login_res = client.post("/api/v1/auth/login", json={
            "email": m14_user.email,
            "password": "NewSecurePassword888",
        })
        assert login_res.status_code == 200
        assert "access_token" in login_res.json()
