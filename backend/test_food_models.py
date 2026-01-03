"""Test Food Models"""

import sys
sys.path.append("backend")

from app.database import SessionLocal
from app.models.food import Food, FoodServing

db = SessionLocal()

try:
    # Create a food
    food = Food(
        name_vi="Cơm trắng",
        name_en="White Rice",
        category="grains",
        calories_per_100g=130,
        protein_per_100g=2.7,
        carbs_per_100g=28.2,
        fat_per_100g=0.3,
        is_verified=True
    )
    
    db.add(food)
    db.commit()
    db.refresh(food)
    
    print(f"✅ Food created: {food.name_vi}")
    print(f"   Calories: {food.calories_per_100g} per 100g")
    
    # Create servings
    serving1 = FoodServing(
        food_id=food.food_id,
        description="1 bát",
        serving_size_g=200,
        is_default=True
    )
    
    serving2 = FoodServing(
        food_id=food.food_id,
        description="1 chén",
        serving_size_g=150
    )
    
    db.add_all([serving1, serving2])
    db.commit()
    
    print(f"✅ Servings created: 2")
    print(f"   {serving1.description}: {serving1.serving_size_g}g")
    print(f"   {serving2.description}: {serving2.serving_size_g}g")
    
    # Test relationship
    food_with_servings = db.query(Food).filter(Food.name_vi == "Cơm trắng").first()
    print(f"\n✅ Servings count: {len(food_with_servings.servings)}")
    
    for serving in food_with_servings.servings:
        nutrition = serving.calculate_nutrition()
        print(f"   {nutrition['serving_description']}: {nutrition['calories']:.1f} calories")
    
    print("\n✅ ALL TESTS PASSED!")
    
except Exception as e:
    print(f"❌ Error: {e}")
    db.rollback()
    import traceback
    traceback.print_exc()
finally:
    db.close()