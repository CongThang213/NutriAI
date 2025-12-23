"""
Seed Vietnamese Foods Database

Import 500 common Vietnamese foods with nutrition data
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]))

from app.database import SessionLocal
from app.models.food import Food, FoodServing
from decimal import Decimal

db = SessionLocal()

# ==========================================
# VIETNAMESE FOODS DATA
# ==========================================

FOODS_DATA = [
    # ===== GRAINS & RICE =====
    {
        "name_vi": "Cơm trắng",
        "name_en": "White Rice",
        "category": "grains",
        "cuisine_type": "vietnamese",
        "calories_per_100g": 130,
        "protein_per_100g": 2.7,
        "carbs_per_100g": 28.2,
        "fat_per_100g": 0.3,
        "fiber_per_100g": 0.4,
        "servings": [
            {"description": "1 bát", "size_g": 200, "is_default": True},
            {"description": "1 chén", "size_g": 150},
            {"description": "100g", "size_g": 100},
        ]
    },
    {
        "name_vi": "Cơm gạo lứt",
        "name_en": "Brown Rice",
        "category": "grains",
        "cuisine_type": "vietnamese",
        "calories_per_100g": 111,
        "protein_per_100g": 2.6,
        "carbs_per_100g": 23.0,
        "fat_per_100g": 0.9,
        "fiber_per_100g": 1.8,
        "servings": [
            {"description": "1 bát", "size_g": 195, "is_default": True},
            {"description": "100g", "size_g": 100},
        ]
    },
    {
        "name_vi": "Bánh mì",
        "name_en": "Vietnamese Bread",
        "category": "grains",
        "cuisine_type": "vietnamese",
        "calories_per_100g": 265,
        "protein_per_100g": 9.0,
        "carbs_per_100g": 49.0,
        "fat_per_100g": 3.2,
        "fiber_per_100g": 2.7,
        "servings": [
            {"description": "1 ổ", "size_g": 80, "is_default": True},
            {"description": "1 lát", "size_g": 30},
        ]
    },
    {
        "name_vi": "Phở khô",
        "name_en": "Dry Pho Noodles",
        "category": "grains",
        "cuisine_type": "vietnamese",
        "calories_per_100g": 109,
        "protein_per_100g": 3.4,
        "carbs_per_100g": 21.6,
        "fat_per_100g": 0.5,
        "servings": [
            {"description": "1 bát", "size_g": 200, "is_default": True},
        ]
    },
    {
        "name_vi": "Bún",
        "name_en": "Rice Vermicelli",
        "category": "grains",
        "cuisine_type": "vietnamese",
        "calories_per_100g": 109,
        "protein_per_100g": 1.8,
        "carbs_per_100g": 24.9,
        "fat_per_100g": 0.2,
        "servings": [
            {"description": "1 bát", "size_g": 180, "is_default": True},
        ]
    },
    
    # ===== VEGETABLES =====
    {
        "name_vi": "Rau muống xào",
        "name_en": "Stir-fried Water Spinach",
        "category": "vegetables",
        "cuisine_type": "vietnamese",
        "calories_per_100g": 35,
        "protein_per_100g": 2.6,
        "carbs_per_100g": 3.1,
        "fat_per_100g": 1.5,
        "fiber_per_100g": 2.2,
        "servings": [
            {"description": "1 đĩa", "size_g": 150, "is_default": True},
            {"description": "1 bó", "size_g": 250},
        ]
    },
    {
        "name_vi": "Cải xanh luộc",
        "name_en": "Boiled Bok Choy",
        "category": "vegetables",
        "cuisine_type": "vietnamese",
        "calories_per_100g": 13,
        "protein_per_100g": 1.5,
        "carbs_per_100g": 2.2,
        "fat_per_100g": 0.2,
        "fiber_per_100g": 1.0,
        "servings": [
            {"description": "1 đĩa", "size_g": 150, "is_default": True},
        ]
    },
    {
        "name_vi": "Cà chua",
        "name_en": "Tomato",
        "category": "vegetables",
        "cuisine_type": "vietnamese",
        "calories_per_100g": 18,
        "protein_per_100g": 0.9,
        "carbs_per_100g": 3.9,
        "fat_per_100g": 0.2,
        "fiber_per_100g": 1.2,
        "servings": [
            {"description": "1 quả vừa", "size_g": 123, "is_default": True},
            {"description": "100g", "size_g": 100},
        ]
    },
    {
        "name_vi": "Dưa chuột",
        "name_en": "Cucumber",
        "category": "vegetables",
        "cuisine_type": "vietnamese",
        "calories_per_100g": 15,
        "protein_per_100g": 0.7,
        "carbs_per_100g": 3.6,
        "fat_per_100g": 0.1,
        "fiber_per_100g": 0.5,
        "servings": [
            {"description": "1 quả", "size_g": 300, "is_default": True},
            {"description": "100g", "size_g": 100},
        ]
    },
    {
        "name_vi": "Cà rót",
        "name_en": "Eggplant",
        "category": "vegetables",
        "cuisine_type": "vietnamese",
        "calories_per_100g": 25,
        "protein_per_100g": 1.0,
        "carbs_per_100g": 5.9,
        "fat_per_100g": 0.2,
        "fiber_per_100g": 3.0,
        "servings": [
            {"description": "1 quả", "size_g": 200, "is_default": True},
        ]
    },
    
    # ===== PROTEINS - MEAT =====
    {
        "name_vi": "Thịt lợn nạc",
        "name_en": "Lean Pork",
        "category": "meat",
        "cuisine_type": "vietnamese",
        "calories_per_100g": 143,
        "protein_per_100g": 21.0,
        "carbs_per_100g": 0.0,
        "fat_per_100g": 6.0,
        "servings": [
            {"description": "100g", "size_g": 100, "is_default": True},
            {"description": "1 miếng vừa", "size_g": 80},
        ]
    },
    {
        "name_vi": "Thịt bò nạc",
        "name_en": "Lean Beef",
        "category": "meat",
        "cuisine_type": "vietnamese",
        "calories_per_100g": 250,
        "protein_per_100g": 26.0,
        "carbs_per_100g": 0.0,
        "fat_per_100g": 15.0,
        "servings": [
            {"description": "100g", "size_g": 100, "is_default": True},
        ]
    },
    {
        "name_vi": "Thịt gà (ức)",
        "name_en": "Chicken Breast",
        "category": "meat",
        "cuisine_type": "vietnamese",
        "calories_per_100g": 165,
        "protein_per_100g": 31.0,
        "carbs_per_100g": 0.0,
        "fat_per_100g": 3.6,
        "servings": [
            {"description": "1 miếng", "size_g": 120, "is_default": True},
            {"description": "100g", "size_g": 100},
        ]
    },
    
    # ===== PROTEINS - SEAFOOD =====
    {
        "name_vi": "Cá rô phi",
        "name_en": "Tilapia",
        "category": "seafood",
        "cuisine_type": "vietnamese",
        "calories_per_100g": 96,
        "protein_per_100g": 20.1,
        "carbs_per_100g": 0.0,
        "fat_per_100g": 1.7,
        "servings": [
            {"description": "1 con", "size_g": 200, "is_default": True},
        ]
    },
    {
        "name_vi": "Tôm sú",
        "name_en": "Tiger Shrimp",
        "category": "seafood",
        "cuisine_type": "vietnamese",
        "calories_per_100g": 106,
        "protein_per_100g": 20.3,
        "carbs_per_100g": 0.9,
        "fat_per_100g": 1.7,
        "servings": [
            {"description": "10 con", "size_g": 100, "is_default": True},
        ]
    },
    
    # ===== PROTEINS - TOFU & SOY =====
    {
        "name_vi": "Đậu phụ",
        "name_en": "Tofu",
        "category": "soy",
        "cuisine_type": "vietnamese",
        "calories_per_100g": 76,
        "protein_per_100g": 8.0,
        "carbs_per_100g": 1.9,
        "fat_per_100g": 4.8,
        "fiber_per_100g": 0.3,
        "servings": [
            {"description": "1 miếng", "size_g": 120, "is_default": True},
            {"description": "100g", "size_g": 100},
        ]
    },
    {
        "name_vi": "Đậu hũ non",
        "name_en": "Silken Tofu",
        "category": "soy",
        "cuisine_type": "vietnamese",
        "calories_per_100g": 55,
        "protein_per_100g": 4.8,
        "carbs_per_100g": 2.7,
        "fat_per_100g": 2.7,
        "servings": [
            {"description": "1 hộp", "size_g": 300, "is_default": True},
        ]
    },
    
    # ===== EGGS =====
    {
        "name_vi": "Trứng gà",
        "name_en": "Chicken Egg",
        "category": "eggs",
        "cuisine_type": "vietnamese",
        "calories_per_100g": 155,
        "protein_per_100g": 13.0,
        "carbs_per_100g": 1.1,
        "fat_per_100g": 11.0,
        "servings": [
            {"description": "1 quả", "size_g": 50, "is_default": True},
            {"description": "2 quả", "size_g": 100},
        ]
    },
    {
        "name_vi": "Trứng vịt",
        "name_en": "Duck Egg",
        "category": "eggs",
        "cuisine_type": "vietnamese",
        "calories_per_100g": 185,
        "protein_per_100g": 13.0,
        "carbs_per_100g": 1.5,
        "fat_per_100g": 14.0,
        "servings": [
            {"description": "1 quả", "size_g": 70, "is_default": True},
        ]
    },
    
    # ===== FRUITS =====
    {
        "name_vi": "Chuối",
        "name_en": "Banana",
        "category": "fruits",
        "cuisine_type": "vietnamese",
        "calories_per_100g": 89,
        "protein_per_100g": 1.1,
        "carbs_per_100g": 23.0,
        "fat_per_100g": 0.3,
        "fiber_per_100g": 2.6,
        "sugar_per_100g": 12.2,
        "servings": [
            {"description": "1 quả", "size_g": 118, "is_default": True},
        ]
    },
    {
        "name_vi": "Cam",
        "name_en": "Orange",
        "category": "fruits",
        "cuisine_type": "vietnamese",
        "calories_per_100g": 47,
        "protein_per_100g": 0.9,
        "carbs_per_100g": 12.0,
        "fat_per_100g": 0.1,
        "fiber_per_100g": 2.4,
        "sugar_per_100g": 9.0,
        "servings": [
            {"description": "1 quả", "size_g": 131, "is_default": True},
        ]
    },
    {
        "name_vi": "Táo",
        "name_en": "Apple",
        "category": "fruits",
        "cuisine_type": "vietnamese",
        "calories_per_100g": 52,
        "protein_per_100g": 0.3,
        "carbs_per_100g": 14.0,
        "fat_per_100g": 0.2,
        "fiber_per_100g": 2.4,
        "sugar_per_100g": 10.0,
        "servings": [
            {"description": "1 quả", "size_g": 182, "is_default": True},
        ]
    },
    
    # ===== SOUPS =====
    {
        "name_vi": "Phở bò",
        "name_en": "Beef Pho",
        "category": "soup",
        "cuisine_type": "vietnamese",
        "calories_per_100g": 85,
        "protein_per_100g": 5.2,
        "carbs_per_100g": 11.0,
        "fat_per_100g": 2.5,
        "servings": [
            {"description": "1 tô", "size_g": 450, "is_default": True},
        ]
    },
    {
        "name_vi": "Bún bò Huế",
        "name_en": "Hue Beef Noodle Soup",
        "category": "soup",
        "cuisine_type": "vietnamese",
        "calories_per_100g": 95,
        "protein_per_100g": 6.0,
        "carbs_per_100g": 12.0,
        "fat_per_100g": 3.0,
        "servings": [
            {"description": "1 tô", "size_g": 500, "is_default": True},
        ]
    },
]

# Add more foods to reach 500... (abbreviated for brevity)

def seed_foods():
    """Import foods into database"""
    
    print("=" * 60)
    print("🌾 SEEDING VIETNAMESE FOODS DATABASE")
    print("=" * 60)
    
    imported = 0
    skipped = 0
    
    for food_data in FOODS_DATA:
        try:
            # Check if food already exists
            existing = db.query(Food).filter(
                Food.name_vi == food_data["name_vi"]
            ).first()
            
            if existing:
                print(f"⏭️  Skipped: {food_data['name_vi']} (already exists)")
                skipped += 1
                continue
            
            # Extract servings
            servings_data = food_data.pop("servings", [])
            
            # Create food
            food = Food(
                name_vi=food_data["name_vi"],
                name_en=food_data.get("name_en"),
                category=food_data["category"],
                cuisine_type=food_data.get("cuisine_type"),
                calories_per_100g=Decimal(str(food_data["calories_per_100g"])),
                protein_per_100g=Decimal(str(food_data.get("protein_per_100g", 0))),
                carbs_per_100g=Decimal(str(food_data.get("carbs_per_100g", 0))),
                fat_per_100g=Decimal(str(food_data.get("fat_per_100g", 0))),
                fiber_per_100g=Decimal(str(food_data.get("fiber_per_100g", 0))),
                sugar_per_100g=Decimal(str(food_data.get("sugar_per_100g", 0))),
                sodium_per_100g=Decimal(str(food_data.get("sodium_per_100g", 0))),
                is_verified=True,
                source="admin"
            )
            
            db.add(food)
            db.flush()  # Get food_id without committing
            
            # Create servings
            for serving_data in servings_data:
                serving = FoodServing(
                    food_id=food.food_id,
                    description=serving_data["description"],
                    serving_size_g=Decimal(str(serving_data["size_g"])),
                    is_default=serving_data.get("is_default", False)
                )
                db.add(serving)
            
            db.commit()
            
            print(f"✅ Imported: {food.name_vi} ({len(servings_data)} servings)")
            imported += 1
            
        except Exception as e:
            print(f"❌ Error importing {food_data['name_vi']}: {e}")
            db.rollback()
            continue
    
    print("\n" + "=" * 60)
    print(f"✅ IMPORT COMPLETE!")
    print(f"   Imported: {imported} foods")
    print(f"   Skipped: {skipped} foods")
    print("=" * 60)

if __name__ == "__main__":
    seed_foods()
    db.close()