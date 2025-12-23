"""
Test Food Logging Service
"""

import sys
sys.path.append("backend")

from app.database import SessionLocal
from app.models.user import User
from app.models.food import Food, FoodServing
from app.services.food_log_service import (
    log_meal, get_daily_summary, get_food_logs_by_date,
    log_weight, get_weight_history, get_latest_weight
)
from datetime import date, datetime
from decimal import Decimal

db = SessionLocal()

try:
    print("=" * 60)
    print("🧪 TESTING FOOD LOGGING SERVICE")
    print("=" * 60)
    
    # ==========================================
    # SETUP: Get test user and food
    # ==========================================
    user = db.query(User).first()
    if not user:
        print("❌ No users found. Run test_models.py first!")
        exit(1)
    
    food = db.query(Food).filter(Food.name_vi == "Cơm trắng").first()
    if not food:
        print("❌ Food 'Cơm trắng' not found. Run seed_foods.py first!")
        exit(1)
    
    serving = db.query(FoodServing).filter(
        FoodServing.food_id == food.food_id,
        FoodServing.is_default == True
    ).first()
    
    print(f"\n✅ Test user: {user.email}")
    print(f"✅ Test food: {food.name_vi} ({food.calories_per_100g} cal/100g)")
    print(f"✅ Test serving: {serving.description} ({serving.serving_size_g}g)")
    
    # ==========================================
    # TEST 1: Log Breakfast
    # ==========================================
    print("\n" + "=" * 60)
    print("TEST 1: Logging Breakfast")
    print("=" * 60)
    
    log = log_meal(
        db=db,
        user_id=user.user_id,
        food_id=food.food_id,
        serving_id=serving.serving_id,
        meal_type="breakfast",
        meal_date=date.today(),
        quantity=1.0,
        meal_time=datetime.now(),
        notes="Bữa sáng đầu tiên"
    )
    
    print(f"✅ Logged: {log.food_name}")
    print(f"   Serving: {log.quantity} × {log.serving_size_g}g")
    print(f"   Calories: {log.calories}")
    print(f"   Protein: {log.protein_g}g")
    print(f"   Carbs: {log.carbs_g}g")
    print(f"   Fat: {log.fat_g}g")
    
    # ==========================================
    # TEST 2: Log Lunch (Different food)
    # ==========================================
    print("\n" + "=" * 60)
    print("TEST 2: Logging Lunch")
    print("=" * 60)
    
    # Find another food (phở)
    pho = db.query(Food).filter(Food.name_vi.like("%Phở%")).first()
    if pho:
        pho_serving = db.query(FoodServing).filter(
            FoodServing.food_id == pho.food_id
        ).first()
        
        log2 = log_meal(
            db=db,
            user_id=user.user_id,
            food_id=pho.food_id,
            serving_id=pho_serving.serving_id,
            meal_type="lunch",
            meal_date=date.today(),
            quantity=1.0
        )
        
        print(f"✅ Logged: {log2.food_name}")
        print(f"   Calories: {log2.calories}")
    
    # ==========================================
    # TEST 3: Get Daily Summary
    # ==========================================
    print("\n" + "=" * 60)
    print("TEST 3: Daily Summary")
    print("=" * 60)
    
    summary = get_daily_summary(
        db=db,
        user_id=user.user_id,
        target_date=date.today()
    )
    
    print(f"📊 Date: {summary['date']}")
    print(f"   Total Calories: {summary['total_calories']:.0f} kcal")
    print(f"   Total Protein: {summary['total_protein_g']:.1f}g")
    print(f"   Total Carbs: {summary['total_carbs_g']:.1f}g")
    print(f"   Total Fat: {summary['total_fat_g']:.1f}g")
    print(f"   Meal Count: {summary['meal_count']}")
    print(f"\n   Breakdown:")
    for meal_type, cals in summary['meals_breakdown'].items():
        print(f"   - {meal_type}: {cals:.0f} kcal")
    
    # ==========================================
    # TEST 4: Get Food Logs
    # ==========================================
    print("\n" + "=" * 60)
    print("TEST 4: Get Food Logs")
    print("=" * 60)
    
    logs = get_food_logs_by_date(
        db=db,
        user_id=user.user_id,
        target_date=date.today()
    )
    
    print(f"📋 Total logs today: {len(logs)}")
    for log in logs:
        print(f"   - {log.meal_type}: {log.food_name} ({log.calories} kcal)")
    
    # ==========================================
    # TEST 5: Log Weight
    # ==========================================
    print("\n" + "=" * 60)
    print("TEST 5: Logging Weight")
    print("=" * 60)
    
    weight_log = log_weight(
        db=db,
        user_id=user.user_id,
        weight_kg=70.5,
        measured_date=date.today(),
        notes="Cân buổi sáng"
    )
    
    print(f"✅ Logged weight: {weight_log.weight_kg}kg")
    print(f"   Date: {weight_log.measured_date}")
    print(f"   Notes: {weight_log.notes}")
    
    # ==========================================
    # TEST 6: Get Weight History
    # ==========================================
    print("\n" + "=" * 60)
    print("TEST 6: Weight History")
    print("=" * 60)
    
    history = get_weight_history(
        db=db,
        user_id=user.user_id,
        limit=10
    )
    
    print(f"📈 Weight history ({len(history)} entries):")
    for w in history:
        print(f"   {w.measured_date}: {w.weight_kg}kg")
    
    latest = get_latest_weight(db, user.user_id)
    print(f"\n   Latest: {latest.weight_kg}kg on {latest.measured_date}")
    
    print("\n" + "=" * 60)
    print("✅ ALL TESTS PASSED!")
    print("=" * 60)
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    db.rollback()
    import traceback
    traceback.print_exc()
finally:
    db.close()