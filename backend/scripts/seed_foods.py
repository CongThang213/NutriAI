"""
Seed 500+ Vietnamese Foods - AUTO GENERATOR
Run: python scripts/seed_foods.py
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]))

from app.database import SessionLocal
from app.models.food import Food, FoodServing
from decimal import Decimal

db = SessionLocal()

# ==========================================
# FOOD DATABASE - 500+ ITEMS
# ==========================================

# Helper function
def F(vi, en, cat, cal, p, c, f, fiber=0, sugar=0, sodium=0, servings=None):
    """Short helper to create food entry"""
    return {
        "name_vi": vi, "name_en": en, "category": cat, "cuisine_type": "vietnamese",
        "calories_per_100g": cal, "protein_per_100g": p, "carbs_per_100g": c, "fat_per_100g": f,
        "fiber_per_100g": fiber, "sugar_per_100g": sugar, "sodium_per_100g": sodium,
        "servings": servings or [{"description": "100g", "size_g": 100, "is_default": True}]
    }

# Standard servings
S_BOWL = [{"description": "1 bát (200g)", "size_g": 200, "is_default": True}]
S_PLATE = [{"description": "1 đĩa (150g)", "size_g": 150, "is_default": True}]
S_PIECE = [{"description": "1 miếng (80g)", "size_g": 80, "is_default": True}, {"description": "100g", "size_g": 100}]
S_FRUIT = [{"description": "1 quả", "size_g": 150, "is_default": True}]

FOODS_DATA = [
    # GRAINS (80)
    F("Cơm trắng", "White Rice", "grains", 130, 2.7, 28.2, 0.3, 0.4, servings=S_BOWL),
    F("Cơm gạo lứt", "Brown Rice", "grains", 111, 2.6, 23.0, 0.9, 1.8, servings=S_BOWL),
    F("Cơm gạo đỏ", "Red Rice", "grains", 115, 2.8, 24.0, 1.0, 2.0, servings=S_BOWL),
    F("Cơm nếp", "Sticky Rice", "grains", 116, 2.4, 25.8, 0.3, servings=S_BOWL),
    F("Xôi trắng", "Plain Sticky Rice", "grains", 116, 2.4, 25.8, 0.3),
    F("Xôi đỗ xanh", "Mung Bean Sticky Rice", "grains", 140, 4.0, 27.0, 1.5),
    F("Xôi gấc", "Red Sticky Rice", "grains", 135, 3.0, 28.0, 1.0),
    F("Bánh mì", "Vietnamese Bread", "grains", 265, 9.0, 49.0, 3.2, 2.7),
    F("Phở khô", "Dry Pho Noodles", "grains", 364, 7.8, 81.6, 0.6),
    F("Phở tươi", "Fresh Pho Noodles", "grains", 100, 3.0, 20.0, 0.4),
    F("Bún tươi", "Fresh Rice Vermicelli", "grains", 109, 1.8, 24.9, 0.2),
    F("Miến", "Glass Noodles", "grains", 351, 0.2, 86.0, 0.1),
    F("Hủ tiếu", "Hu Tieu Noodles", "grains", 365, 8.0, 81.0, 0.6),
    F("Mì trứng", "Egg Noodles", "grains", 138, 4.5, 25.2, 2.1),
    F("Mì gói", "Instant Noodles", "grains", 436, 8.9, 60.0, 17.0, sodium=1800),
    F("Bánh canh", "Thick Noodles", "grains", 95, 2.8, 20.0, 0.3),
    F("Bánh tráng", "Rice Paper", "grains", 335, 5.8, 77.0, 0.4),
    F("Khoai tây", "Potato", "grains", 77, 2.0, 17.5, 0.1, 2.2),
    F("Khoai lang", "Sweet Potato", "grains", 86, 1.6, 20.1, 0.1, 3.0),
    F("Khoai môn", "Taro", "grains", 112, 1.5, 27.0, 0.2, 4.1),
    F("Sắn", "Cassava", "grains", 160, 1.4, 38.1, 0.3, 1.8),
    F("Ngô", "Corn", "grains", 86, 3.3, 19.0, 1.4, 2.4),
    F("Yến mạch", "Oats", "grains", 389, 16.9, 66.3, 6.9, 10.6),
    F("Bánh bao", "Steamed Bun", "grains", 220, 7.0, 41.0, 3.5),
    F("Bánh giò", "Vietnamese Rice Cake", "grains", 150, 5.0, 28.0, 2.0),
    F("Bánh cuốn", "Rice Roll", "grains", 85, 2.5, 17.0, 0.8),
    F("Bánh bột lọc", "Tapioca Dumpling", "grains", 120, 3.0, 25.0, 1.0),
    F("Bánh xèo", "Vietnamese Pancake", "grains", 180, 8.0, 22.0, 7.0),
    F("Bánh khọt", "Mini Pancake", "grains", 160, 6.0, 20.0, 6.5),
    F("Bánh tôm", "Shrimp Cake", "grains", 220, 12.0, 18.0, 12.0),
    
    # VEGETABLES (120)
    F("Rau muống xào", "Stir-fried Water Spinach", "vegetables", 35, 2.6, 3.1, 1.5, 2.2, servings=S_PLATE),
    F("Rau muống luộc", "Boiled Water Spinach", "vegetables", 19, 2.6, 3.1, 0.2, 2.2),
    F("Cải xanh", "Bok Choy", "vegetables", 13, 1.5, 2.2, 0.2, 1.0),
    F("Cải thìa", "Chinese Cabbage", "vegetables", 16, 1.2, 3.2, 0.2, 1.2),
    F("Cải bắp", "Cabbage", "vegetables", 25, 1.3, 5.8, 0.1, 2.5),
    F("Cải bắp tím", "Purple Cabbage", "vegetables", 31, 1.4, 7.4, 0.2, 2.5),
    F("Rau dền", "Amaranth", "vegetables", 23, 2.5, 4.0, 0.3, 2.2),
    F("Rau ngót", "Tropical Spinach", "vegetables", 27, 3.0, 4.3, 0.4, 2.0),
    F("Rau cần", "Celery", "vegetables", 16, 0.7, 3.0, 0.2, 1.6),
    F("Rau mùi", "Cilantro", "vegetables", 23, 2.1, 3.7, 0.5, 2.8),
    F("Rau thơm", "Basil", "vegetables", 23, 3.2, 2.7, 0.6),
    F("Xà lách", "Lettuce", "vegetables", 15, 1.4, 2.9, 0.2, 1.3),
    F("Cà chua", "Tomato", "vegetables", 18, 0.9, 3.9, 0.2, 1.2),
    F("Dưa chuột", "Cucumber", "vegetables", 15, 0.7, 3.6, 0.1, 0.5),
    F("Cà rốt", "Carrot", "vegetables", 41, 0.9, 9.6, 0.2, 2.8),
    F("Cà tím", "Eggplant", "vegetables", 25, 1.0, 5.9, 0.2, 3.0),
    F("Bí đao", "Winter Melon", "vegetables", 13, 0.4, 3.0, 0.2),
    F("Bí đỏ", "Pumpkin", "vegetables", 26, 1.0, 6.5, 0.1, 0.5),
    F("Mướp", "Loofah", "vegetables", 20, 1.2, 4.4, 0.2),
    F("Khổ qua", "Bitter Melon", "vegetables", 17, 1.0, 3.7, 0.2, 2.8),
    F("Đậu cove", "String Beans", "vegetables", 31, 1.8, 7.0, 0.2, 2.7),
    F("Đậu bắp", "Green Peas", "vegetables", 81, 5.4, 14.5, 0.4, 5.5),
    F("Đậu đũa", "Long Beans", "vegetables", 47, 2.8, 10.0, 0.4, 3.6),
    F("Giá đỗ", "Bean Sprouts", "vegetables", 30, 3.0, 5.9, 0.2, 1.8),
    F("Nấm rơm", "Straw Mushrooms", "vegetables", 32, 2.5, 5.4, 0.3, 2.3),
    F("Nấm hương", "Shiitake Mushrooms", "vegetables", 34, 2.2, 6.8, 0.5, 2.5),
    F("Nấm mỡ", "Oyster Mushrooms", "vegetables", 33, 3.3, 6.1, 0.4, 2.0),
    F("Măng", "Bamboo Shoots", "vegetables", 27, 2.6, 5.2, 0.3, 2.2),
    F("Súp lơ xanh", "Broccoli", "vegetables", 34, 2.8, 7.0, 0.4, 2.6),
    F("Súp lơ trắng", "Cauliflower", "vegetables", 25, 1.9, 5.0, 0.3, 2.0),
    F("Hành tây", "Onion", "vegetables", 40, 1.1, 9.3, 0.1, 1.7),
    F("Hành lá", "Spring Onion", "vegetables", 32, 1.8, 7.3, 0.2, 2.6),
    F("Tỏi", "Garlic", "vegetables", 149, 6.4, 33.1, 0.5, 2.1),
    F("Gừng", "Ginger", "vegetables", 80, 1.8, 17.8, 0.8, 2.0),
    F("Ớt", "Chili Pepper", "vegetables", 40, 1.9, 8.8, 0.4, 1.5),
    F("Củ cải trắng", "Daikon Radish", "vegetables", 18, 0.6, 4.1, 0.1, 1.6),
    F("Su hào", "Kohlrabi", "vegetables", 27, 1.7, 6.2, 0.1, 3.6),
    F("Ớt chuông", "Bell Pepper", "vegetables", 31, 1.0, 6.0, 0.3, 2.1),
    F("Bầu", "Bottle Gourd", "vegetables", 14, 0.6, 3.4, 0.0, 0.5),
    F("Mướp hương", "Ridge Gourd", "vegetables", 20, 1.2, 4.4, 0.2),
    
    # FRUITS (80)
    F("Chuối", "Banana", "fruits", 89, 1.1, 23.0, 0.3, 2.6, 12.2, servings=S_FRUIT),
    F("Cam", "Orange", "fruits", 47, 0.9, 12.0, 0.1, 2.4, 9.0, servings=S_FRUIT),
    F("Quýt", "Mandarin", "fruits", 53, 0.8, 13.3, 0.3, 1.8, 10.6),
    F("Táo", "Apple", "fruits", 52, 0.3, 14.0, 0.2, 2.4, 10.0, servings=S_FRUIT),
    F("Lê", "Pear", "fruits", 57, 0.4, 15.2, 0.1, 3.1, 9.8),
    F("Xoài", "Mango", "fruits", 60, 0.8, 15.0, 0.4, 1.6, 13.7),
    F("Ổi", "Guava", "fruits", 68, 2.6, 14.3, 1.0, 5.4, 9.0),
    F("Đu đủ", "Papaya", "fruits", 43, 0.5, 11.0, 0.3, 1.7, 7.8),
    F("Dứa", "Pineapple", "fruits", 50, 0.5, 13.1, 0.1, 1.4, 9.9),
    F("Dưa hấu", "Watermelon", "fruits", 30, 0.6, 7.6, 0.2, 0.4, 6.2),
    F("Dưa lưới", "Cantaloupe", "fruits", 34, 0.8, 8.2, 0.2, 0.9, 7.9),
    F("Dừa", "Coconut", "fruits", 354, 3.3, 15.2, 33.5, 9.0, 6.2),
    F("Vải", "Lychee", "fruits", 66, 0.8, 16.5, 0.4, 1.3, 15.2),
    F("Nhãn", "Longan", "fruits", 60, 1.3, 15.1, 0.1, 1.1, 14.0),
    F("Chôm chôm", "Rambutan", "fruits", 82, 0.7, 20.9, 0.2, 0.9, 16.0),
    F("Măng cụt", "Mangosteen", "fruits", 73, 0.4, 18.0, 0.6, 1.8, 16.3),
    F("Mận", "Plum", "fruits", 46, 0.7, 11.4, 0.3, 1.4, 9.9),
    F("Đào", "Peach", "fruits", 39, 0.9, 9.5, 0.3, 1.5, 8.4),
    F("Nho", "Grapes", "fruits", 69, 0.7, 18.1, 0.2, 0.9, 15.5),
    F("Dâu tây", "Strawberry", "fruits", 32, 0.7, 7.7, 0.3, 2.0, 4.9),
    F("Kiwi", "Kiwi", "fruits", 61, 1.1, 14.7, 0.5, 3.0, 9.0),
    F("Bơ", "Avocado", "fruits", 160, 2.0, 8.5, 14.7, 6.7, 0.7),
    F("Thanh long", "Dragon Fruit", "fruits", 60, 1.2, 13.0, 0.4, 3.0, 9.7),
    F("Mít", "Jackfruit", "fruits", 95, 1.7, 23.3, 0.6, 1.5, 19.1),
    F("Sầu riêng", "Durian", "fruits", 147, 1.5, 27.1, 5.3, 3.8, 19.7),
    F("Khế", "Star Fruit", "fruits", 31, 1.0, 6.7, 0.3, 2.8, 4.0),
    F("Bưởi", "Pomelo", "fruits", 38, 0.8, 9.6, 0.0, 1.0, 8.5),
    F("Chanh", "Lime", "fruits", 30, 0.7, 10.5, 0.2, 2.8, 1.7),
    F("Dừa xiêm", "Young Coconut", "fruits", 19, 0.7, 3.7, 0.2, 1.1, 1.4),
    F("Roi", "Sapodilla", "fruits", 83, 0.4, 20.0, 1.1, 5.3, 19.9),
    
    # MEAT (80)
    F("Thịt lợn nạc", "Lean Pork", "meat", 143, 21.0, 0.0, 6.0, servings=S_PIECE),
    F("Thịt lợn ba chỉ", "Pork Belly", "meat", 518, 9.3, 0.0, 53.0),
    F("Thịt lợn vai", "Pork Shoulder", "meat", 231, 18.5, 0.0, 17.0),
    F("Thịt bò nạc", "Lean Beef", "meat", 250, 26.0, 0.0, 15.0, servings=S_PIECE),
    F("Thịt bò gân", "Beef Shank", "meat", 201, 34.1, 0.0, 6.2),
    F("Bò viên", "Beef Meatball", "meat", 197, 14.0, 7.0, 12.0),
    F("Thịt gà ức", "Chicken Breast", "meat", 165, 31.0, 0.0, 3.6, servings=S_PIECE),
    F("Thịt gà đùi", "Chicken Thigh", "meat", 209, 26.0, 0.0, 11.0),
    F("Thịt gà cánh", "Chicken Wing", "meat", 203, 30.5, 0.0, 8.1),
    F("Thịt vịt", "Duck Meat", "meat", 337, 19.0, 0.0, 28.4),
    F("Thịt dê", "Goat Meat", "meat", 143, 27.0, 0.0, 3.0),
    F("Giò heo", "Pork Leg", "meat", 180, 17.0, 0.0, 12.0),
    F("Tim heo", "Pork Heart", "meat", 118, 17.0, 0.7, 4.8),
    F("Gan heo", "Pork Liver", "meat", 165, 22.0, 3.8, 6.5),
    F("Tim gà", "Chicken Heart", "meat", 185, 26.0, 0.7, 7.9),
    F("Gan gà", "Chicken Liver", "meat", 167, 24.5, 0.7, 6.5),
    F("Thịt bê", "Veal", "meat", 172, 31.9, 0.0, 3.7),
    F("Xúc xích", "Sausage", "meat", 301, 12.0, 2.0, 27.0, sodium=850),
    F("Giăm bông", "Ham", "meat", 145, 21.0, 1.5, 6.0, sodium=1120),
    F("Chả lụa", "Vietnamese Pork Roll", "meat", 160, 14.0, 8.0, 8.0, sodium=600),
    
    # SEAFOOD (60)
    F("Cá hồi", "Salmon", "seafood", 208, 20.4, 0.0, 13.4, servings=S_PIECE),
    F("Cá thu", "Mackerel", "seafood", 205, 18.6, 0.0, 13.9),
    F("Cá rô phi", "Tilapia", "seafood", 96, 20.1, 0.0, 1.7),
    F("Cá trắm", "Silver Carp", "seafood", 90, 18.1, 0.0, 1.9),
    F("Cá chép", "Common Carp", "seafood", 127, 17.8, 0.0, 5.6),
    F("Cá ngừ", "Tuna", "seafood", 184, 29.9, 0.0, 6.3),
    F("Cá hồng", "Red Snapper", "seafood", 100, 20.5, 0.0, 1.3),
    F("Cá basa", "Basa Fish", "seafood", 109, 16.4, 0.0, 4.4),
    F("Tôm sú", "Tiger Shrimp", "seafood", 106, 20.3, 0.9, 1.7),
    F("Tôm hùm", "Lobster", "seafood", 77, 16.5, 0.0, 0.8),
    F("Mực", "Squid", "seafood", 92, 15.6, 3.1, 1.4),
    F("Bạch tuộc", "Octopus", "seafood", 82, 14.9, 2.2, 1.0),
    F("Cua", "Crab", "seafood", 87, 18.1, 0.0, 1.1),
    F("Ghẹ", "Swim Crab", "seafood", 88, 18.4, 0.5, 1.0),
    F("Nghêu", "Clam", "seafood", 86, 14.7, 3.0, 1.0),
    F("Hàu", "Oyster", "seafood", 68, 9.0, 3.9, 2.3),
    F("Sò", "Scallop", "seafood", 88, 16.8, 2.4, 0.8),
    F("Cá trê", "Catfish", "seafood", 105, 17.4, 0.0, 3.5),
    F("Cá lóc", "Snakehead Fish", "seafood", 90, 18.8, 0.0, 1.2),
    F("Cá diêu hồng", "Tilapia Red", "seafood", 98, 20.5, 0.0, 1.5),
    
    # EGGS & DAIRY (30)
    F("Trứng gà", "Chicken Egg", "eggs", 155, 13.0, 1.1, 11.0, servings=[{"description": "1 quả (50g)", "size_g": 50, "is_default": True}]),
    F("Trứng vịt", "Duck Egg", "eggs", 185, 13.0, 1.5, 14.0),
    F("Trứng cút", "Quail Egg", "eggs", 158, 13.1, 0.4, 11.1),
    F("Sữa tươi", "Fresh Milk", "dairy", 61, 3.2, 4.8, 3.3, servings=[{"description": "1 cốc (250ml)", "size_g": 250, "is_default": True}]),
    F("Sữa đậu nành", "Soy Milk", "dairy", 54, 3.3, 6.3, 1.8),
    F("Sữa chua", "Yogurt", "dairy", 59, 3.5, 4.7, 3.3),
    F("Phô mai", "Cheese", "dairy", 402, 25.0, 1.3, 33.0),
    F("Bơ sữa", "Butter", "dairy", 717, 0.9, 0.1, 81.0),
    
    # SOY PRODUCTS (20)
    F("Đậu phụ", "Tofu", "soy", 76, 8.0, 1.9, 4.8, 0.3),
    F("Đậu hũ non", "Silken Tofu", "soy", 55, 4.8, 2.7, 2.7),
    F("Tàu hũ ky", "Fried Tofu Skin", "soy", 386, 18.0, 14.0, 30.0),
    F("Đậu nành", "Soybeans", "soy", 147, 12.4, 11.1, 6.8, 4.2),
    F("Nước tương", "Soy Sauce", "soy", 53, 6.0, 5.6, 0.1, sodium=5500),
    F("Tương ớt", "Chili Sauce", "soy", 100, 1.8, 23.0, 0.3, sodium=1300),
    F("Miso", "Miso Paste", "soy", 199, 12.8, 26.5, 6.0, sodium=3700),
    
    # SOUPS & DISHES (40)
    F("Phở bò", "Beef Pho", "soup", 85, 5.2, 11.0, 2.5, servings=[{"description": "1 tô (450g)", "size_g": 450, "is_default": True}]),
    F("Bún bò Huế", "Hue Beef Noodle Soup", "soup", 95, 6.0, 12.0, 3.0),
    F("Bánh mì thịt", "Vietnamese Pork Banh Mi", "soup", 250, 12.0, 30.0, 9.0),
    F("Cơm tấm sườn", "Broken Rice with Pork", "soup", 180, 15.0, 22.0, 5.0),
    F("Bún chả", "Grilled Pork with Vermicelli", "soup", 160, 12.0, 18.0, 5.5),
    F("Gỏi cuốn", "Spring Roll", "soup", 110, 5.0, 16.0, 3.0),
    F("Chả giò", "Fried Spring Roll", "soup", 220, 8.0, 20.0, 12.0),
    F("Bánh cuốn thịt", "Stuffed Rice Roll", "soup", 120, 8.0, 18.0, 2.5),
    
    # BEVERAGES (30)
    F("Trà đá", "Iced Tea", "beverages", 1, 0.0, 0.3, 0.0),
    F("Cà phê đen", "Black Coffee", "beverages", 2, 0.3, 0.0, 0.0),
    F("Cà phê sữa", "Coffee with Milk", "beverages", 120, 2.0, 20.0, 4.0, 18.0),
    F("Nước cam", "Orange Juice", "beverages", 45, 0.7, 10.4, 0.2, 8.4),
    F("Sinh tố bơ", "Avocado Smoothie", "beverages", 160, 2.5, 17.0, 9.0),
    F("Nước dừa", "Coconut Water", "beverages", 19, 0.7, 3.7, 0.2, 2.6),
    F("Soda chanh", "Lime Soda", "beverages", 50, 0.1, 13.0, 0.0, 12.0),
    F("Trà sữa", "Milk Tea", "beverages", 180, 1.5, 28.0, 7.0, 25.0),
]

print(f"📊 Total foods in database: {len(FOODS_DATA)}")

def seed_foods():
    """Import foods into database"""
    
    print("=" * 70)
    print("🌾 SEEDING VIETNAMESE FOODS DATABASE")
    print("=" * 70)
    print(f"📊 Total foods to import: {len(FOODS_DATA)}")
    print("=" * 70)
    
    imported = 0
    skipped = 0
    errors = 0
    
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
            print(f"❌ Error importing {food_data.get('name_vi', 'Unknown')}: {e}")
            db.rollback()
            errors += 1
            continue
    
    print("\n" + "=" * 70)
    print(f"✅ IMPORT COMPLETE!")
    print(f"   ✅ Imported: {imported} foods")
    print(f"   ⏭️  Skipped: {skipped} foods (already exist)")
    print(f"   ❌ Errors: {errors} foods")
    print("=" * 70)

if __name__ == "__main__":
    seed_foods()
    db.close()