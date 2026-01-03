"""
Test SQLAlchemy Models
"""

import sys
sys.path.append("backend")

from app.database import engine, SessionLocal, Base
from app.models.user import User, UserProfile, UserGoal
from datetime import date


print("=" * 50)
print("🧪 Testing Models with Existing Database")
print("=" * 50)

# Create session
db = SessionLocal()

try:
    # ==========================================
    # TEST 1: Create User
    # ==========================================
    print("\n" + "="*50)
    print("TEST 1: Creating User")
    print("="*50)
    
    user = User(
        email="test@example.com",
        password_hash="hashed_password_here",
        full_name="Test User",
        is_active=True
    )
    
    db.add(user)
    db.commit()
    db.refresh(user)  # Refresh để lấy values từ DB
    
    print(f"✅ User created: {user.user_id}")
    print(f"   Email: {user.email}")
    print(f"   Created at: {user.created_at}")
    
    # ==========================================
    # TEST 2: Create UserProfile (1-to-1)
    # ==========================================
    print("\n" + "="*50)
    print("TEST 2: Creating UserProfile")
    print("="*50)
    
    profile = UserProfile(
        user_id=user.user_id,  # Link to user
        date_of_birth=date(1990, 1, 1),
        gender="male",
        height_cm=175.5,
        activity_level="moderately_active"
    )
    
    db.add(profile)
    db.commit()
    
    print(f"✅ Profile created for user: {user.email}")
    print(f"   Height: {profile.height_cm} cm")
    
    # ==========================================
    # TEST 3: Access via Relationship
    # ==========================================
    print("\n" + "="*50)
    print("TEST 3: Testing Relationships")
    print("="*50)
    
    # Fetch user again
    fetched_user = db.query(User).filter(User.email == "test@example.com").first()
    
    # Access profile via relationship (no JOIN needed!)
    print(f"User email: {fetched_user.email}")
    print(f"User height: {fetched_user.profile.height_cm} cm")  # ⬅️ Magic!
    print("✅ Relationship works!")
    
    # ==========================================
    # TEST 4: Create Goal (1-to-many)
    # ==========================================
    print("\n" + "="*50)
    print("TEST 4: Creating UserGoal")
    print("="*50)
    
    goal = UserGoal(
        user_id=user.user_id,
        goal_type="weight_loss",
        current_weight_kg=80.0,
        target_weight_kg=70.0,
        daily_calorie_target=2000,
        protein_target_g=150,
        carbs_target_g=200,
        fat_target_g=60,
        food_allergies=["peanuts", "shellfish"],
        is_active=True
    )
    
    db.add(goal)
    db.commit()
    
    print(f"✅ Goal created: {goal.goal_type}")
    print(f"   Target: {goal.target_weight_kg} kg")
    
    # ==========================================
    # TEST 5: Query with Relationships
    # ==========================================
    print("\n" + "="*50)
    print("TEST 5: Query with Eager Loading")
    print("="*50)
    
    from sqlalchemy.orm import joinedload
    
    # Eager load relationships (1 query thay vì N+1)
    user_with_data = db.query(User)\
        .options(joinedload(User.profile))\
        .options(joinedload(User.goals))\
        .filter(User.email == "test@example.com")\
        .first()
    
    print(f"User: {user_with_data.email}")
    print(f"Height: {user_with_data.profile.height_cm} cm")
    print(f"Goals count: {len(user_with_data.goals)}")
    print(f"Active goal: {user_with_data.goals[0].goal_type}")
    
    print("\n" + "="*50)
    print("✅ ALL TESTS PASSED!")
    print("="*50)
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    db.rollback()
    import traceback
    traceback.print_exc()
    
finally:
    db.close()