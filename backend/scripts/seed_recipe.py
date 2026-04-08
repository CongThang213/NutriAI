"""
NutriAI - Recipe Seed Generator v1.0
Logic: Seed dữ liệu recipes (không tạo ingredients)
"""

import sys
from pathlib import Path
from decimal import Decimal
from sqlalchemy import or_

# Setup import path
sys.path.append(str(Path(__file__).resolve().parents[1]))

from app.database import SessionLocal
from app.models.recipe import Recipe

db = SessionLocal()

# ==========================================
# HELPER: RECIPE FACTORY
# ==========================================

def R(
    name_vi: str,
    name_en: str,
    category: str,
    cuisine: str,
    calories: int,
    protein: float,
    carbs: float,
    fat: float,
    fiber: float | None = None,
    prep: int = 10,
    cook: int = 15,
    difficulty: str = "easy",
    steps: list | None = None,
    tags: list | None = None,
    desc: str | None = None,
    image_url: str = "https://example.com/default-food.jpg",
):
    return {
        "name_vi": name_vi,
        "name_en": name_en,
        "description": desc or f"Món {name_vi} là lựa chọn lành mạnh, dễ chế biến.",
        "category": category,
        "cuisine_type": cuisine,
        "prep_time_minutes": prep,
        "cook_time_minutes": cook,
        "difficulty_level": difficulty,
        "instructions": "Thực hiện theo các bước bên dưới.",
        "instructions_steps": steps or [],
        "calories_per_serving": calories,
        "protein_per_serving": protein,
        "carbs_per_serving": carbs,
        "fat_per_serving": fat,
        "tags": tags or [],
        "image_url": image_url,
    }

# ==========================================
# RECIPE DATA
# ==========================================

RECIPES_DATA = [

    # Nhóm Ức gà & Gia cầm (Protein sạch)
    
    R(
        "Ức gà áp chảo sốt chanh dây",
        "Pan-seared Chicken with Passion Fruit Sauce",
        category="Healthy",
        cuisine="fusion",
        calories=345,
        protein=42,
        carbs=12,
        fat=9,
        fiber=2,
        prep=15,
        cook=15,
        steps=[
            {"step": 1, "text": "Ức gà ướp chút muối, tiêu và áp chảo chín vàng hai mặt."},
            {"step": 2, "text": "Nước cốt chanh dây lọc bỏ hạt, đun sôi nhẹ với chút mật ong để tạo độ sệt."},
            {"step": 3, "text": "Rưới sốt lên gà và thưởng thức cùng măng tây hoặc bông cải xanh."},
        ],
        tags=["high-protein", "vitamin-c", "low-fat"],
        desc="Vị chua thanh từ chanh dây giúp ức gà bớt khô và cung cấp Vitamin C dồi dào."
    ),

    R(
        "Salad gà xé phay (Eat Clean)",
        "Vietnamese Shredded Chicken Salad",
        category="Healthy",
        cuisine="vietnamese",
        calories=280,
        protein=35,
        carbs=15,
        fat=6,
        fiber=4,
        prep=20,
        cook=15,
        steps=[
            {"step": 1, "text": "Luộc chín ức gà với gừng, sau đó để nguội và xé sợi."},
            {"step": 2, "text": "Hành tây, cà rốt thái sợi; rau răm rửa sạch."},
            {"step": 3, "text": "Pha nước mắm gồm: mắm, cốt chanh, ớt và đường ăn kiêng (hoặc mật ong)."},
            {"step": 4, "text": "Trộn đều gà, rau củ với nước mắm cho thấm gia vị."},
        ],
        tags=["traditional", "clean-eating", "low-calorie"],
        desc="Món truyền thống Việt Nam biến tấu bằng cách dùng đường ăn kiêng hoặc mật ong, giữ trọn hương vị mà vẫn lành mạnh."
    ),
    
    R(
        "Ức gà nướng hương thảo",
        "Rosemary Roasted Chicken Breast",
        category="Healthy",
        cuisine="western",
        calories=310,
        protein=44,
        carbs=2,
        fat=10,
        fiber=1,
        prep=10,
        cook=20,
        steps=[
            {"step": 1, "text": "Ướp ức gà với lá hương thảo băm nhỏ, tiêu đen và một chút dầu olive."},
            {"step": 2, "text": "Để gà thấm gia vị trong khoảng 15 phút."},
            {"step": 3, "text": "Nướng trong lò hoặc nồi chiên không dầu ở 180°C trong 15-20 phút cho đến khi vàng đều."},
        ],
        tags=["high-protein", "aromatic", "keto-friendly"],
        desc="Sử dụng hương thảo và tiêu tạo mùi thơm quý tộc, tinh tế mà không cần dùng đến các loại sốt béo."
    ),

    R(
        "Gà cuộn măng tây",
        "Asparagus Stuffed Chicken Rolls",
        category="Balanced",
        cuisine="global",
        calories=335,
        protein=40,
        carbs=8,
        fat=12,
        fiber=4,
        prep=20,
        cook=15,
        steps=[
            {"step": 1, "text": "Ức gà lạng mỏng, dùng búa thực phẩm dần nhẹ để miếng thịt mềm và rộng ra."},
            {"step": 2, "text": "Đặt 2-3 ngọn măng tây vào giữa miếng gà rồi cuộn tròn lại, cố định bằng tăm."},
            {"step": 3, "text": "Áp chảo hoặc nướng cho đến khi gà chín vàng và măng tây vừa chín tới."},
        ],
        tags=["high-fiber", "elegant", "low-carb"],
        desc="Sự kết hợp hoàn hảo giữa đạm chất lượng cao và chất xơ cao cấp từ măng tây giòn ngọt."
    ),
    
    R(
        "Ức gà bọc giấy bạc hấp nấm",
        "Foil-Wrapped Steamed Chicken with Mushrooms",
        category="Healthy",
        cuisine="asian",
        calories=290,
        protein=42,
        carbs=6,
        fat=5,
        fiber=3,
        prep=15,
        cook=20,
        steps=[
            {"step": 1, "text": "Thái ức gà miếng vừa ăn, ướp với hành, gừng và một chút nước tương."},
            {"step": 2, "text": "Sơ chế nấm kim châm hoặc nấm đùi gà, trải đều lên giấy bạc cùng với gà."},
            {"step": 3, "text": "Gói kín giấy bạc và hấp cách thủy trong khoảng 15-20 phút."},
        ],
        tags=["oil-free", "low-calorie", "steamed"],
        desc="Phương pháp hấp giấy bạc giúp giữ trọn vẹn nước ngọt tự nhiên của gà và nấm mà không cần dùng dầu mỡ."
    ),

    R(
        "Viên ức gà nướng rau củ",
        "Chicken Veggie Balls",
        category="Balanced",
        cuisine="global",
        calories=320,
        protein=38,
        carbs=14,
        fat=8,
        fiber=5,
        prep=25,
        cook=15,
        difficulty="medium",
        steps=[
            {"step": 1, "text": "Xay nhỏ ức gà; bông cải xanh và cà rốt băm nhuyễn (hoặc xay sơ)."},
            {"step": 2, "text": "Trộn gà, rau củ, tiêu và một ít bột bắp để tạo độ kết dính."},
            {"step": 3, "text": "Viên thành từng viên tròn nhỏ và nướng ở 190°C trong 15 phút bằng nồi chiên không dầu."},
        ],
        tags=["high-fiber", "hidden-veggies", "kids-friendly"],
        desc="Ức gà xay trộn cùng bông cải và cà rốt băm nhỏ, giúp đổi vị và tăng lượng chất xơ 'ẩn' hiệu quả."
    ),
    
    R(
        "Cà ri gà Eat Clean (Sữa hạt)",
        "Eat Clean Chicken Curry with Nut Milk",
        category="Balanced",
        cuisine="asian",
        calories=380,
        protein=38,
        carbs=32,
        fat=12,
        fiber=6,
        prep=20,
        cook=25,
        difficulty="medium",
        steps=[
            {"step": 1, "text": "Cắt ức gà và khoai lang thành miếng vuông vừa ăn."},
            {"step": 2, "text": "Xào thơm bột cà ri với hành tím, sau đó cho gà vào săn lại."},
            {"step": 3, "text": "Cho khoai lang và nước vào hầm đến khi khoai mềm."},
            {"step": 4, "text": "Thêm sữa hạnh nhân (hoặc cốt dừa loãng) vào đun sôi nhẹ rồi tắt bếp."},
        ],
        tags=["slow-carb", "low-saturated-fat", "comfort-food"],
        desc="Sử dụng khoai lang thay khoai tây và sữa hạnh nhân thay nước cốt dừa đặc để giảm chất béo bão hòa."
    ),

    R(
        "Ức gà xào hạt điều & Ớt chuông",
        "Chicken Stir-fry with Cashews and Bell Peppers",
        category="Healthy",
        cuisine="asian",
        calories=365,
        protein=40,
        carbs=15,
        fat=16,
        fiber=4,
        prep=15,
        cook=10,
        steps=[
            {"step": 1, "text": "Thái ức gà và ớt chuông thành miếng vừa ăn."},
            {"step": 2, "text": "Xào gà với một ít dầu olive cho đến khi chín tái."},
            {"step": 3, "text": "Thêm ớt chuông vào xào nhanh tay trên lửa lớn để giữ độ giòn."},
            {"step": 4, "text": "Cho hạt điều vào cuối cùng, nêm nước tương vừa vị rồi tắt bếp."},
        ],
        tags=["healthy-fats", "antioxidant", "high-protein"],
        desc="Tận dụng chất béo tốt từ hạt điều và vitamin từ ớt chuông đa sắc để bổ sung chất chống oxy hóa."
    ),
    
    R(
        "Ức gà sốt bơ tỏi",
        "Garlic Butter Chicken Breast",
        category="Keto",
        cuisine="western",
        calories=340,
        protein=42,
        carbs=3,
        fat=16,
        fiber=0.5,
        prep=10,
        cook=12,
        steps=[
            {"step": 1, "text": "Ức gà cắt miếng vừa ăn hoặc để nguyên miếng, thấm khô và rắc chút muối tiêu."},
            {"step": 2, "text": "Cho một ít bơ lạt vào chảo nóng, đợi bơ tan thì cho gà vào áp chảo vàng đều."},
            {"step": 3, "text": "Khi gà gần chín, cho thật nhiều tỏi băm vào phi thơm cùng bơ cho đến khi tỏi ngả vàng."},
            {"step": 4, "text": "Rưới phần bơ tỏi lên miếng gà và trang trí bằng ngò tây băm nhỏ."},
        ],
        tags=["low-carb", "high-fat", "garlic-rich"],
        desc="Sử dụng bơ lạt và tỏi băm áp chảo tạo mùi thơm nồng nàn, phù hợp cho chế độ Low-carb vì không dùng bột năng."
    ),

    R(
        "Ức gà áp chảo sốt Pesto",
        "Pan-seared Chicken with Pesto Sauce",
        category="Healthy",
        cuisine="italian",
        calories=390,
        protein=40,
        carbs=5,
        fat=22,
        fiber=2,
        prep=15,
        cook=12,
        steps=[
            {"step": 1, "text": "Áp chảo ức gà với một chút dầu olive cho đến khi chín vàng và mọng nước."},
            {"step": 2, "text": "Xay nhuyễn lá húng tây (basil), hạt điều, tỏi, phô mai parmesan và dầu olive để làm sốt Pesto."},
            {"step": 3, "text": "Phết một lớp sốt Pesto lên mặt miếng gà ngay khi vừa tắt bếp."},
        ],
        tags=["healthy-fats", "mediterranean", "high-protein"],
        desc="Sốt Pesto thủ công cung cấp chất béo tốt từ hạt và dầu olive, mang lại hương vị tinh tế cho ức gà."
    ),
    
    R(
        "Ức gà nướng mắc khén, hạt dỗi",
        "Northwestern Vietnamese Spiced Chicken",
        category="Healthy",
        cuisine="vietnamese",
        calories=295,
        protein=45,
        carbs=1,
        fat=8,
        fiber=1,
        prep=15,
        cook=20,
        steps=[
            {"step": 1, "text": "Rang thơm mắc khén và hạt dỗi, sau đó giã nhỏ."},
            {"step": 2, "text": "Khứa nhẹ trên mặt ức gà, xoa đều bột gia vị rừng cùng một chút muối và hành băm."},
            {"step": 3, "text": "Nướng trên than hoa hoặc nồi chiên không dầu ở 185°C cho đến khi dậy mùi thơm và lớp da ngoài hơi se lại."},
        ],
        tags=["ethnic-flavors", "zero-calorie-spices", "high-protein"],
        desc="Tận dụng thảo mộc rừng Tây Bắc giúp gà có hương vị hoang dã, lạ miệng và hoàn toàn không thêm calo từ gia vị sốt."
    ),

    R(
        "Thuyền ức gà nướng cà chua & Phô mai",
        "Hasselback Chicken with Tomato and Mozzarella",
        category="Balanced",
        cuisine="mediterranean",
        calories=410,
        protein=48,
        carbs=5,
        fat=18,
        fiber=1,
        prep=15,
        cook=22,
        difficulty="medium",
        steps=[
            {"step": 1, "text": "Ức gà xẻ các rãnh ngang (không đứt rời) tạo hình như chiếc thuyền."},
            {"step": 2, "text": "Kẹp xen kẽ lát cà chua tươi và một ít phô mai Mozzarella vào các rãnh gà."},
            {"step": 3, "text": "Rắc thêm một ít lá thơm (origano) rồi đem nướng ở 200°C cho đến khi phô mai tan chảy và gà chín vàng."},
        ],
        tags=["high-calcium", "hasselback-style", "cheesy-healthy"],
        desc="Món ăn giàu đạm và canxi với cách tạo hình bắt mắt, giữ được độ ẩm bên trong thịt nhờ cà chua tiết nước khi nướng."
    ),
    
    R(
        "Ức gà xào bông cải xanh & Nấm hương",
        "Chicken Stir-fry with Broccoli and Shiitake",
        category="Healthy",
        cuisine="asian",
        calories=310,
        protein=42,
        carbs=12,
        fat=7,
        fiber=6,
        prep=15,
        cook=10,
        steps=[
            {"step": 1, "text": "Thái ức gà miếng vừa ăn, nấm hương ngâm nở và thái lát."},
            {"step": 2, "text": "Chần sơ bông cải xanh với nước sôi để giữ màu xanh và độ giòn."},
            {"step": 3, "text": "Xào gà với tỏi băm, sau đó cho nấm và bông cải vào đảo nhanh tay trên lửa lớn."},
            {"step": 4, "text": "Nêm một chút nước tương và tiêu đen để dậy vị Umami."},
        ],
        tags=["gym-food", "high-fiber", "umami-flavor"],
        desc="Món xào tiêu chuẩn cho dân tập gym. Nấm hương tăng vị Umami tự nhiên, giúp giảm nhu cầu dùng các loại gia vị công nghiệp."
    ),

    R(
        "Gà cuộn rong biển (Kimbap Low-carb)",
        "Low-carb Chicken Seaweed Rolls",
        category="Keto",
        cuisine="korean-fusion",
        calories=285,
        protein=38,
        carbs=9,
        fat=10,
        fiber=3,
        prep=25,
        cook=10,
        steps=[
            {"step": 1, "text": "Ức gà băm nhỏ, xào chín tới với chút tiêu và gia vị."},
            {"step": 2, "text": "Dưa chuột và cà rốt thái sợi dài."},
            {"step": 3, "text": "Trải lá rong biển, dàn đều một lớp gà băm lên trên thay cho cơm, sau đó đặt rau củ vào giữa."},
            {"step": 4, "text": "Cuộn chặt tay và cắt thành từng khoanh vừa ăn, dùng kèm nước tương Tamari."},
        ],
        tags=["no-rice", "low-carb", "clean-snack"],
        desc="Sử dụng ức gà băm làm nhân thay cơm, cuộn cùng rau củ giòn ngọt. Một lựa chọn thay thế Kimbap truyền thống cực kỳ lành mạnh."
    ),
    
    R(
        "Phở gà 'không bánh' (Bí ngòi)",
        "Zucchini Noodle Chicken Soup",
        category="Keto",
        cuisine="vietnamese-fusion",
        calories=250,
        protein=35,
        carbs=8,
        fat=7,
        fiber=3,
        prep=20,
        cook=40,
        steps=[
            {"step": 1, "text": "Nấu nước dùng từ xương gà, hành tây nướng, gừng, hoa hồi và quế cho thơm."},
            {"step": 2, "text": "Bí ngòi dùng dụng cụ bào thành sợi dài như bánh phở."},
            {"step": 3, "text": "Ức gà luộc chín thái lát mỏng hoặc xé phay."},
            {"step": 4, "text": "Xếp bí ngòi vào bát, đặt gà lên trên rồi chan nước dùng nóng hổi để bí vừa chín tái."},
        ],
        tags=["grain-free", "low-carb", "detox"],
        desc="Sử dụng bí ngòi bào sợi thay cho bánh phở truyền thống. Nước dùng thanh đạm giúp giảm tối đa calo nhưng vẫn giữ trọn hương vị phở."
    ),

    R(
        "Ức gà kho gừng & Nghệ tươi",
        "Ginger and Turmeric Chicken Stew",
        category="Healthy",
        cuisine="vietnamese",
        calories=320,
        protein=44,
        carbs=4,
        fat=9,
        fiber=1,
        prep=15,
        cook=20,
        steps=[
            {"step": 1, "text": "Ức gà thái miếng vuông, ướp với nghệ băm (hoặc bột nghệ), gừng thái sợi và chút nước mắm."},
            {"step": 2, "text": "Phi thơm hành tím với ít dầu, cho gà vào đảo săn lại."},
            {"step": 3, "text": "Thêm một chút nước lọc, kho lửa nhỏ cho đến khi nước sệt lại và gà thấm đều màu vàng của nghệ."},
        ],
        tags=["anti-inflammatory", "digestive-health", "traditional"],
        desc="Sử dụng nghệ tươi giúp kháng viêm và gừng làm ấm cơ thể, hỗ trợ tiêu hóa đạm hiệu quả hơn."
    ),
    
    R(
        "Salad ức gà nướng & Quả bơ",
        "Roasted Chicken & Avocado Salad",
        category="Healthy",
        cuisine="global",
        calories=385,
        protein=36,
        carbs=12,
        fat=22,
        fiber=9,
        prep=15,
        cook=10,
        steps=[
            {"step": 1, "text": "Ức gà áp chảo hoặc nướng chín, thái lát mỏng."},
            {"step": 2, "text": "Bơ sáp thái miếng vừa ăn, rau xà lách và cà chua bi rửa sạch."},
            {"step": 3, "text": "Pha sốt: Giấm táo, dầu olive, một chút mật ong và muối tiêu."},
            {"step": 4, "text": "Cho tất cả nguyên liệu vào tô lớn, rưới sốt và trộn nhẹ tay."},
        ],
        tags=["high-fiber", "healthy-fats", "fat-burning"],
        desc="Sự kết hợp hoàn hảo giữa đạm sạch và chất béo tốt từ quả bơ. Giấm táo trong sốt giúp hỗ trợ quá trình đốt mỡ."
    ),

    R(
        "Ức gà sốt Teriyaki mật ong",
        "Honey Teriyaki Chicken Breast",
        category="Balanced",
        cuisine="japanese",
        calories=350,
        protein=42,
        carbs=18,
        fat=7,
        fiber=1,
        prep=10,
        cook=15,
        steps=[
            {"step": 1, "text": "Thái ức gà thành miếng vuông nhỏ, áp chảo cho đến khi săn lại."},
            {"step": 2, "text": "Hòa hỗn hợp: Nước tương, gừng băm, và mật ong thay cho đường."},
            {"step": 3, "text": "Đổ hỗn hợp sốt vào chảo gà, đun nhỏ lửa cho đến khi sốt sệt lại và bao quanh miếng gà."},
            {"step": 4, "text": "Rắc thêm vừng (mè) trắng rang để tăng thêm hương vị."},
        ],
        tags=["refined-sugar-free", "high-protein", "meal-prep"],
        desc="Thay thế đường tinh luyện bằng mật ong tự nhiên. Sốt được đun đặc lại tạo màu nâu bóng đẹp mắt và vị ngọt thanh nhẹ."
    ),
    
    R(
        "Gà áp chảo sốt sữa chua Hy Lạp & Thì là",
        "Pan-seared Chicken with Greek Yogurt & Dill Sauce",
        category="Healthy",
        cuisine="mediterranean",
        calories=320,
        protein=44,
        carbs=7,
        fat=10,
        fiber=1,
        prep=15,
        cook=12,
        steps=[
            {"step": 1, "text": "Ức gà áp chảo chín vàng hai mặt với một ít muối và tiêu."},
            {"step": 2, "text": "Trộn sữa chua Hy Lạp không đường với thì là băm nhỏ, tỏi nghiền và một chút cốt chanh."},
            {"step": 3, "text": "Để gà hơi nguội bớt rồi phết sốt sữa chua lên trên (tránh nhiệt độ quá cao làm tách lớp sữa chua)."},
        ],
        tags=["probiotics", "high-protein", "refreshing"],
        desc="Sốt từ Greek Yogurt không chỉ giúp ức gà mềm mọng mà còn bổ sung lợi khuẩn tốt cho hệ tiêu hóa."
    ),

    R(
        "Ức gà hầm táo đỏ & Kỷ tử",
        "Goji Berry & Red Date Chicken Stew",
        category="Healthy",
        cuisine="asian",
        calories=315,
        protein=42,
        carbs=22,
        fat=6,
        fiber=5,
        prep=10,
        cook=35,
        steps=[
            {"step": 1, "text": "Ức gà thái miếng to, táo đỏ ngâm nước cho mềm."},
            {"step": 2, "text": "Cho gà, táo đỏ, kỷ tử và vài lát gừng vào nồi nước dùng gà hoặc nước lọc."},
            {"step": 3, "text": "Hầm lửa nhỏ trong 30-40 phút cho đến khi gà mềm và nước dùng có vị ngọt thanh tự nhiên từ táo đỏ."},
        ],
        tags=["recovery", "traditional-medicine", "low-fat"],
        desc="Món hầm dưỡng sinh giúp bổ máu và phục hồi thể lực nhanh chóng sau những buổi tập luyện cường độ cao."
    ),
    
    # Nhóm Hải sản (Giàu Omega-3 & Ít béo)
    
    R(
        "Cá hồi áp chảo sốt măng tây",
        "Pan-seared Salmon with Asparagus Sauce",
        category="Healthy",
        cuisine="western",
        calories=420,
        protein=34,
        carbs=10,
        fat=28,
        fiber=4,
        prep=15,
        cook=12,
        steps=[
            {"step": 1, "text": "Cá hồi thấm khô, ướp chút muối tiêu và áp chảo mặt da cho giòn."},
            {"step": 2, "text": "Măng tây lấy phần non, xay nhuyễn một ít để làm sốt cùng sữa hạt, phần còn lại để nguyên cây."},
            {"step": 3, "text": "Xào măng tây nguyên cây với tỏi, sau đó rưới sốt măng tây lên cá hồi khi trình bày."},
        ],
        tags=["omega-3", "high-protein", "premium"],
        desc="Cung cấp chất béo tốt (Omega-3) từ cá hồi và chất xơ cao cấp từ măng tây, giúp hỗ trợ tim mạch và làn da."
    ),

    R(
        "Tôm hấp nước dừa",
        "Steamed Shrimp in Coconut Water",
        category="Healthy",
        cuisine="vietnamese",
        calories=210,
        protein=32,
        carbs=5,
        fat=4,
        fiber=0,
        prep=10,
        cook=8,
        steps=[
            {"step": 1, "text": "Tôm rửa sạch, cắt bớt râu và chỉ lưng."},
            {"step": 2, "text": "Dùng nước dừa tươi đun sôi cùng vài lát gừng và hành tím."},
            {"step": 3, "text": "Cho tôm vào hấp cách thủy hoặc luộc nhanh trong nước dừa cho đến khi tôm chuyển màu đỏ cam rực rỡ."},
        ],
        tags=["low-calorie", "natural-sweetness", "quick-meal"],
        desc="Tận dụng độ ngọt tự nhiên từ nước dừa tươi thay cho đường, giữ được vị thanh khiết và độ giòn của tôm."
    ),
    
    R(
        "Mực hấp gừng",
        "Steamed Squid with Ginger",
        category="Healthy",
        cuisine="vietnamese",
        calories=180,
        protein=32,
        carbs=3,
        fat=2,
        fiber=0,
        prep=10,
        cook=10,
        steps=[
            {"step": 1, "text": "Mực làm sạch, khứa vảy rồng hoặc cắt khoanh vừa ăn."},
            {"step": 2, "text": "Gừng thái sợi, hành lá cắt khúc, ớt sừng thái lát."},
            {"step": 3, "text": "Xếp mực vào đĩa, rắc gừng hành lên trên và hấp cách thủy trong 8-10 phút đến khi mực vừa chín tới, giòn ngọt."},
        ],
        tags=["low-calorie", "high-protein", "clean-eating"],
        desc="Món đạm sạch tuyệt đối với hàm lượng calo rất thấp, gừng giúp khử mùi tanh và hỗ trợ tiêu hóa tốt."
    ),

    R(
        "Cá thu nướng giấy bạc",
        "Mackerel Baked in Foil",
        category="Balanced",
        cuisine="asian",
        calories=350,
        protein=38,
        carbs=2,
        fat=18,
        fiber=1,
        prep=15,
        cook=25,
        steps=[
            {"step": 1, "text": "Cá thu rửa sạch bằng nước muối loãng, thấm khô."},
            {"step": 2, "text": "Ướp cá với hành băm, sả, chút muối và tiêu đen."},
            {"step": 3, "text": "Gói kín cá vào giấy bạc, nướng trong lò hoặc nồi chiên không dầu ở 190°C trong 20-25 phút."},
        ],
        tags=["omega-3", "brain-health", "savory"],
        desc="Giàu Omega-3 giúp hỗ trợ trí não và tim mạch. Kỹ thuật nướng giấy bạc giúp cá không bị khô, giữ trọn vẹn nước ngọt và gia vị thấm sâu."
    ),
    
    R(
        "Cá hồi sốt bơ chanh",
        "Lemon Butter Salmon",
        category="Balanced",
        cuisine="western",
        calories=450,
        protein=32,
        carbs=4,
        fat=32,
        fiber=1,
        prep=10,
        cook=12,
        steps=[
            {"step": 1, "text": "Áp chảo cá hồi với một ít dầu olive cho đến khi chín vừa tới."},
            {"step": 2, "text": "Đun chảy bơ lạt trong chảo nhỏ, thêm nước cốt chanh và vỏ chanh bào."},
            {"step": 3, "text": "Rưới sốt bơ chanh lên cá và trang trí bằng vài lát chanh tươi cùng ngò tây."},
        ],
        tags=["high-fat", "omega-3", "citrus-flavor"],
        desc="Sử dụng bơ lạt tạo độ ngậy hòa quyện cùng nước cốt chanh thanh tao, giúp khử mùi tanh và tôn vị cá hồi."
    ),

    R(
        "Tôm xào bông cải trắng & Sốt mè rang",
        "Shrimp and Cauliflower with Roasted Sesame Sauce",
        category="Healthy",
        cuisine="asian-fusion",
        calories=280,
        protein=30,
        carbs=12,
        fat=14,
        fiber=4,
        prep=15,
        cook=10,
        steps=[
            {"step": 1, "text": "Tôm bóc vỏ, bông cải trắng cắt miếng nhỏ và chần sơ qua nước sôi."},
            {"step": 2, "text": "Xào tôm với tỏi cho đến khi săn lại, sau đó cho bông cải vào đảo chung."},
            {"step": 3, "text": "Tắt bếp, cho sốt mè rang vào trộn đều để sốt bao quanh tôm và rau củ."},
        ],
        tags=["creamy-flavor", "high-fiber", "quick-dinner"],
        desc="Sự kết hợp độc đáo giữa tôm giòn ngọt và vị bùi béo đặc trưng của sốt mè rang trên nền bông cải trắng thanh đạm."
    ),
    
    R(
        "Cá chẽm hấp Hong Kong",
        "Hong Kong Style Steamed Sea Bass",
        category="Healthy",
        cuisine="chinese",
        calories=290,
        protein=42,
        carbs=5,
        fat=10,
        fiber=1,
        prep=15,
        cook=20,
        difficulty="medium",
        steps=[
            {"step": 1, "text": "Cá làm sạch, khứa nhẹ thân và ướp gừng, hành tím để khử tanh."},
            {"step": 2, "text": "Hấp cá cách thủy trong khoảng 15 phút."},
            {"step": 3, "text": "Pha hỗn hợp nước tương Tamari, một chút nước dùng gà và dầu mè."},
            {"step": 4, "text": "Rưới nước sốt lên cá, thêm hành lá thái sợi rồi hấp thêm 2 phút nữa."},
        ],
        tags=["high-protein", "low-fat", "steamed"],
        desc="Sử dụng nước tương Tamari và dầu mè giúp giữ vị thanh đạm, tôn vinh độ ngọt tự nhiên của thịt cá chẽm tươi."
    ),

    R(
        "Salad rong biển & Cá ngừ đại dương",
        "Seameed Salad with Seared Tuna",
        category="Keto",
        cuisine="japanese-fusion",
        calories=320,
        protein=45,
        carbs=6,
        fat=12,
        fiber=4,
        prep=20,
        cook=5,
        steps=[
            {"step": 1, "text": "Cá ngừ đại dương tẩm tiêu đen, áp chảo nhanh mỗi mặt 30-45 giây để đạt độ Medium Rare."},
            {"step": 2, "text": "Thái cá thành từng lát mỏng đều nhau."},
            {"step": 3, "text": "Trộn rong biển tươi cùng dưa chuột và sốt giấm táo dầu olive."},
            {"step": 4, "text": "Xếp cá lên trên nền salad rong biển và thưởng thức."},
        ],
        tags=["superfood", "omega-3", "low-carb"],
        desc="Cá ngừ áp chảo sơ giữ được độ mềm ngọt, kết hợp với rong biển giàu khoáng chất và giấm táo hỗ trợ tiêu hóa."
    ),
    
    R(
        "Mực xào cần tỏi & Ớt chuông",
        "Stir-fry Squid with Celery and Bell Peppers",
        category="Healthy",
        cuisine="vietnamese",
        calories=240,
        protein=30,
        carbs=12,
        fat=6,
        fiber=4,
        prep=15,
        cook=8,
        steps=[
            {"step": 1, "text": "Mực làm sạch, khứa caro và thái miếng vừa ăn."},
            {"step": 2, "text": "Cần tây cắt khúc, tỏi tây thái chéo, ớt chuông thái miếng vuông."},
            {"step": 3, "text": "Phi thơm tỏi, cho mực vào xào lửa lớn cho săn rồi trút ra để riêng."},
            {"step": 4, "text": "Xào rau củ vừa chín tới, cho mực vào lại đảo nhanh tay và nêm tiêu đen."},
        ],
        tags=["high-vitamin-c", "low-calorie", "quick-stir-fry"],
        desc="Món ăn giàu Vitamin C và chất xơ từ rau củ, mực được xào nhanh tay để giữ độ giòn ngọt tự nhiên."
    ),

    R(
        "Cá tuyết nướng tỏi ớt",
        "Air-fried Garlic Chili Cod",
        category="Healthy",
        cuisine="global",
        calories=210,
        protein=35,
        carbs=2,
        fat=7,
        fiber=1,
        prep=10,
        cook=15,
        steps=[
            {"step": 1, "text": "Cá phi lê thấm khô nước, xoa đều một lớp dầu olive mỏng."},
            {"step": 2, "text": "Ướp cá với bột tỏi, ớt bột (paprika) và tiêu đen nghiền."},
            {"step": 3, "text": "Cho vào nồi chiên không dầu nướng ở 180°C trong 12-15 phút đến khi bề mặt cá hơi vàng giòn nhưng bên trong vẫn mọng nước."},
        ],
        tags=["air-fryer", "low-carb", "lean-protein"],
        desc="Sử dụng nồi chiên không dầu giúp giảm chất béo. Gia vị bột tỏi và tiêu đen tôn lên vị ngọt thanh của cá trắng phi lê."
    ),
    
    R(
        "Tôm cuộn mướp đắng hấp",
        "Steamed Bitter Melon with Shrimp Filling",
        category="Healthy",
        cuisine="vietnamese",
        calories=190,
        protein=28,
        carbs=9,
        fat=4,
        fiber=4,
        prep=20,
        cook=15,
        steps=[
            {"step": 1, "text": "Mướp đắng bỏ ruột, cắt khoanh tròn khoảng 2cm."},
            {"step": 2, "text": "Tôm băm nhuyễn, trộn với hành tím băm và một chút tiêu đen."},
            {"step": 3, "text": "Nhồi nhân tôm vào giữa khoanh mướp đắng, ép nhẹ để nhân bám chặt."},
            {"step": 4, "text": "Hấp cách thủy trong 12-15 phút đến khi mướp đắng vừa chín mềm nhưng vẫn giữ màu xanh."},
        ],
        tags=["blood-sugar-control", "detox", "low-calorie"],
        desc="Món ăn giúp thanh nhiệt cơ thể và ổn định đường huyết nhờ dược tính của mướp đắng kết hợp đạm sạch từ tôm."
    ),

    R(
        "Súp hải sản thảo mộc",
        "Seafood Clear Soup with Herbs",
        category="Balanced",
        cuisine="asian",
        calories=230,
        protein=35,
        carbs=12,
        fat=5,
        fiber=3,
        prep=15,
        cook=30,
        steps=[
            {"step": 1, "text": "Nấu nước dùng từ xương cá hoặc tôm, thêm thảo quả và gừng nướng để tạo mùi thơm sâu."},
            {"step": 2, "text": "Nấm hương và nấm linh chi rửa sạch, tôm và mực thái miếng vừa ăn."},
            {"step": 3, "text": "Cho các loại nấm vào đun sôi trước, sau đó cho hải sản vào nấu chín tới."},
            {"step": 4, "text": "Trình bày ra bát, thêm hành ngò và tiêu trắng để giữ vị thanh nhẹ."},
        ],
        tags=["immune-support", "warm-soup", "low-fat"],
        desc="Nước dùng thanh đạm hầm cùng thảo quả và gừng, kết hợp cùng các loại nấm và hải sản giúp hồi phục thể lực và làm ấm cơ thể."
    ),
    
    R(
        "Cá hồi viên nướng",
        "Roasted Salmon Patties",
        category="Balanced",
        cuisine="western",
        calories=380,
        protein=32,
        carbs=6,
        fat=24,
        fiber=1,
        prep=20,
        cook=15,
        steps=[
            {"step": 1, "text": "Cá hồi băm nhỏ hoặc xay sơ, trộn cùng thì là băm, hành tây nghiền và một quả trứng gà."},
            {"step": 2, "text": "Nêm một chút muối và tiêu đen, sau đó viên thành từng miếng dẹt tròn."},
            {"step": 3, "text": "Nướng trong nồi chiên không dầu ở 180°C trong 10-12 phút cho đến khi vàng đều hai mặt."},
        ],
        tags=["omega-3", "high-protein", "meal-prep-friendly"],
        desc="Cá hồi băm trộn với thì là và trứng giúp tạo độ kết dính tự nhiên, cung cấp nguồn đạm và chất béo tốt dồi dào."
    ),

    R(
        "Hàu nướng mỡ hành (Eat Clean)",
        "Healthy Grilled Oysters with Scallion Oil",
        category="Healthy",
        cuisine="vietnamese-fusion",
        calories=220,
        protein=18,
        carbs=8,
        fat=14,
        fiber=1,
        prep=15,
        cook=10,
        steps=[
            {"step": 1, "text": "Hàu sữa làm sạch vỏ, tách một mặt vỏ."},
            {"step": 2, "text": "Sử dụng dầu olive phi thơm hành lá thái nhỏ, có thể thêm một chút lạc rang giã dập."},
            {"step": 3, "text": "Rưới một ít hỗn hợp mỡ hành olive lên từng con hàu."},
            {"step": 4, "text": "Nướng trong lò hoặc nồi chiên không dầu ở 200°C trong 5-7 phút cho đến khi hàu chín tới."},
        ],
        tags=["high-zinc", "healthy-fats", "superfood"],
        desc="Phiên bản ít dầu sử dụng dầu olive thay cho mỡ động vật. Hàu là nguồn cung cấp kẽm cực cao, rất tốt cho hệ miễn dịch và nội tiết."
    ),
    
    R(
        "Cá cam nướng muối ớt xanh",
        "Grilled Amberjack with Green Chili Salt",
        category="Balanced",
        cuisine="vietnamese",
        calories=360,
        protein=40,
        carbs=3,
        fat=20,
        fiber=1,
        prep=15,
        cook=25,
        steps=[
            {"step": 1, "text": "Cá cam làm sạch, khứa sâu trên thân cá để thấm gia vị."},
            {"step": 2, "text": "Xay nhuyễn ớt xiêm xanh, muối hột, nước cốt chanh và một ít lá chanh."},
            {"step": 3, "text": "Xoa đều hỗn hợp muối ớt lên cá và ướp trong 20 phút."},
            {"step": 4, "text": "Nướng cá trên than hoa hoặc nồi chiên không dầu ở 185°C cho đến khi lớp da ngoài vàng giòn, thịt cá bên trong chín đều."},
        ],
        tags=["metabolism-boost", "high-protein", "spicy"],
        desc="Vị cay nồng từ ớt xiêm xanh không chỉ kích thích vị giác mà còn hỗ trợ trao đổi chất. Cá cam thịt chắc, giàu béo tốt (Omega-3)."
    ),

    R(
        "Bạch tuộc nướng sa tế mật ong",
        "Honey Satay Grilled Octopus",
        category="Healthy",
        cuisine="asian-fusion",
        calories=270,
        protein=35,
        carbs=15,
        fat=8,
        fiber=1,
        prep=20,
        cook=12,
        steps=[
            {"step": 1, "text": "Bạch tuộc làm sạch bằng gừng và rượu để khử mùi tanh, để nguyên con hoặc cắt miếng lớn."},
            {"step": 2, "text": "Pha sốt ướp: Sa tế ít dầu, mật ong, nước tương và tỏi băm."},
            {"step": 3, "text": "Ướp bạch tuộc với sốt trong 15 phút."},
            {"step": 4, "text": "Nướng ở nhiệt độ cao (200°C) trong thời gian ngắn để bạch tuộc vừa chín tới, giữ được độ giòn và không bị dai."},
        ],
        tags=["refined-sugar-free", "low-fat", "chewy-texture"],
        desc="Sử dụng mật ong tự nhiên thay thế hoàn toàn đường tinh luyện để tạo màu nâu bóng và vị ngọt thanh nhẹ cho bạch tuộc."
    ),
    
    R(
        "Phi lê cá diêu hồng cuộn nấm kim châm",
        "Steamed Red Tilapia Rolls with Enoki Mushrooms",
        category="Healthy",
        cuisine="asian",
        calories=260,
        protein=35,
        carbs=5,
        fat=8,
        fiber=4,
        prep=20,
        cook=12,
        steps=[
            {"step": 1, "text": "Cá diêu hồng lạng phi lê mỏng, thấm khô và ướp chút gừng băm."},
            {"step": 2, "text": "Đặt một nhúm nấm kim châm vào miếng cá, cuộn tròn lại và cố định bằng hành lá đã chần sơ."},
            {"step": 3, "text": "Rưới xì dầu Tamari và xếp vài lát ớt sừng lên trên."},
            {"step": 4, "text": "Hấp cách thủy trong 10-12 phút cho đến khi cá trắng đều và nấm vừa chín tới."},
        ],
        tags=["easy-digestion", "high-fiber", "clean-protein"],
        desc="Thịt cá diêu hồng ngọt thanh cuộn bên ngoài nấm kim châm giòn sần sật, cung cấp đạm trắng dễ tiêu và nhiều chất xơ."
    ),

    R(
        "Tôm nướng sốt Chimichurri",
        "Grilled Shrimp with Chimichurri Sauce",
        category="Balanced",
        cuisine="south-american-fusion",
        calories=290,
        protein=32,
        carbs=6,
        fat=15,
        fiber=2,
        prep=15,
        cook=8,
        steps=[
            {"step": 1, "text": "Làm sốt Chimichurri: Trộn ngò tây băm, tỏi băm, dầu olive, cốt chanh và một ít ớt bột."},
            {"step": 2, "text": "Tôm để nguyên vỏ, xẻ lưng lấy chỉ đen rồi ướp với một nửa phần sốt."},
            {"step": 3, "text": "Nướng tôm trên lửa lớn hoặc nồi chiên không dầu trong 6-8 phút đến khi vỏ tôm đỏ và dậy mùi thơm."},
            {"step": 4, "text": "Phết thêm phần sốt còn lại lên tôm trước khi dùng."},
        ],
        tags=["antioxidant", "healthy-fats", "herbal-flavor"],
        desc="Sử dụng dầu olive và ngò tây tươi làm sốt Chimichurri giúp cung cấp lượng lớn chất chống oxy hóa, tôm nướng nguyên vỏ giữ trọn độ mọng nước."
    ),

    # ===== Gourmet & Mediterranean Seafood =====
    R(
        "Cồi sò điệp áp chảo & Cơm bông cải",
        "Pan-seared Scallops with Cauliflower Rice",
        category="Keto",
        cuisine="french-fusion",
        calories=280,
        protein=32,
        carbs=9,
        fat=12,
        fiber=4,
        prep=15,
        cook=10,
        steps=[
            {"step": 1, "text": "Cồi sò điệp thấm thật khô, ướp chút muối và tiêu đen."},
            {"step": 2, "text": "Áp chảo sò điệp với lửa lớn để mặt ngoài vàng giòn (caramelized) nhưng bên trong vẫn mềm mọng."},
            {"step": 3, "text": "Bông cải xanh băm nhỏ (hoặc xay vụn), xào nhanh với tỏi và dầu olive để làm 'cơm'."},
            {"step": 4, "text": "Trình bày sò điệp lên trên nền cơm bông cải xanh."},
        ],
        tags=["low-carb-absolute", "high-magnesium", "gourmet"],
        desc="Sò điệp là nguồn đạm cực sạch kết hợp với cơm bông cải xanh giúp cắt giảm tinh bột tối đa, cung cấp nhiều Magie và Vitamin B12."
    ),

    R(
        "Cá thu hầm cà chua bi & Ô liu",
        "Mediterranean Mackerel Stew",
        category="Healthy",
        cuisine="mediterranean",
        calories=390,
        protein=36,
        carbs=8,
        fat=22,
        fiber=3,
        prep=15,
        cook=20,
        steps=[
            {"step": 1, "text": "Cá thu cắt lát dày, áp chảo sơ hai mặt cho săn thịt."},
            {"step": 2, "text": "Cho cà chua bi bổ đôi và quả ô liu vào chảo, thêm một chút nước lọc hoặc nước dùng rau củ."},
            {"step": 3, "text": "Hầm lửa nhỏ cho đến khi cà chua mềm nhuyễn và tiết ra nước sốt ngọt thanh tự nhiên."},
            {"step": 4, "text": "Rắc thêm lá húng tây hoặc ngò tây tươi trước khi tắt bếp."},
        ],
        tags=["omega-3-boost", "lycopene-rich", "no-sugar-added"],
        desc="Cá thu hầm cùng cà chua bi và quả ô liu tạo nên vị ngọt mặn tự nhiên mà không cần gia vị công nghiệp. Giàu Omega-3 và Lycopene tốt cho tim mạch."
    ),
    
    # Nhóm Thịt đỏ (Phần nạc)
    
    R(
        "Bò bít tết áp chảo & Salad",
        "Lean Beef Tenderloin Steak with Salad",
        category="Balanced",
        cuisine="western",
        calories=450,
        protein=42,
        carbs=10,
        fat=25,
        fiber=3,
        prep=10,
        cook=10,
        steps=[
            {"step": 1, "text": "Thăn nội bò để nhiệt độ phòng, thấm khô và ướp muối, tiêu đen."},
            {"step": 2, "text": "Làm nóng chảo với một chút dầu olive, áp chảo mỗi mặt 3-4 phút tùy độ chín mong muốn."},
            {"step": 3, "text": "Để thịt nghỉ 5 phút trước khi thái để giữ nước ngọt."},
            {"step": 4, "text": "Ăn kèm cùng salad rau mầm, cà chua bi và sốt dầu giấm."},
        ],
        tags=["high-iron", "premium-protein", "low-carb"],
        desc="Sử dụng phần thăn nội ít mỡ nhất của bò, áp chảo cùng dầu olive giúp giữ trọn hương vị thượng hạng mà vẫn lành mạnh."
    ),

    R(
        "Bò xào bông cải xanh",
        "Beef and Broccoli Stir-fry",
        category="Healthy",
        cuisine="asian",
        calories=380,
        protein=35,
        carbs=15,
        fat=18,
        fiber=5,
        prep=15,
        cook=10,
        steps=[
            {"step": 1, "text": "Thịt bò thái lát mỏng, ướp chút tỏi băm và nước tương Tamari."},
            {"step": 2, "text": "Bông cải xanh chần sơ qua nước sôi để giữ độ giòn và màu xanh."},
            {"step": 3, "text": "Xào nhanh thịt bò trên lửa lớn cho vừa chín tới rồi trút ra đĩa."},
            {"step": 4, "text": "Xào bông cải với tỏi, cho bò vào đảo lại nhanh tay và nêm tiêu đen."},
        ],
        tags=["iron-absorption", "gym-diet", "vitamin-c"],
        desc="Sự kết hợp hoàn hảo khi Vitamin C trong bông cải giúp cơ thể hấp thụ Sắt trong thịt bò tối ưu nhất."
    ),
    
    R(
        "Thịt heo thăn luộc chấm mắm tỏi",
        "Boiled Lean Pork Loin with Garlic Fish Sauce",
        category="Healthy",
        cuisine="vietnamese",
        calories=250,
        protein=48,
        carbs=0,
        fat=5,
        fiber=0,
        prep=10,
        cook=20,
        steps=[
            {"step": 1, "text": "Thịt thăn heo rửa sạch, luộc sơ với nước sôi và muối rồi rửa lại."},
            {"step": 2, "text": "Luộc thịt với nước mới, thêm hành tím và gừng để thịt thơm."},
            {"step": 3, "text": "Khi thịt chín, vớt ra ngâm vào nước đá để thịt trắng và giòn rồi thái lát mỏng."},
            {"step": 4, "text": "Pha nước mắm gồm: mắm, tỏi băm, ớt, nước cốt chanh và đường ăn kiêng."},
        ],
        tags=["pure-protein", "zero-carb", "traditional"],
        desc="Sử dụng phần thịt nạc nhất của heo, cung cấp protein tinh khiết với lượng chất béo bão hòa tối thiểu."
    ),

    R(
        "Bò cuộn lá lốt nướng",
        "Grilled Beef Wrapped in Betel Leaves",
        category="Healthy",
        cuisine="vietnamese",
        calories=320,
        protein=38,
        carbs=4,
        fat=16,
        fiber=2,
        prep=25,
        cook=12,
        steps=[
            {"step": 1, "text": "Thịt bò nạc băm nhỏ, trộn với hành tím băm, tỏi băm và một ít tiêu đen."},
            {"step": 2, "text": "Lá lốt rửa sạch, để ráo, đặt nhân thịt bò vào mặt trái và cuộn chặt tay."},
            {"step": 3, "text": "Xếp vào nồi chiên không dầu, phết một lớp dầu olive mỏng lên bề mặt lá."},
            {"step": 4, "text": "Nướng ở 180°C trong 10-12 phút cho đến khi lá lốt sém cạnh và dậy mùi thơm."},
        ],
        tags=["air-fryer", "herbal-flavor", "high-iron"],
        desc="Phiên bản lành mạnh không dùng mỡ chài, tận dụng tinh dầu từ lá lốt để tạo hương vị đặc trưng mà vẫn ít béo."
    ),
    
    R(
        "Bắp bò ngâm mắm tiêu (Eat Clean)",
        "Beef Shank Soaked in Pepper Fish Sauce",
        category="Balanced",
        cuisine="vietnamese",
        calories=340,
        protein=40,
        carbs=8,
        fat=14,
        fiber=1,
        prep=20,
        cook=60,
        steps=[
            {"step": 1, "text": "Luộc chín bắp bò với gừng, hành tím và một ít sả để khử mùi."},
            {"step": 2, "text": "Vớt bò ra ngâm nước đá cho giòn, sau đó để ráo."},
            {"step": 3, "text": "Nấu nước mắm với mật ong, giấm táo và thật nhiều tiêu xanh/tiêu đen cho đến khi tan hết, để nguội."},
            {"step": 4, "text": "Cho bắp bò vào hũ thủy tinh, đổ nước mắm ngập thịt và ngâm trong 1-2 ngày."},
        ],
        tags=["collagen-rich", "low-sugar", "savory"],
        desc="Bắp bò giòn sần sật, giàu collagen tốt cho khớp. Sử dụng mật ong tạo vị ngọt thanh tự nhiên cho nước mắm, cắt giảm đường tinh luyện."
    ),

    R(
        "Thịt heo thăn nướng ngũ vị hương",
        "Five-Spice Roasted Pork Loin",
        category="Healthy",
        cuisine="asian",
        calories=280,
        protein=46,
        carbs=3,
        fat=7,
        fiber=1,
        prep=15,
        cook=20,
        steps=[
            {"step": 1, "text": "Thịt thăn heo thái miếng to bản hoặc để nguyên khối mỏng, thấm khô."},
            {"step": 2, "text": "Ướp thịt với bột ngũ vị hương, tỏi băm, một chút nước tương và mật ong."},
            {"step": 3, "text": "Để thịt thấm gia vị trong ít nhất 30 phút."},
            {"step": 4, "text": "Nướng trong nồi chiên không dầu ở 185°C trong 15-20 phút, trở mặt giữa chừng cho vàng đều."},
        ],
        tags=["aromatic", "high-protein", "lean-pork"],
        desc="Sử dụng bột ngũ vị hương tạo mùi thơm đặc trưng của ẩm thực Á Đông mà không cần dùng đến các loại sốt béo hay dầu mỡ bổ sung."
    ),
    
    R(
        "Bò né bông thiên lý",
        "Quick-seared Beef with Tonkin Jasmine Flowers",
        category="Healthy",
        cuisine="vietnamese",
        calories=310,
        protein=34,
        carbs=7,
        fat=15,
        fiber=4,
        prep=15,
        cook=5,
        steps=[
            {"step": 1, "text": "Thịt bò thăn thái lát thật mỏng, ướp với tỏi băm và một chút dầu hào."},
            {"step": 2, "text": "Bông thiên lý rửa sạch, để ráo nước."},
            {"step": 3, "text": "Làm nóng chảo với lửa lớn, cho bò vào đảo nhanh tay (né) trong 2 phút rồi trút ra ngay."},
            {"step": 4, "text": "Cho bông thiên lý vào xào nhanh với lửa lớn, sau đó cho bò vào lại, đảo đều và tắt bếp để giữ độ giòn xanh."},
        ],
        tags=["high-fiber", "quick-cook", "nutrient-dense"],
        desc="Bông thiên lý giàu chất xơ và vitamin, xào nhanh với thịt bò thăn giúp giữ trọn vẹn độ ngọt tự nhiên và màu xanh tươi mắt."
    ),

    R(
        "Thịt heo thăn áp chảo sốt táo",
        "Apple Glazed Pork Loin",
        category="Balanced",
        cuisine="western-fusion",
        calories=320,
        protein=44,
        carbs=14,
        fat=8,
        fiber=3,
        prep=15,
        cook=15,
        steps=[
            {"step": 1, "text": "Thịt heo thăn cắt miếng dày khoảng 1.5cm, dần nhẹ cho thịt mềm rồi ướp muối tiêu."},
            {"step": 2, "text": "Táo tây gọt vỏ, một nửa băm nhuyễn, một nửa thái lát."},
            {"step": 3, "text": "Áp chảo thịt heo cho chín vàng hai mặt. Lấy thịt ra, dùng chảo đó đun táo băm với một chút mật ong và nước cốt chanh để làm sốt."},
            {"step": 4, "text": "Rưới sốt táo lên thịt và trang trí bằng các lát táo tươi áp chảo sơ."},
        ],
        tags=["fruit-enzyme", "lean-protein", "naturally-sweet"],
        desc="Vị ngọt và enzyme tự nhiên từ táo tây giúp miếng thịt thăn nạc bớt khô, tạo nên hương vị thanh tao và lạ miệng."
    ),
    
    R(
        "Salad bò Nam Bộ (Ít bún)",
        "Southern Vietnamese Beef Salad (Low-carb Style)",
        category="Balanced",
        cuisine="vietnamese",
        calories=360,
        protein=32,
        carbs=25,
        fat=14,
        fiber=6,
        prep=25,
        cook=10,
        steps=[
            {"step": 1, "text": "Thịt bò thăn thái lát mỏng, xào nhanh tay với tỏi băm trên lửa lớn."},
            {"step": 2, "text": "Chuẩn bị thật nhiều rau xà lách, rau thơm (húng quế, kinh giới), giá đỗ chần sơ và dưa chuột thái sợi."},
            {"step": 3, "text": "Sử dụng một lượng nhỏ bún gạo lứt hoặc cắt bỏ hoàn toàn bún, thay bằng nhiều rau hơn."},
            {"step": 4, "text": "Trộn cùng nước mắm chua ngọt pha từ đường ăn kiêng và rắc lạc rang giã dập lên trên."},
        ],
        tags=["high-fiber", "low-carb-variation", "fresh-herbs"],
        desc="Phiên bản cải biên giảm tinh bột, thay bún bằng nhiều xà lách và rau thơm. Bò thăn xào tỏi cung cấp đạm sạch và vị thơm đặc trưng."
    ),

    R(
        "Bắp bò hầm tiêu xanh & Củ cải",
        "Beef Shank Stew with Green Peppercorn & Radish",
        category="Healthy",
        cuisine="vietnamese",
        calories=385,
        protein=38,
        carbs=12,
        fat=16,
        fiber=3,
        prep=15,
        cook=50,
        steps=[
            {"step": 1, "text": "Bắp bò thái miếng vuông vừa ăn, chần sơ qua nước sôi với gừng."},
            {"step": 2, "text": "Củ cải trắng gọt vỏ, cắt miếng vừa ăn; tiêu xanh rửa sạch để nguyên chùm."},
            {"step": 3, "text": "Hầm bắp bò với nước lọc và tiêu xanh cho đến khi thịt bắt đầu mềm."},
            {"step": 4, "text": "Cho củ cải trắng vào hầm cùng đến khi củ cải chín trong và tiết ra vị ngọt thanh tự nhiên."},
        ],
        tags=["digestive-support", "slow-cooked", "natural-sweetness"],
        desc="Củ cải trắng giúp nước dùng ngọt thanh mà không cần hạt nêm. Tiêu xanh chứa tinh dầu giúp kích thích tiêu hóa và làm ấm cơ thể."
    ),
    
    R(
        "Thịt heo thăn xào ớt chuông đa sắc",
        "Stir-fry Pork Loin with Rainbow Bell Peppers",
        category="Healthy",
        cuisine="asian",
        calories=290,
        protein=44,
        carbs=10,
        fat=8,
        fiber=4,
        prep=15,
        cook=10,
        steps=[
            {"step": 1, "text": "Thịt heo thăn thái lát mỏng, ướp với chút gừng và nước tương Tamari."},
            {"step": 2, "text": "Ớt chuông xanh, đỏ, vàng thái miếng vuông hoặc sợi vừa ăn."},
            {"step": 3, "text": "Xào thịt heo nhanh tay trên lửa lớn cho đến khi săn lại."},
            {"step": 4, "text": "Cho ớt chuông vào đảo cùng khoảng 2-3 phút để ớt vừa chín tái, giữ được độ giòn và lượng Vitamin tối đa."},
        ],
        tags=["antioxidant-rich", "high-protein", "colorful-diet"],
        desc="Ớt chuông đa sắc không chỉ làm món ăn bắt mắt mà còn cung cấp lượng chất chống oxy hóa (Vitamin C, A) cực lớn cho cơ thể."
    ),

    R(
        "Bò cuộn nấm kim châm nướng",
        "Grilled Beef Rolls with Enoki Mushrooms",
        category="Balanced",
        cuisine="asian-fusion",
        calories=340,
        protein=38,
        carbs=6,
        fat=18,
        fiber=3,
        prep=20,
        cook=12,
        steps=[
            {"step": 1, "text": "Thịt bò thăn lạng lát mỏng, bản to, dần nhẹ cho mềm thịt."},
            {"step": 2, "text": "Đặt một nhúm nấm kim châm vào giữa miếng bò rồi cuộn chặt tay."},
            {"step": 3, "text": "Pha sốt ướp nhẹ với nước tương, tỏi và một chút mật ong rồi phết lên cuộn bò."},
            {"step": 4, "text": "Nướng trong nồi chiên không dầu hoặc trên vỉ nướng ở 190°C trong 10 phút cho đến khi bò chín vàng và nấm thấm nước ngọt từ thịt."},
        ],
        tags=["fiber-and-protein", "savory", "low-carb"],
        desc="Món ăn kinh điển với sự kết hợp giữa vị ngọt của thịt bò và độ giòn sần sật của nấm kim châm, giàu đạm và chất xơ."
    ),
    
    R(
        "Heo thăn sốt dầu hào & Bông cải trắng",
        "Pork Loin with Oyster Sauce and Cauliflower",
        category="Healthy",
        cuisine="asian",
        calories=285,
        protein=42,
        carbs=9,
        fat=6,
        fiber=4,
        prep=15,
        cook=12,
        steps=[
            {"step": 1, "text": "Thịt heo thăn thái lát mỏng, chần sơ qua nước sôi để thịt sạch và mềm hơn."},
            {"step": 2, "text": "Bông cải trắng cắt miếng nhỏ, hấp hoặc chần sơ vừa chín tới."},
            {"step": 3, "text": "Xào nhanh thịt heo với tỏi và 1 thìa dầu hào loại ít muối (low-sodium)."},
            {"step": 4, "text": "Cho bông cải trắng vào đảo chung để thấm sốt rồi tắt bếp."},
        ],
        tags=["low-carb-gold", "lean-pork", "quick-meal"],
        desc="Bông cải trắng là thực phẩm vàng cho chế độ Low-carb, kết hợp cùng thịt thăn heo nạc tạo nên bữa ăn giàu đạm, ít béo."
    ),

    R(
        "Bò áp chảo sốt hương thảo",
        "Rosemary Pan-Seared Beef",
        category="Keto",
        cuisine="western",
        calories=410,
        protein=38,
        carbs=2,
        fat=22,
        fiber=1,
        prep=10,
        cook=10,
        steps=[
            {"step": 1, "text": "Thịt bò thăn để nguyên miếng, thấm khô bề mặt."},
            {"step": 2, "text": "Ướp bò với muối, tiêu đen và lá hương thảo khô (rosemary)."},
            {"step": 3, "text": "Áp chảo với một chút dầu olive trên lửa lớn để tạo lớp vỏ ngoài thơm mùi thảo mộc."},
            {"step": 4, "text": "Để thịt nghỉ 5 phút trước khi cắt để giữ độ mọng nước bên trong."},
        ],
        tags=["aromatic", "zero-extra-calories", "steak-style"],
        desc="Sử dụng hương thảo giúp tăng mùi vị sang trọng mà không cần thêm bất kỳ loại sốt béo hay calo dư thừa nào."
    ),
    
    R(
        "Thịt heo thăn kho thơm (Dứa)",
        "Pork Loin Stew with Pineapple",
        category="Balanced",
        cuisine="vietnamese",
        calories=310,
        protein=42,
        carbs=15,
        fat=8,
        fiber=2,
        prep=15,
        cook=25,
        steps=[
            {"step": 1, "text": "Thịt heo thăn thái miếng vuông vừa ăn, dứa thái lát tam giác."},
            {"step": 2, "text": "Ướp thịt với một chút nước mắm và hành tím băm trong 10 phút."},
            {"step": 3, "text": "Kho thịt với lửa nhỏ, khi thịt bắt đầu săn thì cho dứa vào kho cùng."},
            {"step": 4, "text": "Dứa tiết ra nước ngọt và chua thanh, kho đến khi nước sệt lại là hoàn thành."},
        ],
        tags=["enzyme-rich", "naturally-tender", "sweet-and-sour"],
        desc="Enzyme bromelain trong dứa giúp làm mềm sợi protein trong thịt thăn nạc một cách tự nhiên, giúp món kho dễ tiêu hóa và bắt vị."
    ),

    R(
        "Bò băm xào đậu que",
        "Minced Beef Stir-fry with Green Beans",
        category="Healthy",
        cuisine="asian",
        calories=330,
        protein=32,
        carbs=10,
        fat=18,
        fiber=5,
        prep=20,
        cook=10,
        steps=[
            {"step": 1, "text": "Thịt bò nạc băm nhỏ, đậu que rửa sạch và thái hạt lựu hoặc cắt nhỏ."},
            {"step": 2, "text": "Phi thơm tỏi, cho bò băm vào xào nhanh tay trên lửa lớn cho săn lại."},
            {"step": 3, "text": "Cho đậu que vào xào cùng, thêm một chút nước để đậu chín đều mà không bị cháy."},
            {"step": 4, "text": "Nêm tiêu đen và nước tương Tamari, đảo đều rồi tắt bếp."},
        ],
        tags=["high-fiber", "kid-friendly", "quick-cook"],
        desc="Đậu que cắt nhỏ giúp tăng diện tích tiếp xúc gia vị và cung cấp lượng chất xơ dồi dào, rất dễ ăn và phù hợp cho cả Meal-prep."
    ),
    
    R(
        "Thịt heo nướng giả cầy (Phiên bản nạc)",
        "Roasted Five-Spice Pork 'Gia Cay' Style",
        category="Balanced",
        cuisine="vietnamese",
        calories=310,
        protein=45,
        carbs=5,
        fat=9,
        fiber=2,
        prep=20,
        cook=20,
        steps=[
            {"step": 1, "text": "Thịt thăn heo thái miếng vuông dày, thấm khô."},
            {"step": 2, "text": "Giã nhuyễn riềng, sả, nghệ và trộn với một chút mắm tôm loại ngon, mẻ (hoặc sữa chua không đường) và mật ong."},
            {"step": 3, "text": "Ướp thịt trong ít nhất 30 phút để gia vị thấm sâu vào thớ thịt."},
            {"step": 4, "text": "Nướng trong nồi chiên không dầu ở 185°C cho đến khi bề mặt thịt sém vàng và dậy mùi thơm đặc trưng."},
        ],
        tags=["traditional-spice", "high-protein", "aromatic"],
        desc="Sử dụng riềng, sả, nghệ tạo hương vị đậm đà mà không cần dùng quá nhiều mắm tôm. Phiên bản nạc giúp giảm tối đa mỡ động vật."
    ),

    R(
        "Bò nhúng giấm táo",
        "Beef Dipped in Apple Cider Vinegar Broth",
        category="Healthy",
        cuisine="vietnamese-fusion",
        calories=290,
        protein=38,
        carbs=6,
        fat=12,
        fiber=2,
        prep=15,
        cook=10,
        steps=[
            {"step": 1, "text": "Thịt bò thăn thái lát thật mỏng, bày ra đĩa cùng hành tây thái khoanh."},
            {"step": 2, "text": "Nấu nước dùng gồm: nước dừa tươi, giấm táo, sả đập dập và vài lát gừng."},
            {"step": 3, "text": "Khi nước sôi, nhúng từng lát thịt bò vào cho vừa chín tới để giữ độ mềm ngọt."},
            {"step": 4, "text": "Cuốn bò cùng xà lách, rau thơm và chấm nước mắm gừng ít đường."},
        ],
        tags=["oil-free", "detox-friendly", "clean-eating"],
        desc="Phương pháp làm chín thịt bằng acid trong giấm táo và nước dừa, hoàn toàn không sử dụng dầu mỡ, cực kỳ thanh đạm và tốt cho tiêu hóa."
    ),
    
    R(
        "Thịt heo thăn cuộn đậu bắp nướng",
        "Roasted Pork Loin Wrapped Ladyfingers",
        category="Healthy",
        cuisine="asian-fusion",
        calories=275,
        protein=40,
        carbs=6,
        fat=9,
        fiber=5,
        prep=20,
        cook=12,
        steps=[
            {"step": 1, "text": "Thịt thăn heo lạng miếng mỏng, bản to, ướp chút muối và tiêu đen."},
            {"step": 2, "text": "Đậu bắp rửa sạch, cắt bỏ cuống, để nguyên trái."},
            {"step": 3, "text": "Đặt đậu bắp vào miếng thịt heo, cuộn chặt tay và cố định bằng tăm."},
            {"step": 4, "text": "Nướng trong nồi chiên không dầu ở 185°C trong 10-12 phút cho đến khi thịt vàng giòn."},
        ],
        tags=["gut-health", "high-fiber", "low-carb"],
        desc="Đậu bắp chứa chất nhầy tự nhiên tốt cho niêm mạc dạ dày và cung cấp lượng chất xơ hòa tan dồi dào, giúp giảm hấp thụ chất béo."
    ),

    R(
        "Canh thịt bò băm nấu rong biển",
        "Seaweed Soup with Minced Beef",
        category="Balanced",
        cuisine="korean-style",
        calories=220,
        protein=30,
        carbs=8,
        fat=10,
        fiber=3,
        prep=15,
        cook=20,
        steps=[
            {"step": 1, "text": "Rong biển khô ngâm nở, rửa sạch và cắt miếng vừa ăn."},
            {"step": 2, "text": "Thịt bò nạc băm nhỏ, xào sơ với một chút dầu mè và tỏi băm cho thơm."},
            {"step": 3, "text": "Cho nước vào đun sôi, thả rong biển vào nấu cùng thịt bò trong 15-20 phút."},
            {"step": 4, "text": "Nêm nước tương Tamari và tắt bếp khi rong biển đã mềm đạt ý muốn."},
        ],
        tags=["post-workout", "iodine-rich", "recovery"],
        desc="Món canh giàu I-ốt từ rong biển và Sắt từ thịt bò, hỗ trợ tuần hoàn máu và hồi phục sức khỏe nhanh chóng sau khi vận động."
    ),
    
    # Nhóm Trứng & Đạm thực vật
    
    R(
        "Trứng cuộn rau củ đa sắc",
        "Rainbow Vegetable Egg Rolls",
        category="Healthy",
        cuisine="asian",
        calories=210,
        protein=14,
        carbs=5,
        fat=15,
        fiber=2,
        prep=10,
        cook=8,
        steps=[
            {"step": 1, "text": "Đánh tan trứng gà với một chút muối và tiêu."},
            {"step": 2, "text": "Trộn cà rốt, hành tây, hành lá băm thật nhỏ vào hỗn hợp trứng."},
            {"step": 3, "text": "Tráng một lớp trứng mỏng trên chảo chống dính, khi trứng bắt đầu đông thì cuộn lại."},
            {"step": 4, "text": "Tiếp tục đổ lớp trứng mới và cuộn tiếp cho đến khi hết trứng để tạo thành cuộn dày."},
        ],
        tags=["high-bioavailability", "colorful", "quick-breakfast"],
        desc="Sự kết hợp hoàn hảo giữa protein sinh học cao từ trứng và chất xơ từ rau củ băm nhỏ, tạo nên món ăn bắt mắt và đầy đủ dưỡng chất."
    ),

    R(
        "Đậu hũ áp chảo sốt tương Tamari",
        "Pan-seared Tofu with Tamari Glaze",
        category="Healthy",
        cuisine="japanese-fusion",
        calories=180,
        protein=16,
        carbs=6,
        fat=10,
        fiber=1,
        prep=10,
        cook=12,
        steps=[
            {"step": 1, "text": "Đậu hũ trắng thấm thật khô nước, cắt khối vuông hoặc miếng chữ nhật."},
            {"step": 2, "text": "Áp chảo đậu hũ với rất ít dầu olive cho đến khi các mặt vàng giòn."},
            {"step": 3, "text": "Pha sốt: Nước tương Tamari, gừng băm, tỏi băm và một chút mật ong."},
            {"step": 4, "text": "Đổ sốt vào chảo, đảo nhẹ để sốt bám đều quanh miếng đậu rồi tắt bếp."},
        ],
        tags=["plant-based", "low-calorie", "clean-soy"],
        desc="Sử dụng nước tương Tamari (lên mầm tự nhiên) và kỹ thuật áp chảo ít dầu giúp giữ trọn vẹn vị thanh đạm và đạm thực vật quý giá của đậu nành."
    ),
    
    R(
        "Trứng chần kèm bơ quả",
        "Poached Eggs with Avocado",
        category="Healthy",
        cuisine="western",
        calories=320,
        protein=14,
        carbs=12,
        fat=26,
        fiber=7,
        prep=10,
        cook=5,
        steps=[
            {"step": 1, "text": "Đun sôi nước với một chút giấm, hạ lửa nhỏ rồi tạo vòng xoáy nước để chần trứng (poached egg)."},
            {"step": 2, "text": "Trứng chín tới với lòng đỏ còn lòng đào thì vớt ra thấm khô."},
            {"step": 3, "text": "Bơ quả chín thái lát hoặc nghiền nhẹ với một chút muối."},
            {"step": 4, "text": "Đặt trứng lên trên bơ, rắc tiêu đen và một ít hạt chia hoặc ớt bột Paprika."},
        ],
        tags=["omega-9", "skin-health", "keto-friendly"],
        desc="Sự kết hợp hoàn hảo giữa đạm chất lượng cao và Omega-9 từ bơ, giúp duy trì cảm giác no lâu và cải thiện làn da từ bên trong."
    ),

    R(
        "Đậu hũ non sốt nấm đông cô",
        "Soft Tofu with Shiitake Mushroom Sauce",
        category="Healthy",
        cuisine="chinese-style",
        calories=160,
        protein=12,
        carbs=8,
        fat=7,
        fiber=2,
        prep=15,
        cook=10,
        steps=[
            {"step": 1, "text": "Đậu hũ non cắt khối vuông lớn, hấp nóng trong khoảng 5-7 phút."},
            {"step": 2, "text": "Nấm đông cô tươi thái nhỏ, xào thơm với gừng băm và hành boa-rô."},
            {"step": 3, "text": "Thêm nước tương Tamari và một chút bột năng (hoặc bột sắn dây) để tạo độ sệt cho sốt nấm."},
            {"step": 4, "text": "Rưới nước sốt nấm nóng hổi lên đĩa đậu hũ non mượt mà."},
        ],
        tags=["umami-flavor", "easy-digestion", "vegan-option"],
        desc="Đậu hũ non mềm mịn tan trong miệng kết hợp cùng vị Umami đậm đà từ nấm đông cô, cung cấp nguồn đạm thực vật nhẹ bụng và dễ tiêu."
    ),
    
    R(
        "Trứng hấp vân nấm mèo bún tàu",
        "Steamed Egg with Wood Ear & Glass Noodles",
        category="Healthy",
        cuisine="vietnamese",
        calories=190,
        protein=15,
        carbs=12,
        fat=10,
        fiber=3,
        prep=15,
        cook=20,
        steps=[
            {"step": 1, "text": "Nấm mèo ngâm nở, hành tây, cà rốt thái sợi thật nhỏ; bún tàu ngâm mềm cắt khúc ngắn."},
            {"step": 2, "text": "Đánh tan trứng gà (để lại 1 lòng đỏ để tráng mặt), trộn đều các nguyên liệu và nêm chút tiêu, muối."},
            {"step": 3, "text": "Hấp cách thủy trong 15 phút. Sau đó phết lòng đỏ lên bề mặt và hấp thêm 2 phút để tạo màu vân đẹp mắt."},
            {"step": 4, "text": "Để nguội bớt rồi cắt thành miếng vuông hoặc hình thoi."},
        ],
        tags=["high-fiber", "no-meat", "traditional-taste"],
        desc="Phiên bản không thịt sử dụng nấm mèo để tạo độ giòn sần sật đặc trưng, kết hợp đạm sinh học từ trứng giúp bữa ăn nhẹ bụng nhưng vẫn đủ chất."
    ),

    R(
        "Canh rong biển đậu hũ non",
        "Seaweed & Soft Tofu Soup",
        category="Healthy",
        cuisine="korean-fusion",
        calories=140,
        protein=14,
        carbs=8,
        fat=6,
        fiber=2,
        prep=10,
        cook=15,
        steps=[
            {"step": 1, "text": "Rong biển khô ngâm nở, bóp nhẹ với chút muối và gừng để khử mùi tanh, rồi cắt miếng vừa ăn."},
            {"step": 2, "text": "Nấu sôi nước dùng rau củ, cho rong biển vào đun nhỏ lửa trong 10 phút cho ra vị ngọt đại dương."},
            {"step": 3, "text": "Thả đậu hũ non thái khối vuông vào, nêm nước tương Tamari hoặc chút muối hồng."},
            {"step": 4, "text": "Tắt bếp, thêm một chút dầu mè và hành lá để tăng hương thơm."},
        ],
        tags=["iodine-rich", "detox", "low-calorie"],
        desc="Món canh giàu I-ốt hỗ trợ tuyến giáp và protein thực vật từ đậu hũ non, cực kỳ nhẹ bụng và hỗ trợ thanh lọc cơ thể hiệu quả."
    ),
    
    R(
        "Salad trứng luộc và hạt điều",
        "Boiled Egg Salad with Cashews",
        category="Healthy",
        cuisine="western-fusion",
        calories=280,
        protein=15,
        carbs=10,
        fat=22,
        fiber=4,
        prep=10,
        cook=10,
        steps=[
            {"step": 1, "text": "Luộc trứng chín vừa tới (khoảng 8-9 phút), bóc vỏ và cắt múi cau."},
            {"step": 2, "text": "Rửa sạch rau mầm, cà chua bi và để ráo nước."},
            {"step": 3, "text": "Trộn rau với sốt dầu giấm nhẹ nhàng, sau đó xếp trứng lên trên."},
            {"step": 4, "text": "Rắc hạt điều rang giòn lên trên cùng để giữ độ bùi và giòn."},
        ],
        tags=["brain-food", "healthy-fats", "crunchy"],
        desc="Sự kết hợp giữa trứng luộc và hạt điều bùi béo cung cấp nguồn năng lượng ổn định, vitamin và khoáng chất tuyệt vời cho trí não."
    ),

    R(
        "Đậu hũ trắng luộc chấm tương đậu",
        "Classic Boiled Tofu with Soy Dip",
        category="Healthy",
        cuisine="vietnamese",
        calories=150,
        protein=16,
        carbs=4,
        fat=8,
        fiber=1,
        prep=5,
        cook=5,
        steps=[
            {"step": 1, "text": "Sử dụng đậu hũ trắng tươi, cắt miếng vuông vừa ăn."},
            {"step": 2, "text": "Luộc đậu trong nước sôi có pha một chút muối hồng trong 3-5 phút."},
            {"step": 3, "text": "Vớt đậu ra để ráo nước, dùng khi còn nóng hổi."},
            {"step": 4, "text": "Chấm cùng nước tương đậu nành truyền thống kèm vài lát ớt tươi."},
        ],
        tags=["original-flavor", "zero-oil", "clean-eating"],
        desc="Cách thưởng thức nguyên bản nhất, hoàn toàn không dầu mỡ, giúp giữ trọn vẹn dưỡng chất và hương vị thanh thuần của đậu nành."
    ),
    
    R(
        "Trứng xào mướp đắng",
        "Stir-fried Egg with Bitter Melon",
        category="Healthy",
        cuisine="vietnamese",
        calories=230,
        protein=14,
        carbs=7,
        fat=16,
        fiber=3,
        prep=10,
        cook=7,
        steps=[
            {"step": 1, "text": "Mướp đắng bỏ ruột, thái lát mỏng. Ngâm nước muối loãng rồi vớt ra để ráo."},
            {"step": 2, "text": "Đánh tan trứng gà với một chút nước mắm và tiêu."},
            {"step": 3, "text": "Xào mướp đắng với lửa lớn cho vừa chín tái."},
            {"step": 4, "text": "Đổ trứng vào, đảo nhanh tay cho trứng bám đều quanh mướp đắng rồi tắt bếp ngay để trứng không bị khô."},
        ],
        tags=["detox", "blood-sugar-support", "low-carb"],
        desc="Món ăn thanh đạm giúp thanh nhiệt, giải độc gan. Đặc tính của mướp đắng hỗ trợ hạ đường huyết rất tốt khi kết hợp cùng đạm từ trứng."
    ),

    R(
        "Chả đậu xanh và rau củ nướng",
        "Baked Mung Bean & Veggie Patties",
        category="Balanced",
        cuisine="vietnamese-fusion",
        calories=250,
        protein=12,
        carbs=35,
        fat=5,
        fiber=8,
        prep=40,
        cook=15,
        steps=[
            {"step": 1, "text": "Đậu xanh cà vỏ ngâm mềm, hấp chín và xay hoặc giã nhuyễn."},
            {"step": 2, "text": "Trộn đậu với ngô ngọt, cà rốt băm nhỏ, hành lá và chút muối tiêu."},
            {"step": 3, "text": "Nặn thành các viên tròn dẹt vừa ăn."},
            {"step": 4, "text": "Xếp vào nồi chiên không dầu, phết nhẹ lớp dầu olive và nướng ở 180°C trong 15 phút cho vàng đều hai mặt."},
        ],
        tags=["high-fiber", "slow-carb", "plant-protein"],
        desc="Nguồn đạm thực vật và tinh bột chậm dồi dào từ đậu xanh, kết hợp rau củ nướng không dầu giúp cung cấp năng lượng bền bỉ và giàu chất xơ."
    ),
    
    R(
        "Nấm đùi gà áp chảo sốt tiêu đen",
        "Pan-seared King Oyster Mushrooms with Black Pepper Sauce",
        category="Healthy",
        cuisine="asian-fusion",
        calories=180,
        protein=12,
        carbs=14,
        fat=8,
        fiber=5,
        prep=15,
        cook=10,
        steps=[
            {"step": 1, "text": "Nấm đùi gà rửa sạch, thái lát dọc dày khoảng 0.5cm và khứa vảy rồng trên bề mặt."},
            {"step": 2, "text": "Áp chảo nấm với một ít dầu olive cho đến khi hai mặt vàng đều và tỏa mùi thơm."},
            {"step": 3, "text": "Pha sốt: Nước tương Tamari, tiêu đen giã dập, một chút mật ong và gừng băm."},
            {"step": 4, "text": "Đổ sốt vào chảo nấm, đảo đều trong 1-2 phút cho sốt sệt lại và bám đều miếng nấm."},
        ],
        tags=["high-antioxidant", "meaty-texture", "vegan-friendly"],
        desc="Nấm đùi gà có kết cấu dai giòn đặc biệt như thịt, là nguồn cung cấp protein thực vật và chất chống oxy hóa tuyệt vời cho cơ thể."
    ),

    R(
        "Trứng ốp la cà chua bi và hành tây",
        "Sunny-side Up with Cherry Tomatoes & Onions",
        category="Healthy",
        cuisine="western",
        calories=220,
        protein=14,
        carbs=6,
        fat=16,
        fiber=2,
        prep=5,
        cook=8,
        steps=[
            {"step": 1, "text": "Cà chua bi bổ đôi, hành tây thái múi cau nhỏ."},
            {"step": 2, "text": "Xào hành tây và cà chua bi trên chảo nóng với chút dầu olive cho đến khi hành trong và cà chua hơi mềm."},
            {"step": 3, "text": "Đập trứng gà vào giữa chảo, giữ nguyên để trứng chín theo kiểu ốp la (lòng đỏ tùy ý thích)."},
            {"step": 4, "text": "Rắc tiêu đen và hành lá lên trên trước khi trình bày."},
        ],
        tags=["vitamin-boost", "quick-breakfast", "easy-prep"],
        desc="Món ăn sáng nhanh gọn nhưng giàu dinh dưỡng, cung cấp lượng lớn Vitamin A và C từ cà chua bi giúp tăng cường đề kháng."
    ),
    
    R(
        "Đậu phụ sốt cà chua (Phiên bản không chiên)",
        "Braised Tofu in Fresh Tomato Sauce",
        category="Healthy",
        cuisine="vietnamese",
        calories=190,
        protein=18,
        carbs=9,
        fat=8,
        fiber=3,
        prep=10,
        cook=15,
        steps=[
            {"step": 1, "text": "Đậu hũ trắng cắt miếng vuông vừa ăn, chần sơ qua nước sôi muối hồng."},
            {"step": 2, "text": "Cà chua chín băm nhỏ, xào với chút dầu olive cho đến khi nhuyễn mịn thành sốt."},
            {"step": 3, "text": "Cho đậu hũ vào chảo sốt cà chua, thêm một chút nước dùng rau củ và om nhỏ lửa để sốt thấm vào đậu."},
            {"step": 4, "text": "Nêm nước tương Tamari, rắc thật nhiều hành lá và tiêu đen trước khi tắt bếp."},
        ],
        tags=["low-fat", "isoflavones-rich", "comfort-food"],
        desc="Phiên bản không chiên giúp loại bỏ hoàn toàn dầu mỡ thừa. Đậu hũ trắng om cùng cà chua tươi giữ trọn vị thanh thuần và dưỡng chất của đậu nành."
    ),

    R(
        "Salad đậu nành Nhật (Edamame)",
        "Edamame Salad with Sesame Dressing",
        category="Keto",
        cuisine="japanese",
        calories=150,
        protein=14,
        carbs=11,
        fat=7,
        fiber=6,
        prep=10,
        cook=5,
        steps=[
            {"step": 1, "text": "Luộc đậu nành Edamame trong nước muối sôi khoảng 5 phút rồi vớt ra ngâm nước đá."},
            {"step": 2, "text": "Tách lấy hạt đậu xanh mướt, trộn cùng bắp cải tím bào sợi và cà rốt."},
            {"step": 3, "text": "Rưới sốt mè rang (creamy_sauce_data) hoặc sốt giấm táo dầu olive."},
            {"step": 4, "text": "Trộn đều và rắc thêm một ít mè đen để tăng hương vị bùi béo."},
        ],
        tags=["complete-protein", "superfood", "high-fiber"],
        desc="Edamame là nguồn đạm thực vật hiếm hoi chứa đầy đủ các axit amin thiết yếu, cực kỳ tốt cho việc phục hồi cơ bắp và hỗ trợ tiêu hóa."
    ),
    
    R(
        "Trứng khuấy cùng nấm kim châm",
        "Scrambled Eggs with Enoki Mushrooms",
        category="Healthy",
        cuisine="asian-fusion",
        calories=215,
        protein=15,
        carbs=6,
        fat=14,
        fiber=3,
        prep=10,
        cook=7,
        steps=[
            {"step": 1, "text": "Nấm kim châm cắt bỏ gốc, rửa sạch và cắt làm đôi hoặc ba."},
            {"step": 2, "text": "Đánh tan trứng gà với một chút muối hồng và tiêu trắng."},
            {"step": 3, "text": "Xào nhanh nấm kim châm trên chảo nóng cho đến khi nấm bắt đầu tiết ra nước ngọt."},
            {"step": 4, "text": "Đổ trứng vào, dùng phới hoặc đũa khuấy nhẹ tay trên lửa nhỏ cho đến khi trứng vừa đông lại, còn độ ẩm mịn."},
        ],
        tags=["high-bioavailability", "quick-prep", "soft-texture"],
        desc="Nấm kim châm không chỉ tạo độ ngọt tự nhiên mà còn mang lại kết cấu sần sật thú vị, hòa quyện hoàn hảo với độ mềm mượt của trứng khuấy."
    ),

    R(
        "Nấm kho tộ tiêu xanh",
        "Mixed Mushroom Stew in Claypot",
        category="Healthy",
        cuisine="vietnamese",
        calories=170,
        protein=10,
        carbs=12,
        fat=9,
        fiber=5,
        prep=15,
        cook=20,
        steps=[
            {"step": 1, "text": "Sử dụng hỗn hợp nấm (nấm đùi gà, nấm rơm, nấm đông cô) làm sạch và cắt miếng vừa ăn."},
            {"step": 2, "text": "Xào sơ nấm với hành boa-rô băm nhỏ cho thơm."},
            {"step": 3, "text": "Cho nước tương Tamari, một chút mật ong và tiêu xanh nguyên chùm vào kho cùng nấm trong tộ đất (hoặc nồi nhỏ)."},
            {"step": 4, "text": "Kho lửa nhỏ cho đến khi nước sốt sệt lại, bao quanh miếng nấm bóng mượt."},
        ],
        tags=["umami-bomb", "low-sodium", "vegan-friendly"],
        desc="Món kho sử dụng vị ngọt Umami tự nhiên từ các loại nấm hỗn hợp, kết hợp với tiêu xanh kích thích tiêu hóa mà không cần dùng nhiều gia vị công nghiệp."
    ),
    
    R(
        "Đậu hũ cuộn rong biển áp chảo",
        "Pan-seared Tofu Wrapped in Seaweed",
        category="Healthy",
        cuisine="japanese-fusion",
        calories=195,
        protein=16,
        carbs=7,
        fat=11,
        fiber=2,
        prep=20,
        cook=12,
        steps=[
            {"step": 1, "text": "Đậu hũ trắng cắt miếng chữ nhật dài, thấm khô nước."},
            {"step": 2, "text": "Cắt các dải rong biển Nori vừa với chiều ngang của miếng đậu, sau đó cuộn quanh giữa miếng đậu."},
            {"step": 3, "text": "Áp chảo đậu hũ trên chảo với một chút dầu olive cho đến khi các mặt vàng đều và rong biển bám chặt."},
            {"step": 4, "text": "Rưới một chút nước tương Tamari và gừng băm lên trên trước khi tắt bếp để tăng hương vị."},
        ],
        tags=["mineral-rich", "iodine-boost", "plant-based"],
        desc="Sự kết hợp giữa đạm thực vật từ đậu hũ và khoáng chất (I-ốt, Magie) từ rong biển tạo nên món ăn đậm đà vị biển, rất tốt cho hệ nội tiết."
    ),

    R(
        "Trứng đúc lá hẹ",
        "Steamed Eggs with Chives",
        category="Balanced",
        cuisine="vietnamese",
        calories=185,
        protein=14,
        carbs=3,
        fat=13,
        fiber=1,
        prep=10,
        cook=10,
        steps=[
            {"step": 1, "text": "Lá hẹ rửa sạch, thái nhỏ vừa ăn."},
            {"step": 2, "text": "Đánh tan trứng gà với lá hẹ, nêm một chút nước mắm loại ngon và tiêu đen."},
            {"step": 3, "text": "Đổ hỗn hợp vào bát và hấp cách thủy (hoặc áp chảo lửa thật nhỏ) cho đến khi trứng chín đông lại."},
            {"step": 4, "text": "Dùng nóng để phát huy tối đa công dụng của lá hẹ."},
        ],
        tags=["healing-food", "warm-digestion", "quick-fix"],
        desc="Lá hẹ là vị thuốc tự nhiên giúp giải cảm, làm ấm bụng và hỗ trợ tiêu hóa, khi kết hợp cùng trứng tạo nên món ăn đơn giản nhưng cực kỳ bổ dưỡng."
    ),

    R(
        "Đậu lăng hầm rau củ",
        "Hearty Lentil and Vegetable Stew",
        category="Healthy",
        cuisine="western-fusion",
        calories=210,
        protein=18,
        carbs=28,
        fat=4,
        fiber=12,
        prep=15,
        cook=30,
        steps=[
            {"step": 1, "text": "Ngâm đậu lăng khoảng 15-20 phút rồi rửa sạch."},
            {"step": 2, "text": "Thái hạt lựu cà rốt, khoai tây, hành tây và cần tây."},
            {"step": 3, "text": "Xào thơm hành tỏi, cho rau củ vào đảo cùng đậu lăng, sau đó thêm nước dùng rau củ vào hầm."},
            {"step": 4, "text": "Hầm lửa nhỏ cho đến khi đậu lăng mềm nhừ, nêm muối hồng và lá thơm (thyme hoặc rosemary)."},
        ],
        tags=["superfood", "iron-rich", "high-fiber"],
        desc="Đậu lăng là siêu thực phẩm giàu đạm và sắt nhất trong các loại đậu. Món hầm này cung cấp năng lượng bền bỉ và cực kỳ tốt cho hệ tạo máu."
    ),

    R(
        "Canh cải bẹ xanh nấu trứng",
        "Mustard Greens Soup with Beaten Eggs",
        category="Balanced",
        cuisine="vietnamese",
        calories=120,
        protein=12,
        carbs=4,
        fat=7,
        fiber=2,
        prep=10,
        cook=8,
        steps=[
            {"step": 1, "text": "Cải bẹ xanh rửa sạch, thái nhỏ; gừng tươi đập dập."},
            {"step": 2, "text": "Đun sôi nước với gừng để tạo vị ấm nóng và khử tính hàn của cải."},
            {"step": 3, "text": "Cho cải vào nấu vừa chín tới, sau đó đánh tan trứng gà rồi đổ từ từ vào nồi, khuấy nhẹ để tạo vân mây."},
            {"step": 4, "text": "Nêm chút nước mắm loại ngon và tắt bếp ngay để giữ độ xanh của rau."},
        ],
        tags=["hydrating", "quick-meal", "alkalizing"],
        desc="Giải pháp bù nước và khoáng chất nhanh gọn. Cải bẹ xanh giúp thanh nhiệt, kết hợp với trứng tạo nên món canh thanh đạm, ấm bụng."
    ),
    
    # Nhóm Thay thế Tinh bột (Low-carb Substitutes)
    
    R(
        "Cơm súp lơ trắng",
        "Classic Cauliflower Rice",
        category="Keto",
        cuisine="western-fusion",
        calories=85,
        protein=4,
        carbs=7,
        fat=3,
        fiber=4,
        prep=15,
        cook=5,
        steps=[
            {"step": 1, "text": "Súp lơ trắng rửa sạch, để thật khô rồi băm nhỏ hoặc dùng máy xay xung nhịp (pulse) để tạo hạt vụn như hạt cơm."},
            {"step": 2, "text": "Dùng khăn sạch vắt bớt nước trong súp lơ nếu cần để khi xào không bị bết."},
            {"step": 3, "text": "Làm nóng chảo với một chút dầu olive, cho súp lơ vào áp chảo sơ trong 3-5 phút."},
            {"step": 4, "text": "Nêm một chút muối và tiêu đen. Dùng làm nền thay thế cơm trắng cho các món xào hoặc cà ri."},
        ],
        tags=["low-carb-hero", "grain-free", "weight-loss"],
        desc="Giải pháp thay thế cơm trắng hoàn hảo cho người kiêng tinh bột. Súp lơ trắng giàu chất xơ, vitamin C và cực kỳ ít calo."
    ),

    R(
        "Mì bí ngòi sốt Pesto",
        "Zucchini Noodles (Zoodles) with Pesto",
        category="Healthy",
        cuisine="italian-style",
        calories=160,
        protein=5,
        carbs=12,
        fat=11,
        fiber=3,
        prep=15,
        cook=5,
        steps=[
            {"step": 1, "text": "Bí ngòi rửa sạch, dùng dụng cụ bào sợi (spiralizer) để tạo hình sợi mì dài."},
            {"step": 2, "text": "Trộn bí ngòi với một chút muối, để 5 phút rồi thấm khô nước tiết ra để mì giữ độ giòn."},
            {"step": 3, "text": "Xào nhanh sợi bí với tỏi băm trong 2 phút (không nấu quá lâu để tránh bị nhũn)."},
            {"step": 4, "text": "Trộn cùng sốt Pesto (húng tây, hạt điều, dầu olive) và rắc thêm một chút phô mai Parmesan nếu thích."},
        ],
        tags=["zoodles", "pasta-substitute", "gluten-free"],
        desc="Sử dụng bí ngòi bào sợi thay thế mì Ý giúp cắt giảm lượng tinh bột chuyển hóa nhanh, mang lại hương vị tươi mát và giàu vi chất."
    ),
    
    R(
        "Cuốn diếp (Cải xanh cuốn tôm thịt)",
        "Mustard Leaf Wraps with Shrimp and Pork",
        category="Healthy",
        cuisine="vietnamese",
        calories=185,
        protein=18,
        carbs=5,
        fat=7,
        fiber=3,
        prep=25,
        cook=15,
        steps=[
            {"step": 1, "text": "Lá cải bẹ xanh chọn lá to, rửa sạch, bỏ gân cứng giữa lá để dễ cuốn."},
            {"step": 2, "text": "Tôm và thịt heo nạc luộc chín. Thịt thái lát mỏng, tôm chẻ đôi."},
            {"step": 3, "text": "Đặt thịt, tôm, một ít bún tàu (tùy chọn) và hành ngò lên lá cải xanh, cuộn chặt lại."},
            {"step": 4, "text": "Dùng hành lá chần sơ qua nước sôi để buộc cố định cuốn diếp. Chấm cùng nước tương đậu nành hoặc mắm gừng."},
        ],
        tags=["grain-free-wrap", "vitamin-k-rich", "traditional-detox"],
        desc="Sử dụng lá cải xanh có vị hăng nhẹ đặc trưng thay thế cho bánh tráng, giúp cắt giảm tinh bột và cung cấp lượng lớn vitamin, khoáng chất giúp thanh lọc cơ thể."
    ),

    R(
        "Cơm bông cải xanh",
        "Classic Broccoli Rice",
        category="Keto",
        cuisine="western-fusion",
        calories=95,
        protein=5,
        carbs=8,
        fat=3,
        fiber=5,
        prep=15,
        cook=5,
        steps=[
            {"step": 1, "text": "Bông cải xanh rửa sạch, để thật khô. Cắt nhỏ cả bông và cuống (phần cuống gọt vỏ cứng)."},
            {"step": 2, "text": "Dùng máy xay xay xung nhịp hoặc băm tay cho đến khi bông cải có kích thước như hạt gạo."},
            {"step": 3, "text": "Áp chảo nhanh trên chảo nóng với một chút tỏi băm và dầu olive trong 4-5 phút."},
            {"step": 4, "text": "Tắt bếp ngay khi bông cải vừa chín tới để giữ màu xanh đẹp mắt và độ giòn."},
        ],
        tags=["antioxidant-boost", "low-carb-rice", "super-green"],
        desc="Tương tự súp lơ trắng nhưng bông cải xanh giàu Vitamin K, Sulforaphane và các chất chống oxy hóa mạnh mẽ hơn, là nền tảng tuyệt vời cho các món ăn kiêng."
    ),
    
    R(
        "Bún nấm kim châm",
        "Enoki Mushroom 'Noodles'",
        category="Keto",
        cuisine="asian-fusion",
        calories=75,
        protein=4,
        carbs=6,
        fat=2,
        fiber=4,
        prep=10,
        cook=3,
        steps=[
            {"step": 1, "text": "Nấm kim châm cắt bỏ gốc, tách rời các sợi nấm và rửa sạch."},
            {"step": 2, "text": "Chần nấm trong nước sôi có pha chút muối trong khoảng 1-2 phút cho đến khi nấm chín tái và có độ dai."},
            {"step": 3, "text": "Vớt ra để ráo, dùng thay thế hoàn toàn bún hoặc mì trong các món canh cá, canh thịt băm."},
            {"step": 4, "text": "Thưởng thức cùng nước dùng nóng để nấm giữ được độ sần sật như sợi bún."},
        ],
        tags=["zero-noodle", "fiber-boost", "low-gi"],
        desc="Sử dụng nấm kim châm luộc sơ để thay thế bún. Nấm có độ dai sần sật rất thú vị, giàu chất xơ và gần như không chứa tinh bột."
    ),

    R(
        "Pizza đế súp lơ trắng",
        "Cauliflower Crust Pizza",
        category="Healthy",
        cuisine="italian-fusion",
        calories=310,
        protein=22,
        carbs=15,
        fat=18,
        fiber=6,
        prep=30,
        cook=25,
        steps=[
            {"step": 1, "text": "Súp lơ trắng xay nhuyễn, hấp chín rồi dùng khăn vắt thật khô kiệt nước (bước quan trọng để đế bánh giòn)."},
            {"step": 2, "text": "Trộn súp lơ với 1 quả trứng, một ít phô mai Mozzarella bào và gia vị thảo mộc Ý."},
            {"step": 3, "text": "Dàn mỏng hỗn hợp lên khay nướng, nướng ở 200°C trong 15-20 phút cho đến khi đế bánh vàng giòn."},
            {"step": 4, "text": "Thêm topping (sốt cà chua, ức gà, ớt chuông) và nướng thêm 5-10 phút cho phô mai tan chảy."},
        ],
        tags=["gluten-free-pizza", "low-carb-treat", "veggie-power"],
        desc="Đế bánh làm từ súp lơ xay nhuyễn giúp cắt giảm 80% tinh bột so với đế bánh bột mì thông thường, mang lại món Pizza lành mạnh và giàu đạm."
    ),
    
    R(
        "Mì đu đủ xanh xào tôm thịt",
        "Green Papaya Noodle Stir-fry",
        category="Healthy",
        cuisine="vietnamese-fusion",
        calories=240,
        protein=22,
        carbs=14,
        fat=9,
        fiber=5,
        prep=20,
        cook=10,
        steps=[
            {"step": 1, "text": "Đu đủ xanh gọt vỏ, bào sợi dài và ngâm nước muối loãng để loại bỏ nhựa, sau đó vắt khô."},
            {"step": 2, "text": "Xào thơm tỏi, cho tôm và thịt heo nạc vào xào chín tới."},
            {"step": 3, "text": "Cho sợi đu đủ vào chảo, xào lửa lớn và nhanh tay để đu đủ vừa chín tái nhưng vẫn giữ được độ giòn sần sật như sợi mì."},
            {"step": 4, "text": "Nêm nước tương Tamari, tiêu đen và ngò rí trước khi trình bày."},
        ],
        tags=["fiber-noodles", "papain-enzyme", "low-carb-stir-fry"],
        desc="Đu đủ xanh bào sợi thay thế hoàn hảo cho mì gạo. Enzyme papain trong đu đủ còn giúp hỗ trợ tiêu hóa protein từ tôm thịt hiệu quả hơn."
    ),

    R(
        "Taco xà lách (Lettuce Taco Wraps)",
        "Healthy Lettuce Taco Wraps",
        category="Keto",
        cuisine="mexican-fusion",
        calories=210,
        protein=18,
        carbs=6,
        fat=12,
        fiber=3,
        prep=15,
        cook=10,
        steps=[
            {"step": 1, "text": "Chọn xà lách mỡ hoặc xà lách Roman có lá lớn, cứng cáp, rửa sạch và để ráo."},
            {"step": 2, "text": "Xào thịt bò bằm hoặc ức gà bằm với hành tây và gia vị Taco (ớt bột, tiêu, tỏi)."},
            {"step": 3, "text": "Làm sốt Salsa: Cà chua, hành tím, ngò rí và nước cốt chanh băm nhỏ."},
            {"step": 4, "text": "Múc nhân thịt vào lá xà lách, thêm sốt Salsa và một chút bơ quả lên trên rồi cuốn lại."},
        ],
        tags=["grain-free-taco", "refreshing", "zero-tortilla"],
        desc="Sử dụng lá xà lách tươi thay thế vỏ bánh Taco truyền thống giúp loại bỏ tinh bột tinh chế, tạo nên món ăn thanh mát và giàu vitamin."
    ),
    
    R(
        "Bánh mì đám mây (Cloud Bread)",
        "Grain-Free Cloud Bread",
        category="Keto",
        cuisine="western",
        calories=150,
        protein=12,
        carbs=2,
        fat=10,
        fiber=0,
        prep=20,
        cook=25,
        steps=[
            {"step": 1, "text": "Tách riêng lòng đỏ và lòng trắng trứng. Đánh lòng trắng với một chút cream of tartar cho đến khi bông cứng."},
            {"step": 2, "text": "Trộn lòng đỏ với cream cheese (hoặc sữa chua Hy Lạp không đường) cho đến khi mịn."},
            {"step": 3, "text": "Nhẹ nhàng dùng kỹ thuật fold để trộn hỗn hợp lòng đỏ vào lòng trắng, tránh làm vỡ bọt khí."},
            {"step": 4, "text": "Chia thành từng miếng tròn trên khay nướng, nướng ở 150°C trong 25-30 phút cho đến khi bánh có màu vàng nhẹ và xốp."},
        ],
        tags=["zero-carb-bread", "gluten-free", "fluffy"],
        desc="Món bánh mì không bột mì, không ngũ cốc với kết cấu xốp nhẹ như mây. Đây là giải pháp hoàn hảo cho những người thèm bánh mì nhưng muốn giữ mức Carbs tối thiểu."
    ),

    R(
        "Khoai tây chiên 'giả' từ đậu que",
        "Green Bean 'Fries'",
        category="Healthy",
        cuisine="western-fusion",
        calories=120,
        protein=6,
        carbs=10,
        fat=7,
        fiber=5,
        prep=15,
        cook=12,
        steps=[
            {"step": 1, "text": "Đậu que rửa sạch, tước bỏ xơ và để thật khô."},
            {"step": 2, "text": "Nhúng đậu que qua lòng trắng trứng, sau đó lăn qua hỗn hợp bột hạnh nhân và phô mai Parmesan bào nhỏ."},
            {"step": 3, "text": "Xếp đậu vào nồi chiên không dầu, phun một lớp dầu olive mỏng."},
            {"step": 4, "text": "Nướng ở 190°C trong 10-12 phút cho đến khi lớp vỏ ngoài vàng giòn sém cạnh."},
        ],
        tags=["low-carb-fries", "keto-snack", "air-fryer"],
        desc="Sử dụng đậu que tẩm bột hạnh nhân nướng giòn tạo nên cảm giác ăn khoai tây chiên nhưng với lượng tinh bột cực thấp và giàu chất xơ hòa tan."
    ),
    
    R(
        "Lasagna cà tím",
        "Eggplant Lasagna (Noodle-Free)",
        category="Healthy",
        cuisine="italian-fusion",
        calories=280,
        protein=18,
        carbs=15,
        fat=16,
        fiber=7,
        prep=25,
        cook=35,
        steps=[
            {"step": 1, "text": "Cà tím cắt lát dọc mỏng, rắc chút muối để 10 phút cho ra bớt nước rồi thấm khô."},
            {"step": 2, "text": "Áp chảo hoặc nướng sơ các lát cà tím cho đến khi mềm và hơi sém cạnh."},
            {"step": 3, "text": "Xếp lớp: Một lớp sốt cà chua thịt bằm, một lớp cà tím, một lớp phô mai Ricotta hoặc Mozzarella ít béo."},
            {"step": 4, "text": "Lặp lại các lớp và nướng ở 190°C trong 25-30 phút cho đến khi lớp phô mai mặt trên vàng đều."},
        ],
        tags=["noodle-free", "low-gi", "fiber-rich"],
        desc="Thay thế hoàn toàn các lá mì Lasagna bằng cà tím giúp món ăn trở nên thanh nhẹ, giàu chất xơ và hỗ trợ kiểm soát đường huyết cực tốt."
    ),

    R(
        "Sushi không gạo (Rice-free Sushi)",
        "Rice-free Protein Sushi Rolls",
        category="Keto",
        cuisine="japanese-fusion",
        calories=190,
        protein=22,
        carbs=5,
        fat=9,
        fiber=3,
        prep=20,
        cook=0,
        steps=[
            {"step": 1, "text": "Chuẩn bị lá rong biển Nori. Thái sợi dài dưa chuột, cà rốt và bơ quả."},
            {"step": 2, "text": "Dùng cá hồi tươi, tôm luộc hoặc trứng cuộn làm nhân chính."},
            {"step": 3, "text": "Thay cơm bằng một lớp mỏng súp lơ trắng băm nhỏ hoặc chỉ đơn giản là xếp dày các loại rau củ và protein lên lá rong biển."},
            {"step": 4, "text": "Cuộn chặt tay và cắt thành miếng vừa ăn. Chấm cùng nước tương Tamari và mù tạt Wasabi."},
        ],
        tags=["grain-free", "high-protein", "omega-3"],
        desc="Phiên bản Sushi hiện đại loại bỏ hoàn toàn cơm trắng, tập trung vào nguồn đạm chất lượng và các loại rau củ giòn ngọt, giàu khoáng chất từ rong biển."
    ),
    
    R(
        "Mì Shirataki (Mì nưa) trộn sốt mè",
        "Shirataki Noodles with Sesame Sauce",
        category="Keto",
        cuisine="japanese-fusion",
        calories=110,
        protein=4,
        carbs=3,
        fat=8,
        fiber=5,
        prep=10,
        cook=5,
        steps=[
            {"step": 1, "text": "Rửa sạch mì Shirataki dưới vòi nước lạnh, sau đó chần qua nước sôi 2-3 phút để khử mùi đặc trưng."},
            {"step": 2, "text": "Để mì thật ráo nước hoặc áp chảo khô để mì dai hơn."},
            {"step": 3, "text": "Pha sốt: Bơ đậu phộng (hoặc mè rang), nước tương Tamari, giấm táo và chút gừng."},
            {"step": 4, "text": "Trộn mì với sốt, thêm dưa chuột thái sợi và mè đen lên trên."},
        ],
        tags=["zero-carb-noodle", "glucomannan", "weight-loss-hero"],
        desc="Mì Shirataki làm từ củ nưa, gần như 0 calo và 0 carb tự nhiên. Thành phần Glucomannan giúp no lâu và hỗ trợ giảm cân cực kỳ hiệu quả."
    ),

    R(
        "Bánh xèo cuốn lá cải (Không bột mì/gạo)",
        "Flourless Banh Xeo Style Lettuce Wraps",
        category="Healthy",
        cuisine="vietnamese",
        calories=210,
        protein=24,
        carbs=6,
        fat=10,
        fiber=4,
        prep=20,
        cook=10,
        steps=[
            {"step": 1, "text": "Xào tôm, thịt heo nạc với hành tây và thật nhiều giá đỗ cho đến khi chín thơm."},
            {"step": 2, "text": "Sử dụng lá cải xanh to hoặc lá xà lách mỡ làm 'vỏ bánh'."},
            {"step": 3, "text": "Đặt nhân tôm thịt vào giữa lá cải, thêm rau thơm, dưa leo."},
            {"step": 4, "text": "Cuốn chặt tay và chấm cùng nước mắm chua ngọt pha bằng đường ăn kiêng."},
        ],
        tags=["flourless", "paleo", "high-protein-wrap"],
        desc="Loại bỏ hoàn toàn lớp vỏ bột gạo chiên dầu mỡ, chỉ tập trung vào nhân tôm thịt và rau xanh. Đây là cách thưởng thức hương vị bánh xèo thuần khiết và lành mạnh nhất."
    ),
    
    R(
        "Hamburger nấm Portobello",
        "Portobello Mushroom Bun Burger",
        category="Healthy",
        cuisine="western-fusion",
        calories=290,
        protein=24,
        carbs=12,
        fat=18,
        fiber=5,
        prep=15,
        cook=15,
        steps=[
            {"step": 1, "text": "Chọn 2 mũ nấm Portobello lớn, rửa sạch, bỏ cuống và áp chảo hoặc nướng với chút dầu olive cho đến khi chín mềm."},
            {"step": 2, "text": "Làm nhân: Dùng thịt bò nạc hoặc ức gà băm viên nướng chín."},
            {"step": 3, "text": "Xếp nhân vào giữa hai mũ nấm, thêm xà lách, cà chua, hành tây và một lát phô mai ít béo."},
            {"step": 4, "text": "Dùng ngay khi còn nóng để cảm nhận vị ngọt lịm từ nước nấm tiết ra hòa quyện cùng thịt."},
        ],
        tags=["grain-free-burger", "low-carb-hero", "juicy-texture"],
        desc="Sử dụng mũ nấm Portobello dày và mọng nước để thay thế hoàn toàn vỏ bánh mì (bun). Giải pháp này giúp cắt giảm tinh bột tinh chế và bổ sung vitamin nhóm B, Kali."
    ),

    R(
        "Cơm hạt Konjac",
        "Konjac Rice (Miracle Rice)",
        category="Keto",
        cuisine="asian-fusion",
        calories=20,
        protein=0,
        carbs=5,
        fat=0,
        fiber=5,
        prep=5,
        cook=5,
        steps=[
            {"step": 1, "text": "Rửa sạch hạt Konjac dưới vòi nước lạnh để loại bỏ nước bảo quản."},
            {"step": 2, "text": "Chần qua nước sôi khoảng 2 phút rồi để thật ráo nước."},
            {"step": 3, "text": "Rang khô trên chảo nóng không dầu trong 3-5 phút để hạt cơm săn lại và có kết cấu giống cơm thật hơn."},
            {"step": 4, "text": "Dùng làm nền cho các món cơm chiên rau củ, cơm trộn hoặc ăn kèm các món kho thanh đạm."},
        ],
        tags=["zero-calorie-rice", "ketogenic", "glucomannan"],
        desc="Loại hạt làm từ cây nưa với hàm lượng calo cực thấp. Hình dáng và kết cấu rất giống cơm trắng nhưng gần như không chứa tinh bột, là cứu cánh cho người thèm cơm."
    ),
    
    R(
        "Snack cải Kale nướng giòn",
        "Crispy Kale Chips",
        category="Healthy",
        cuisine="western",
        calories=110,
        protein=4,
        carbs=9,
        fat=7,
        fiber=3,
        prep=10,
        cook=15,
        steps=[
            {"step": 1, "text": "Cải Kale rửa sạch, để thật khô (bước quan trọng để chips giòn), bỏ gân lá cứng và xé miếng vừa ăn."},
            {"step": 2, "text": "Trộn cải với một ít dầu olive, muối hồng và bột tỏi (hoặc men dinh dưỡng để có vị phô mai)."},
            {"step": 3, "text": "Xếp đều lên khay nướng, không xếp chồng lên nhau."},
            {"step": 4, "text": "Nướng ở 150°C trong 10-15 phút cho đến khi lá cải giòn tan nhưng vẫn giữ được màu xanh."},
        ],
        tags=["superfood-snack", "vitamin-k-rich", "low-calorie-crunch"],
        desc="Giải pháp thay thế hoàn hảo cho khoai tây chiên đóng hộp. Kale chips cung cấp lượng lớn Vitamin K, A, C và chất chống oxy hóa với lượng calo cực thấp."
    ),

    R(
        "Mì bí đỏ sợi sốt bò bằm",
        "Spaghetti Squash with Bolognese",
        category="Healthy",
        cuisine="italian-style",
        calories=230,
        protein=15,
        carbs=18,
        fat=10,
        fiber=5,
        prep=15,
        cook=40,
        steps=[
            {"step": 1, "text": "Bí đỏ sợi (Spaghetti Squash) cắt đôi theo chiều dọc, bỏ hạt, phết dầu olive và nướng mặt cắt xuống ở 200°C trong 30-40 phút."},
            {"step": 2, "text": "Dùng nĩa cào nhẹ bề mặt thịt bí, các sợi bí sẽ tự tách ra giống hệt sợi mì Ý."},
            {"step": 3, "text": "Làm sốt bò bằm với cà chua tươi, hành tây và húng tây."},
            {"step": 4, "text": "Đổ sốt trực tiếp vào trong vỏ bí lên trên các sợi mì và thưởng thức."},
        ],
        tags=["natural-pasta", "gluten-free", "low-gi"],
        desc="Bí đỏ sợi là một món quà từ thiên nhiên cho người Eat Clean. Sợi mì bí giòn ngọt tự nhiên, giàu vi chất và thay thế hoàn hảo cho mì Ý làm từ bột mì."
    ),
    
    R(
        "Bánh cuốn từ lòng trắng trứng",
        "Egg White Skin Rice-less Rolls",
        category="Keto",
        cuisine="vietnamese-fusion",
        calories=160,
        protein=22,
        carbs=3,
        fat=6,
        fiber=2,
        prep=25,
        cook=15,
        steps=[
            {"step": 1, "text": "Lòng trắng trứng gà đánh nhẹ với một chút gia vị, tránh làm nổi bọt quá nhiều."},
            {"step": 2, "text": "Dùng chảo chống dính thật tốt, phết một lớp dầu cực mỏng, tráng lòng trắng trứng thật mỏng như cách tráng bánh cuốn truyền thống."},
            {"step": 3, "text": "Nhân bánh: Xào thịt heo nạc bằm cùng nấm mèo, hành tím và tiêu đen."},
            {"step": 4, "text": "Cuốn nhân vào lớp vỏ trứng, rắc thêm hành phi tự làm và dùng kèm nước mắm chua ngọt."},
        ],
        tags=["zero-flour", "high-protein-wrap", "low-carb-vietnamese"],
        desc="Giải pháp thay thế hoàn hảo cho bánh cuốn bột gạo. Vỏ bánh làm hoàn toàn từ lòng trắng trứng giúp cắt giảm tinh bột tối đa và tăng cường lượng đạm tinh khiết."
    ),

    R(
        "Cháo yến mạch mặn (Savory Oats)",
        "Savory Oatmeal with Minced Pork & Ginger",
        category="Healthy",
        cuisine="asian-style",
        calories=280,
        protein=18,
        carbs=32,
        fat=7,
        fiber=6,
        prep=10,
        cook=15,
        steps=[
            {"step": 1, "text": "Dùng yến mạch nguyên cám (Rolled Oats), ngâm nước khoảng 5-10 phút cho nở."},
            {"step": 2, "text": "Nấu yến mạch với nước dùng (hoặc nước lọc) cho đến khi đạt độ nhừ mong muốn."},
            {"step": 3, "text": "Cho thịt heo nạc bằm và gừng thái sợi vào nấu cùng cho đến khi thịt chín đều."},
            {"step": 4, "text": "Nêm nước mắm, tiêu và thật nhiều hành ngò. Dùng nóng để cảm nhận vị ngọt bùi của yến mạch."},
        ],
        tags=["slow-carb", "high-fiber", "digestion-support"],
        desc="Thay thế gạo trắng bằng yến mạch nguyên cám giúp bổ sung chất xơ hòa tan (Beta-glucan), ổn định đường huyết và giữ cảm giác no lâu hơn rất nhiều so với cháo truyền thống."
    ),
    
    # Thực đơn cho mẹ bầu và sau sinh (Mom & Baby)
    
    R(
        "Cháo cá chép nấm rơm",
        "Carp Congee with Straw Mushrooms",
        category="Healthy",
        cuisine="vietnamese",
        calories=310,
        protein=24,
        carbs=38,
        fat=8,
        fiber=3,
        prep=20,
        cook=40,
        steps=[
            {"step": 1, "text": "Cá chép làm sạch, luộc chín với gừng để khử tanh, sau đó gỡ lấy thịt và xào sơ với hành tím."},
            {"step": 2, "text": "Dùng gạo lứt trắng hoặc yến mạch nấu nhừ trong nước dùng cá đã lọc kỹ."},
            {"step": 3, "text": "Cho nấm rơm đã làm sạch vào nấu cùng cháo cho đến khi nấm chín mềm và tiết vị ngọt."},
            {"step": 4, "text": "Trộn thịt cá vào cháo, nêm muối hồng, tiêu đen và hành ngò trước khi dùng."},
        ],
        tags=["pregnancy-friendly", "post-recovery", "high-protein"],
        desc="Món ăn kinh điển giúp bồi bổ sức khỏe và an thai. Sự kết hợp giữa đạm động vật từ cá chép và đạm thực vật từ nấm rơm giúp tối ưu hóa quá trình hấp thụ dinh dưỡng."
    ),

    R(
        "Canh đu đủ xanh hầm móng giò (Clean Version)",
        "Green Papaya Soup with Lean Pork Knuckle",
        category="Balanced",
        cuisine="vietnamese",
        calories=350,
        protein=28,
        carbs=15,
        fat=18,
        fiber=4,
        prep=20,
        cook=60,
        steps=[
            {"step": 1, "text": "Móng giò chọn phần nhiều nạc, chần qua nước sôi 2 lần và rửa sạch để loại bỏ tạp chất."},
            {"step": 2, "text": "Hầm móng giò với lửa nhỏ, liên tục hớt bỏ lớp mỡ nổi lên bề mặt để nước dùng trong và thanh nhẹ."},
            {"step": 3, "text": "Khi thịt gần mềm, cho đu đủ xanh cắt miếng vừa ăn vào hầm cùng cho đến khi đu đủ chín tới."},
            {"step": 4, "text": "Nêm gia vị tối giản và dùng nóng. Đu đủ xanh giàu enzyme giúp chuyển hóa protein tốt hơn."},
        ],
        tags=["lactation-support", "collagen-boost", "traditional-health"],
        desc="Phiên bản ít béo của món canh lợi sữa truyền thống. Việc hớt bỏ mỡ thừa giúp giữ lại lượng Collagen và đạm quý giá mà không gây dư thừa năng lượng."
    ),
    
    R(
        "Salad hạt chia, óc chó và sữa chua",
        "Chia & Walnut Yogurt Salad",
        category="Healthy",
        cuisine="western-fusion",
        calories=285,
        protein=12,
        carbs=18,
        fat=22,
        fiber=9,
        prep=10,
        cook=0,
        steps=[
            {"step": 1, "text": "Hạt chia ngâm trong một ít nước hoặc sữa hạt khoảng 5 phút cho nở đều."},
            {"step": 2, "text": "Hạt óc chó bẻ nhỏ, có thể rang sơ cho thơm và giữ độ giòn."},
            {"step": 3, "text": "Trộn sữa chua Hy Lạp không đường với các loại trái cây ít ngọt như dâu tây hoặc việt quất."},
            {"step": 4, "text": "Rắc hạt chia và óc chó lên trên, thêm một chút mật ong nguyên chất nếu muốn tăng vị ngọt nhẹ."},
        ],
        tags=["brain-development", "high-omega3", "digestive-aid"],
        desc="Cung cấp hàm lượng Omega-3 (DHA/ALA) cực cao từ hạt chia và óc chó, hỗ trợ trí não thai nhi và cung cấp chất xơ giúp ngăn ngừa táo bón hiệu quả."
    ),

    R(
        "Canh rong biển thịt bò nạc",
        "Seaweed & Beef Recovery Soup",
        category="Balanced",
        cuisine="korean-style",
        calories=240,
        protein=26,
        carbs=7,
        fat=12,
        fiber=3,
        prep=15,
        cook=20,
        steps=[
            {"step": 1, "text": "Rong biển khô ngâm nở, rửa sạch và cắt khúc. Thịt bò nạc thái mỏng hoặc băm nhỏ."},
            {"step": 2, "text": "Xào sơ thịt bò với dầu mè và tỏi băm cho đến khi thịt săn lại."},
            {"step": 3, "text": "Cho nước lọc vào đun sôi, thả rong biển vào nấu cùng thịt bò trong khoảng 15 phút."},
            {"step": 4, "text": "Nêm nước tương Tamari và tắt bếp. Rong biển nên nấu chín mềm để cơ thể dễ hấp thụ I-ốt."},
        ],
        tags=["postpartum-recovery", "iron-rich", "thyroid-support"],
        desc="Sự kết hợp giữa Sắt từ thịt bò và I-ốt từ rong biển giúp tái tạo máu huyết, hỗ trợ hoạt động của tuyến giáp và hồi phục thể trạng nhanh chóng."
    ),
    
    R(
        "Ức gà hầm kỷ tử táo đỏ",
        "Steamed Chicken with Goji Berries & Red Dates",
        category="Healthy",
        cuisine="vietnamese-medicine",
        calories=290,
        protein=35,
        carbs=12,
        fat=8,
        fiber=3,
        prep=15,
        cook=45,
        steps=[
            {"step": 1, "text": "Ức gà nạc cắt miếng vừa ăn hoặc để nguyên miếng lớn khía nhẹ bề mặt."},
            {"step": 2, "text": "Táo đỏ ngâm mềm, kỷ tử rửa sạch. Gừng thái sợi để giữ ấm bụng."},
            {"step": 3, "text": "Cho gà, táo đỏ, kỷ tử và gừng vào thố, thêm nước dùng rau củ và hấp cách thủy."},
            {"step": 4, "text": "Hầm lửa nhỏ trong 45 phút cho đến khi gà mềm tan và thấm vị ngọt thanh từ dược liệu."},
        ],
        tags=["immunity-boost", "blood-tonic", "pregnancy-safe"],
        desc="Món ăn giúp bồi bổ khí huyết, tăng cường hệ miễn dịch nhờ các chất chống oxy hóa mạnh trong kỷ tử và vitamin trong táo đỏ."
    ),

    R(
        "Tôm rim nghệ tươi",
        "Shrimp Stir-fry with Fresh Turmeric",
        category="Balanced",
        cuisine="vietnamese",
        calories=210,
        protein=24,
        carbs=5,
        fat=10,
        fiber=1,
        prep=15,
        cook=10,
        steps=[
            {"step": 1, "text": "Tôm tươi làm sạch, bỏ chỉ lưng, có thể để vỏ để giữ lượng Canxi cao nhất."},
            {"step": 2, "text": "Nghệ tươi giã nát hoặc băm nhỏ để thu được nhiều hoạt chất Curcumin nhất."},
            {"step": 3, "text": "Phi thơm hành tím với nghệ, cho tôm vào xào nhanh tay trên lửa lớn."},
            {"step": 4, "text": "Nêm nước mắm và một chút mật ong, rim cho đến khi nước sệt lại và tôm có màu vàng óng đẹp mắt."},
        ],
        tags=["anti-inflammatory", "postpartum-healing", "calcium-rich"],
        desc="Nghệ tươi chứa Curcumin giúp kháng viêm và nhanh lành vết thương sau sinh, kết hợp tôm cung cấp Canxi giúp răng và xương chắc khỏe."
    ),
    
    R(
        "Trứng gà xào lá ngải cứu",
        "Stir-fried Eggs with Mugwort Leaves",
        category="Healthy",
        cuisine="vietnamese",
        calories=220,
        protein=14,
        carbs=4,
        fat=17,
        fiber=2,
        prep=10,
        cook=5,
        steps=[
            {"step": 1, "text": "Lá ngải cứu non rửa sạch, thái nhỏ để giảm bớt vị đắng."},
            {"step": 2, "text": "Đánh tan trứng gà với lá ngải cứu, nêm một chút muối và tiêu."},
            {"step": 3, "text": "Làm nóng chảo với dầu olive, đổ hỗn hợp trứng vào xào nhanh tay hoặc đúc thành bánh."},
            {"step": 4, "text": "Dùng nóng để đạt hiệu quả tốt nhất trong việc lưu thông khí huyết."},
        ],
        tags=["blood-circulation", "headache-relief", "traditional-herb"],
        desc="Ngải cứu là vị thuốc dân gian giúp điều hòa kinh nguyệt, lưu thông máu và giảm đau đầu kinh niên. Kết hợp với trứng tạo nên món ăn bổ dưỡng và an thai."
    ),

    R(
        "Cơm gạo lứt ngũ cốc (Hạt sen, đậu đen)",
        "Mixed Brown Rice with Lotus Seeds & Black Beans",
        category="Healthy",
        cuisine="asian",
        calories=310,
        protein=12,
        carbs=52,
        fat=4,
        fiber=10,
        prep=30,
        cook=45,
        steps=[
            {"step": 1, "text": "Gạo lứt, đậu đen ngâm nước khoảng 2-4 tiếng trước khi nấu để hạt nhanh mềm."},
            {"step": 2, "text": "Hạt sen tươi bỏ tâm, nếu dùng hạt khô thì cần ngâm nước cho nở."},
            {"step": 3, "text": "Trộn đều các loại hạt với gạo lứt, thêm nước vừa đủ và nấu bằng nồi cơm điện chế độ gạo lứt."},
            {"step": 4, "text": "Xới đều cơm khi chín, cơm có vị bùi của đậu và ngọt thanh của hạt sen."},
        ],
        tags=["slow-carb", "gestational-diabetes-friendly", "folic-acid-rich"],
        desc="Nguồn tinh bột chậm lý tưởng giúp kiểm soát đường huyết ổn định, ngăn ngừa tiểu đường thai kỳ. Đậu đen và hạt sen cung cấp thêm Axit Folic và Magie cần thiết."
    ),
    
    R(
        "Cá hồi hấp xì dầu và gừng",
        "Steamed Salmon with Soy & Ginger",
        category="Healthy",
        cuisine="asian-fusion",
        calories=260,
        protein=24,
        carbs=5,
        fat=16,
        fiber=1,
        prep=10,
        cook=12,
        steps=[
            {"step": 1, "text": "Cá hồi phi lê rửa sạch, thấm khô, ướp với chút rượu trắng và gừng để khử tanh."},
            {"step": 2, "text": "Pha hỗn hợp: Nước tương Tamari, một chút dầu mè, gừng thái sợi và hành lá băm."},
            {"step": 3, "text": "Rưới sốt lên cá và hấp cách thủy trong khoảng 10-12 phút tùy độ dày của miếng cá."},
            {"step": 4, "text": "Dùng nóng giúp mẹ dễ tiêu hóa và giữ trọn vẹn dưỡng chất Omega-3."},
        ],
        tags=["brain-health", "omega-3-rich", "easy-digestion"],
        desc="Cá hồi hấp gừng là giải pháp cung cấp DHA/EPA tối ưu cho sự phát triển trí não và thị lực của bé mà không gây đầy hơi hay nặng bụng cho mẹ."
    ),

    R(
        "Sữa hạt sen và óc chó",
        "Lotus Seed & Walnut Plant-Based Milk",
        category="Healthy",
        cuisine="beverage",
        calories=145,
        protein=5,
        carbs=12,
        fat=9,
        fiber=3,
        prep=20,
        cook=25,
        steps=[
            {"step": 1, "text": "Hạt sen tươi bỏ tâm, hạt óc chó ngâm nước khoảng 1-2 tiếng."},
            {"step": 2, "text": "Xay nhuyễn hạt sen và óc chó với nước lọc, sau đó lọc qua khăn để lấy sữa mịn."},
            {"step": 3, "text": "Đun sữa trên lửa nhỏ, khuấy đều tay để không bị vón cục, thêm một chút đường thốt nốt nếu thích."},
            {"step": 4, "text": "Uống ấm vào buổi tối trước khi đi ngủ để đạt hiệu quả an thần tốt nhất."},
        ],
        tags=["sleep-support", "brain-boost", "plant-milk"],
        desc="Thức uống 'vàng' kết hợp hạt sen giúp an thần, ngủ ngon và hạt óc chó giàu DHA hỗ trợ cấu trúc não bộ cho thai nhi."
    ),
    
    R(
        "Súp bí đỏ kem tươi",
        "Creamy Pumpkin Soup",
        category="Healthy",
        cuisine="french-style",
        calories=180,
        protein=6,
        carbs=22,
        fat=9,
        fiber=4,
        prep=15,
        cook=25,
        steps=[
            {"step": 1, "text": "Bí đỏ gọt vỏ, cắt miếng nhỏ, hấp chín hoặc xào sơ với hành tây cho thơm."},
            {"step": 2, "text": "Nấu bí đỏ với nước dùng gà hoặc rau củ cho đến khi mềm nhừ."},
            {"step": 3, "text": "Dùng máy xay cầm tay xay nhuyễn mịn ngay trong nồi, sau đó thêm một chút kem tươi (whipping cream) hoặc sữa hạt."},
            {"step": 4, "text": "Nêm muối hồng và một chút bột quế để làm ấm bụng. Dùng kèm với hạt bí rang."},
        ],
        tags=["vitamin-a-rich", "eye-health", "comfort-food"],
        desc="Bí đỏ là nguồn cung cấp Beta-carotene (tiền Vitamin A) dồi dào, đóng vai trò quan trọng trong việc hình thành võng mạc và thị giác cho bé từ trong bụng mẹ."
    ),

    R(
        "Thăn bò áp chảo sốt măng tây",
        "Pan-seared Beef Tenderloin with Asparagus",
        category="Balanced",
        cuisine="western",
        calories=320,
        protein=32,
        carbs=8,
        fat=16,
        fiber=3,
        prep=15,
        cook=10,
        steps=[
            {"step": 1, "text": "Thăn bò nội cắt miếng dày, ướp tiêu đen và chút dầu olive."},
            {"step": 2, "text": "Áp chảo thịt bò trên lửa lớn để khóa nước bên trong, giữ cho thịt mềm mọng (nên ăn chín kỹ đối với mẹ bầu)."},
            {"step": 3, "text": "Măng tây bỏ phần gốc già, chần sơ và áp chảo cùng tỏi."},
            {"step": 4, "text": "Làm sốt từ nước ép măng tây hoặc sốt vang đỏ nhẹ nhàng để giữ trọn vị tinh khiết."},
        ],
        tags=["folic-acid-rich", "iron-boost", "muscle-building"],
        desc="Măng tây là 'vua' của Axit Folic (Vitamin B9), kết hợp với Sắt trong thịt bò nạc tạo nên cặp bài trùng ngăn ngừa dị tật ống thần kinh và thiếu máu."
    ),
    
    R(
        "Cháo bồ câu hạt sen",
        "Pigeon Congee with Lotus Seeds",
        category="Healthy",
        cuisine="vietnamese",
        calories=340,
        protein=28,
        carbs=42,
        fat=10,
        fiber=4,
        prep=20,
        cook=50,
        steps=[
            {"step": 1, "text": "Thịt bồ câu làm sạch, lọc lấy thịt băm nhỏ rồi xào sơ với hành tím và gừng."},
            {"step": 2, "text": "Xương bồ câu dùng để ninh lấy nước dùng ngọt thanh."},
            {"step": 3, "text": "Nấu gạo lứt trắng hoặc yến mạch cùng hạt sen trong nước dùng cho đến khi chín nhừ."},
            {"step": 4, "text": "Cho thịt bồ câu vào nồi cháo, đun sôi lại và nêm muối hồng, tiêu, hành ngò."},
        ],
        tags=["postpartum-healing", "high-protein", "sleep-aid"],
        desc="Thịt bồ câu được xem là 'đại bổ' với lượng đạm cao và ít chất béo xấu, kết hợp hạt sen giúp mẹ ngủ ngon và phục hồi thể trạng thần tốc."
    ),

    R(
        "Salad rau bina và trứng luộc",
        "Spinach & Boiled Egg Salad",
        category="Healthy",
        cuisine="western-fusion",
        calories=210,
        protein=14,
        carbs=9,
        fat=12,
        fiber=5,
        prep=10,
        cook=10,
        steps=[
            {"step": 1, "text": "Rau bina (chân vịt) chọn lá non, rửa sạch và để ráo nước."},
            {"step": 2, "text": "Trứng gà luộc lòng đào hoặc chín tới tùy sở thích, cắt múi cau."},
            {"step": 3, "text": "Trộn rau với dầu olive, giấm táo và một chút hạt mè rang."},
            {"step": 4, "text": "Xếp trứng lên trên và rắc thêm một ít tiêu đen để kích thích vị giác."},
        ],
        tags=["folic-acid-king", "iron-rich", "first-trimester"],
        desc="Rau bina là nguồn cung cấp Axit Folic (Vitamin B9) tự nhiên hàng đầu, cực kỳ thiết yếu trong việc ngăn ngừa dị tật ống thần kinh thai nhi."
    ),
    
    R(
        "Giá đỗ xào thịt bò",
        "Stir-fried Bean Sprouts with Beef",
        category="Healthy",
        cuisine="vietnamese",
        calories=245,
        protein=26,
        carbs=7,
        fat=12,
        fiber=3,
        prep=10,
        cook=5,
        steps=[
            {"step": 1, "text": "Giá đỗ rửa sạch, để ráo nước. Thịt bò nạc thái mỏng, ướp chút gừng và nước tương."},
            {"step": 2, "text": "Xào thịt bò trên lửa lớn thật nhanh tay cho chín tái rồi trút ra đĩa riêng."},
            {"step": 3, "text": "Tiếp tục cho giá đỗ vào xào nhanh trên lửa lớn (khoảng 1-2 phút) để giá giữ được độ giòn và Vitamin E."},
            {"step": 4, "text": "Trộn thịt bò vào lại, đảo đều và tắt bếp ngay. Rắc thêm hành lá và tiêu đen."},
        ],
        tags=["hormone-support", "vitamin-e-rich", "quick-meal"],
        desc="Sự kết hợp giữa Vitamin E trong giá đỗ và Sắt, Kẽm trong thịt bò tạo nên 'cặp bài trùng' hỗ trợ nội tiết tố và sức khỏe sinh sản cực tốt."
    ),

    R(
        "Canh rau ngót nấu thịt bằm",
        "Katuk Soup with Minced Pork",
        category="Balanced",
        cuisine="vietnamese",
        calories=160,
        protein=18,
        carbs=6,
        fat=7,
        fiber=4,
        prep=15,
        cook=10,
        steps=[
            {"step": 1, "text": "Rau ngót tuốt lấy lá, rửa sạch và vò nhẹ để lá mềm hơn khi nấu."},
            {"step": 2, "text": "Thịt heo nạc bằm nhỏ, xào sơ với chút hành tím cho thơm."},
            {"step": 3, "text": "Cho nước vào đun sôi, thả rau ngót vào nấu chín tới."},
            {"step": 4, "text": "Nêm muối hồng và tắt bếp. Dùng nóng để phát huy tác dụng thải độc cơ thể."},
        ],
        tags=["detox", "postpartum-essential", "high-fiber"],
        desc="Rau ngót chứa các hợp chất giúp co bóp tử cung, đẩy sản dịch nhanh sau sinh và cung cấp lượng Vitamin C, Canxi dồi dào cho mẹ."
    ),
    
    R(
        "Cá thu kho gừng tươi",
        "Braised Mackerel with Fresh Ginger",
        category="Balanced",
        cuisine="vietnamese",
        calories=280,
        protein=22,
        carbs=4,
        fat=18,
        fiber=1,
        prep=15,
        cook=25,
        steps=[
            {"step": 1, "text": "Cá thu cắt lát, rửa sạch với muối và rượu trắng để khử tanh."},
            {"step": 2, "text": "Gừng tươi thái sợi dày, hành tím băm nhỏ."},
            {"step": 3, "text": "Xếp gừng xuống đáy nồi, đặt cá lên trên, thêm nước tương Tamari và chút tiêu đen."},
            {"step": 4, "text": "Kho lửa nhỏ cho đến khi nước sốt cạn sệt và thấm đều vào từng thớ cá."},
        ],
        tags=["omega-3-rich", "warming-food", "digestive-support"],
        desc="Cá thu cung cấp lượng chất béo tốt (DHA/EPA) dồi dào, kết hợp với gừng có tính ấm giúp mẹ tránh tình trạng lạnh bụng và hỗ trợ tiêu hóa tốt hơn."
    ),

    R(
        "Chè đậu đỏ hạt sen (Ít đường)",
        "Red Bean & Lotus Seed Medley",
        category="Healthy",
        cuisine="asian-dessert",
        calories=190,
        protein=8,
        carbs=35,
        fat=2,
        fiber=7,
        prep=30,
        cook=40,
        steps=[
            {"step": 1, "text": "Đậu đỏ ngâm nước qua đêm cho nở mềm."},
            {"step": 2, "text": "Ninh đậu đỏ với nước lọc cho đến khi hạt đậu bắt đầu nứt nhẹ."},
            {"step": 3, "text": "Cho hạt sen (tươi hoặc khô đã ngâm) vào nấu cùng cho đến khi cả hai đều chín bùi."},
            {"step": 4, "text": "Dùng đường thốt nốt hoặc cỏ ngọt Stevia với lượng rất ít để tạo vị thanh nhẹ."},
        ],
        tags=["anti-edema", "blood-tonic", "sleep-aid"],
        desc="Đậu đỏ có tác dụng lợi tiểu, giúp mẹ giảm phù nề chân tay hiệu quả, trong khi hạt sen giúp an thần và bổ sung sắt để tái tạo máu huyết."
    ),
    
    R(
        "Nước đậu đen xanh lòng rang",
        "Roasted Black Bean Detox Tea",
        category="Healthy",
        cuisine="vietnamese",
        calories=45,
        protein=2,
        carbs=8,
        fat=0,
        fiber=3,
        prep=15,
        cook=20,
        steps=[
            {"step": 1, "text": "Đậu đen xanh lòng rửa sạch, loại bỏ hạt lép, để ráo nước hoàn toàn."},
            {"step": 2, "text": "Rang đậu trên chảo lửa nhỏ cho đến khi dậy mùi thơm và vỏ đậu hơi nứt nhẹ."},
            {"step": 3, "text": "Đun sôi đậu đã rang với nước lọc trong 15-20 phút, sau đó tắt bếp và ủ thêm 10 phút."},
            {"step": 4, "text": "Lọc lấy nước uống thay nước lọc trong ngày giúp thanh nhiệt và lợi sữa."},
        ],
        tags=["detox-water", "skin-health", "lactation-support"],
        desc="Đậu đen xanh lòng rang giúp thanh lọc gan, làm đẹp da từ bên trong và là bài thuốc dân gian giúp lợi sữa tự nhiên rất hiệu quả cho mẹ sau sinh."
    ),

    R(
        "Yến chưng đường phèn táo đỏ",
        "Bird's Nest Soup with Red Dates",
        category="Healthy",
        cuisine="vietnamese-medicine",
        calories=120,
        protein=10,
        carbs=15,
        fat=0,
        fiber=2,
        prep=30,
        cook=25,
        steps=[
            {"step": 1, "text": "Tổ yến ngâm nước cho nở đều, làm sạch lông và tạp chất nếu có."},
            {"step": 2, "text": "Táo đỏ rửa sạch, có thể ngâm trước hoặc cắt lát để vị ngọt tiết ra dễ hơn."},
            {"step": 3, "text": "Cho yến và táo đỏ vào thố chưng, thêm nước lọc và chưng cách thủy trong 20-25 phút."},
            {"step": 4, "text": "Thêm một chút đường phèn và gừng lát vào cuối cùng, chưng thêm 5 phút rồi tắt bếp."},
        ],
        tags=["premium-recovery", "immunity-boost", "cell-regeneration"],
        desc="Yến sào chứa 18 loại axit amin quý giá giúp tái tạo tế bào, tăng cường sức đề kháng và hồi phục sức khỏe nhanh chóng cho mẹ sau các giai đoạn mất sức."
    ),
    
    # Thực đơn cho người tiểu đường (Diabetes Friendly)
    
    R(
        "Khổ qua xào trứng",
        "Bitter Melon Stir-fried with Eggs",
        category="Keto",
        cuisine="vietnamese",
        calories=185,
        protein=12,
        carbs=6,
        fat=13,
        fiber=3,
        prep=15,
        cook=8,
        steps=[
            {"step": 1, "text": "Khổ qua bỏ ruột, thái lát mỏng. Ngâm nước đá 5 phút để giảm vị đắng và giữ độ giòn."},
            {"step": 2, "text": "Xào thơm hành tím, cho khổ qua vào đảo nhanh tay trên lửa lớn."},
            {"step": 3, "text": "Đánh tan trứng gà, đổ vào chảo khổ qua và đảo nhẹ để trứng bám đều quanh miếng khổ qua."},
            {"step": 4, "text": "Nêm chút muối hồng và tiêu xanh. Tắt bếp khi trứng vừa chín tới để giữ độ mọng."},
        ],
        tags=["blood-sugar-control", "insulin-like-action", "low-carb"],
        desc="Khổ qua chứa Charantin và Polypeptide-p hoạt động tương tự insulin, hỗ trợ hạ đường huyết tự nhiên và thanh nhiệt cơ thể."
    ),

    R(
        "Ức gà sốt cam tươi không đường",
        "Sugar-free Orange Glazed Chicken",
        category="Healthy",
        cuisine="western-fusion",
        calories=240,
        protein=32,
        carbs=10,
        fat=7,
        fiber=1,
        prep=15,
        cook=15,
        steps=[
            {"step": 1, "text": "Ức gà cắt miếng vuông hoặc áp chảo nguyên miếng cho đến khi vàng đều hai mặt."},
            {"step": 2, "text": "Làm sốt: Ép nước cam tươi, bào một ít vỏ cam (zest) để lấy tinh dầu thơm, thêm chút bột tỏi và nước tương Tamari."},
            {"step": 3, "text": "Đun nước sốt cho đến khi sệt lại tự nhiên, sau đó cho gà vào đảo đều để sốt bám một lớp màng bóng mượt."},
            {"step": 4, "text": "Trình bày với vài lát cam tươi và ngò tây lên trên."},
        ],
        tags=["natural-sweetener", "vitamin-c-boost", "sugar-free-glaze"],
        desc="Tận dụng vị ngọt và chua tự nhiên của cam tươi thay thế hoàn toàn cho đường tinh luyện, tạo nên món gà thơm nồng, bắt vị và giàu vitamin C."
    ),
    
    R(
        "Chè đậu xanh đường cỏ ngọt (Stevia)",
        "Low-GI Mung Bean Dessert with Stevia",
        category="Healthy",
        cuisine="vietnamese",
        calories=140,
        protein=8,
        carbs=22,
        fat=1,
        fiber=7,
        prep=20,
        cook=30,
        steps=[
            {"step": 1, "text": "Đậu xanh chọn loại nguyên vỏ, ngâm nước 2-4 tiếng cho mềm."},
            {"step": 2, "text": "Ninh đậu với nước lọc cho đến khi hạt đậu chín mềm nhưng không bị nát vụn."},
            {"step": 3, "text": "Dùng lá cỏ ngọt khô hoặc bột chiết xuất Stevia để tạo vị ngọt thanh mà không chứa calo."},
            {"step": 4, "text": "Thêm một chút gừng giã dập để tăng hương vị và hỗ trợ tiêu hóa. Dùng ấm hoặc lạnh đều ngon."},
        ],
        tags=["sugar-free-dessert", "high-fiber", "detox"],
        desc="Đậu xanh nguyên vỏ cung cấp chất xơ dồi dào, kết hợp với đường Stevia giúp thỏa mãn cơn thèm ngọt mà không làm tăng đường huyết hay gây tích mỡ."
    ),

    R(
        "Cá hồi áp chảo sốt hạt chia",
        "Pan-seared Salmon with Chia Seed Glaze",
        category="Keto",
        cuisine="western-fusion",
        calories=290,
        protein=26,
        carbs=3,
        fat=19,
        fiber=6,
        prep=15,
        cook=12,
        steps=[
            {"step": 1, "text": "Cá hồi phi lê áp chảo với chút dầu olive cho đến khi da giòn và thịt chín tới."},
            {"step": 2, "text": "Làm sốt: Ngâm hạt chia trong nước chanh và chút mật ong (hoặc cỏ ngọt) cho đến khi tạo thành hỗn hợp gel."},
            {"step": 3, "text": "Phết lớp sốt hạt chia lên mặt miếng cá, rắc thêm một chút vỏ chanh bào."},
            {"step": 4, "text": "Dùng kèm với măng tây hoặc bông cải xanh để tối ưu hóa lượng chất xơ."},
        ],
        tags=["insulin-sensitivity", "omega-3-boost", "superfood-glaze"],
        desc="Omega-3 trong cá hồi kết hợp với chất xơ hòa tan (mucilage) trong hạt chia giúp cải thiện độ nhạy insulin và bảo vệ sức khỏe tim mạch."
    ),
    
    R(
        "Bông cải xanh hấp tỏi",
        "Steamed Broccoli with Minced Garlic",
        category="Healthy",
        cuisine="asian",
        calories=85,
        protein=4,
        carbs=9,
        fat=4,
        fiber=5,
        prep=10,
        cook=5,
        steps=[
            {"step": 1, "text": "Bông cải xanh cắt miếng vừa ăn, ngâm nước muối loãng rồi rửa sạch."},
            {"step": 2, "text": "Hấp bông cải xanh trong khoảng 4-5 phút để giữ độ giòn và bảo toàn lượng Sulforaphane."},
            {"step": 3, "text": "Phi thơm tỏi băm với một chút dầu olive, sau đó rưới trực tiếp lên bông cải đã hấp chín."},
            {"step": 4, "text": "Nêm một chút muối hồng hoặc nước tương Tamari để giữ vị thanh đạm."},
        ],
        tags=["vascular-protection", "sulforaphane-boost", "low-calorie"],
        desc="Sulforaphane trong bông cải xanh giúp kích hoạt các enzyme bảo vệ mạch máu, ngăn ngừa tổn thương do đường huyết cao gây ra."
    ),

    R(
        "Salad đậu lăng và ớt chuông",
        "Lentil and Bell Pepper Salad",
        category="Balanced",
        cuisine="western-fusion",
        calories=210,
        protein=12,
        carbs=26,
        fat=6,
        fiber=11,
        prep=15,
        cook=20,
        steps=[
            {"step": 1, "text": "Đậu lăng rửa sạch, luộc chín tới (khoảng 15-20 phút) rồi để ráo và để nguội."},
            {"step": 2, "text": "Ớt chuông đỏ và vàng thái hạt lựu, hành tây tím băm nhỏ."},
            {"step": 3, "text": "Pha sốt: Nước cốt chanh, dầu olive, một chút tiêu đen và ngò tây băm nhỏ."},
            {"step": 4, "text": "Trộn đều đậu lăng, ớt chuông với nước sốt. Có thể thêm một ít hạt hướng dương để tăng độ giòn."},
        ],
        tags=["ultra-low-gi", "plant-protein", "fiber-rich"],
        desc="Đậu lăng có chỉ số GI cực thấp kết hợp với ớt chuông giàu Vitamin C, cung cấp nguồn năng lượng bền bỉ mà không gây áp lực lên Insulin."
    ),
    
    R(
        "Bò xào hoa thiên lý (ít dầu)",
        "Stir-fried Beef with Tonkin Jasmine",
        category="Balanced",
        cuisine="vietnamese",
        calories=260,
        protein=28,
        carbs=8,
        fat=12,
        fiber=4,
        prep=15,
        cook=7,
        steps=[
            {"step": 1, "text": "Thịt bò thăn thái mỏng, ướp với tỏi băm và một chút nước tương Tamari."},
            {"step": 2, "text": "Hoa thiên lý nhặt sạch, rửa nhẹ tay để tránh dập nát, để ráo."},
            {"step": 3, "text": "Xào thịt bò với lửa lớn thật nhanh tay cho vừa chín tới rồi trút ra đĩa."},
            {"step": 4, "text": "Cho thiên lý vào chảo xào nhanh với một chút nước dùng để giữ độ xanh và giòn, sau đó trộn bò vào lại rồi tắt bếp."},
        ],
        tags=["zinc-rich", "fiber-boost", "muscle-recovery"],
        desc="Hoa thiên lý giàu chất xơ kết hợp với thịt bò nạc giàu kẽm giúp kiểm soát tốc độ giải phóng đường vào máu và hỗ trợ giấc ngủ."
    ),

    R(
        "Canh hẹ đậu hũ non",
        "Chive Soup with Silken Tofu",
        category="Healthy",
        cuisine="vietnamese",
        calories=130,
        protein=10,
        carbs=5,
        fat=6,
        fiber=3,
        prep=10,
        cook=8,
        steps=[
            {"step": 1, "text": "Đậu hũ non cắt khối vuông nhỏ. Lá hẹ rửa sạch, cắt khúc."},
            {"step": 2, "text": "Đun sôi nước dùng rau củ hoặc nước lọc với một ít tôm khô băm nhỏ (tùy chọn)."},
            {"step": 3, "text": "Cho đậu hũ non vào nấu sôi lại, sau đó thả lá hẹ vào và tắt bếp ngay để hẹ không bị dai."},
            {"step": 4, "text": "Nêm gia vị tối giản với muối hồng và một chút tiêu trắng."},
        ],
        tags=["blood-pressure-support", "low-fat", "alkalizing"],
        desc="Lá hẹ hỗ trợ giảm mỡ máu và huyết áp, kết hợp với đậu hũ non thanh đạm là món canh lý tưởng cho người tiểu đường và cao huyết áp."
    ),
    
    R(
        "Yến mạch mặn nấu thịt băm và nấm",
        "Savory Oats with Minced Pork & Mushrooms",
        category="Healthy",
        cuisine="asian-fusion",
        calories=290,
        protein=18,
        carbs=32,
        fat=8,
        fiber=7,
        prep=10,
        cook=15,
        steps=[
            {"step": 1, "text": "Yến mạch nguyên cám ngâm nước khoảng 5 phút cho nở mềm."},
            {"step": 2, "text": "Thịt heo nạc băm và nấm hương (hoặc nấm rơm) xào sơ với chút hành tím."},
            {"step": 3, "text": "Cho yến mạch và nước dùng vào nấu cùng hỗn hợp thịt nấm cho đến khi sánh mịn."},
            {"step": 4, "text": "Nêm nước mắm, tiêu và thật nhiều hành ngò. Dùng nóng để cảm nhận vị ngọt tự nhiên."},
        ],
        tags=["beta-glucan", "stable-energy", "low-gi"],
        desc="Yến mạch chứa chất xơ hòa tan Beta-glucan giúp làm chậm quá trình hấp thụ đường và giảm cholesterol, là bữa sáng hoặc bữa phụ lý tưởng cho người tiểu đường."
    ),

    R(
        "Đậu nành Nhật (Edamame) luộc",
        "Boiled Edamame with Sea Salt",
        category="Keto",
        cuisine="japanese",
        calories=120,
        protein=11,
        carbs=9,
        fat=5,
        fiber=5,
        prep=5,
        cook=5,
        steps=[
            {"step": 1, "text": "Đậu nành Nhật rửa sạch, cắt bỏ hai đầu để gia vị dễ thấm (tùy chọn)."},
            {"step": 2, "text": "Đun sôi nước với một chút muối, cho đậu vào luộc trong khoảng 5 phút."},
            {"step": 3, "text": "Vớt ra để ráo, có thể rắc thêm một chút muối hồng hoặc bột ớt nếu thích vị đậm đà."},
            {"step": 4, "text": "Dùng như món ăn nhẹ (snack) hoặc món khai vị."},
        ],
        tags=["complete-protein", "healthy-snack", "iso-flavones"],
        desc="Edamame là nguồn đạm thực vật hoàn chỉnh chứa đủ 9 axit amin thiết yếu, có tỉ lệ Protein/Carbs cực kỳ lý tưởng cho người tập luyện và ăn kiêng."
    ),
    
    R(
        "Tôm cuộn bông cải trắng nướng",
        "Shrimp-wrapped Cauliflower Bites",
        category="Keto",
        cuisine="western-fusion",
        calories=190,
        protein=22,
        carbs=6,
        fat=8,
        fiber=3,
        prep=20,
        cook=15,
        steps=[
            {"step": 1, "text": "Bông cải trắng cắt miếng vừa ăn. Tôm bóc vỏ, bỏ chỉ lưng, để lại đuôi cho đẹp."},
            {"step": 2, "text": "Cuộn tôm quanh miếng bông cải trắng, cố định bằng tăm nếu cần."},
            {"step": 3, "text": "Phết hỗn hợp dầu olive, tỏi băm và lá thơm (parsley) lên bề mặt."},
            {"step": 4, "text": "Nướng trong nồi chiên không dầu ở 180°C trong 12-15 phút cho đến khi tôm hồng hào và bông cải hơi sém cạnh."},
        ],
        tags=["low-carb-bite", "high-protein", "cauliflower-magic"],
        desc="Bông cải trắng thay thế hoàn hảo cho tinh bột, kết hợp với tôm tạo nên món ăn nhẹ bụng, giàu đạm và có chỉ số GI cực thấp."
    ),

    R(
        "Gà nấu lá giang",
        "Chicken Soup with River Leaf (La Giang)",
        category="Healthy",
        cuisine="vietnamese",
        calories=250,
        protein=28,
        carbs=5,
        fat=12,
        fiber=2,
        prep=15,
        cook=20,
        steps=[
            {"step": 1, "text": "Gà ta chặt miếng vừa ăn, chần sơ qua nước sôi để làm sạch."},
            {"step": 2, "text": "Lá giang rửa sạch, vò nhẹ cho hơi nát (bước này giúp tiết ra vị chua tự nhiên)."},
            {"step": 3, "text": "Đun sôi nước, cho gà vào hầm với gừng và hành tím đến khi thịt mềm."},
            {"step": 4, "text": "Thêm lá giang vào, nêm chút muối hồng và tiêu. Vị chua thanh từ lá giang sẽ giúp kích thích vị giác mà không cần dùng đường."},
        ],
        tags=["digestive-aid", "natural-sour", "low-sugar"],
        desc="Vị chua đặc trưng từ saponin trong lá giang không chỉ giúp tiêu hóa tốt hơn mà còn tạo ra hương vị hấp dẫn tự nhiên cho món gà."
    ),
    
    R(
        "Nấm đùi gà kho tiêu xanh",
        "King Oyster Mushrooms Braised with Green Peppercorns",
        category="Healthy",
        cuisine="vietnamese-zen",
        calories=145,
        protein=6,
        carbs=12,
        fat=8,
        fiber=5,
        prep=15,
        cook=15,
        steps=[
            {"step": 1, "text": "Nấm đùi gà rửa sạch, cắt miếng vừa ăn hoặc thái lát dày."},
            {"step": 2, "text": "Tiêu xanh đập dập nhẹ để tiết ra tinh dầu thơm và vị cay nồng."},
            {"step": 3, "text": "Kho nấm với nước tương Tamari, tiêu xanh và một ít nước dừa tươi cho đến khi nước sệt lại."},
            {"step": 4, "text": "Tắt bếp và rắc thêm hành lá. Vị ngọt Umami từ nấm sẽ hòa quyện cùng vị cay của tiêu."},
        ],
        tags=["umami-rich", "metabolism-boost", "plant-fiber"],
        desc="Nấm đùi gà cung cấp chất xơ hòa tan và vị ngọt Umami tự nhiên. Tiêu xanh chứa piperine giúp tăng cường trao đổi chất và hỗ trợ tiêu hóa."
    ),

    R(
        "Salad bơ và hạt bí",
        "Avocado and Pumpkin Seed Salad",
        category="Keto",
        cuisine="western-fusion",
        calories=280,
        protein=9,
        carbs=12,
        fat=24,
        fiber=8,
        prep=10,
        cook=0,
        steps=[
            {"step": 1, "text": "Bơ quả thái lát hoặc cắt khối vuông vừa ăn."},
            {"step": 2, "text": "Hạt bí ngô rang sơ cho thơm và giòn."},
            {"step": 3, "text": "Trộn bơ với các loại rau mầm, rưới nước sốt chanh và dầu olive."},
            {"step": 4, "text": "Rắc hạt bí lên trên cùng để giữ độ giòn. Có thể thêm một ít phô mai Feta nếu thích."},
        ],
        tags=["magnesium-source", "healthy-fats", "low-gi"],
        desc="Magie trong hạt bí đóng vai trò then chốt trong hơn 300 phản ứng enzym, đặc biệt là quá trình chuyển hóa glucose và cải thiện độ nhạy insulin."
    ),
    
    R(
        "Sữa hạnh nhân không đường tự làm",
        "Homemade Unsweetened Almond Milk",
        category="Healthy",
        cuisine="beverage",
        calories=60,
        protein=2,
        carbs=1,
        fat=5,
        fiber=1,
        prep=15,
        cook=0,
        steps=[
            {"step": 1, "text": "Hạnh nhân sống ngâm nước qua đêm (8-12 tiếng) sau đó bóc vỏ lụa."},
            {"step": 2, "text": "Xay mịn hạnh nhân với nước lọc theo tỉ lệ 1 hạt : 3 nước."},
            {"step": 3, "text": "Lọc qua túi vải hoặc khăn sạch để lấy nước sữa tinh khiết."},
            {"step": 4, "text": "Có thể thêm một chút vani nguyên chất hoặc muối hồng để tăng hương vị. Bảo quản trong ngăn mát 2-3 ngày."},
        ],
        tags=["low-carb-milk", "vitamin-e-rich", "dairy-free"],
        desc="Giải pháp thay thế sữa bò hoàn hảo với lượng Carbs cực thấp và dồi dào Vitamin E, hỗ trợ sức khỏe làn da và tim mạch."
    ),

    R(
        "Cá thu hấp lá quế",
        "Steamed Mackerel with Basil & Cinnamon Leaves",
        category="Balanced",
        cuisine="asian-fusion",
        calories=270,
        protein=24,
        carbs=3,
        fat=18,
        fiber=1,
        prep=15,
        cook=12,
        steps=[
            {"step": 1, "text": "Cá thu cắt lát, rửa sạch với rượu trắng và gừng để khử mùi."},
            {"step": 2, "text": "Lót lá quế (hoặc húng quế/quế tây) dưới đáy đĩa và phủ lên trên mặt cá."},
            {"step": 3, "text": "Hấp cách thủy cá trong khoảng 12 phút. Tinh dầu từ lá quế sẽ thấm sâu vào từng thớ thịt cá."},
            {"step": 4, "text": "Dùng kèm với nước tương Tamari và gừng thái sợi."},
        ],
        tags=["blood-sugar-aid", "omega-3", "aromatic-healing"],
        desc="Lá quế chứa các hợp chất giúp cải thiện độ nhạy insulin và giảm mức đường huyết đói, kết hợp với Omega-3 trong cá thu tạo nên bữa ăn bảo vệ mạch máu."
    ),
    
    R(
        "Canh bí xanh nấu tôm tươi",
        "Winter Melon Soup with Shrimp",
        category="Healthy",
        cuisine="vietnamese",
        calories=140,
        protein=15,
        carbs=8,
        fat=3,
        fiber=4,
        prep=15,
        cook=10,
        steps=[
            {"step": 1, "text": "Bí xanh (bí đao) gọt vỏ, bỏ ruột, thái miếng vừa ăn hoặc băm nhỏ."},
            {"step": 2, "text": "Tôm tươi lột vỏ, bỏ chỉ lưng, giã nhẹ với một chút hành tím."},
            {"step": 3, "text": "Đun sôi nước, cho tôm vào nấu đến khi nước ngọt, sau đó cho bí xanh vào."},
            {"step": 4, "text": "Nấu đến khi bí vừa trong lại, nêm muối hồng và hành ngò. Tắt bếp ngay để giữ độ giòn của bí."},
        ],
        tags=["detox", "low-calorie", "cooling-food"],
        desc="Bí xanh có tính mát và cực kỳ ít calo, giúp thanh lọc cơ thể và hỗ trợ đào thải độc tố qua hệ bài tiết."
    ),

    R(
        "Bắp bò luộc chấm mù tạt",
        "Boiled Beef Shank with Mustard Dipping Sauce",
        category="Balanced",
        cuisine="fusion",
        calories=280,
        protein=32,
        carbs=4,
        fat=14,
        fiber=1,
        prep=15,
        cook=45,
        steps=[
            {"step": 1, "text": "Bắp bò cuộn chặt, luộc cùng gừng, hành tây và một ít muối cho đến khi chín mềm."},
            {"step": 2, "text": "Vớt ra để nguội hẳn rồi thái lát mỏng để giữ được độ giòn của gân bò."},
            {"step": 3, "text": "Pha nước chấm: Mù tạt (Wasabi hoặc Yellow Mustard) trộn với nước tương Tamari và một chút nước cốt chanh."},
            {"step": 4, "text": "Dùng kèm với rau thơm hoặc dưa chuột để tăng độ tươi mát."},
        ],
        tags=["high-protein", "insulin-friendly", "metabolism-kick"],
        desc="Bắp bò cung cấp protein chất lượng cao. Mù tạt không đường chứa các hợp chất giúp kích thích trao đổi chất mà không gây ảnh hưởng đến mức insulin."
    ),
    
    R(
        "Trứng hấp nấm hương",
        "Steamed Eggs with Shiitake Mushrooms",
        category="Healthy",
        cuisine="asian-fusion",
        calories=155,
        protein=13,
        carbs=4,
        fat=10,
        fiber=2,
        prep=10,
        cook=15,
        steps=[
            {"step": 1, "text": "Đánh tan trứng gà với một ít nước dùng rau củ hoặc nước lọc để trứng sau khi hấp được mềm mịn."},
            {"step": 2, "text": "Nấm hương khô ngâm nở, thái nhỏ hoặc băm nhuyễn rồi trộn đều vào trứng."},
            {"step": 3, "text": "Lọc hỗn hợp qua rây để loại bỏ bọt khí, giúp bề mặt trứng mịn như bánh pudding."},
            {"step": 4, "text": "Hấp cách thủy ở lửa nhỏ trong khoảng 12-15 phút. Dùng nóng để cảm nhận vị ngọt thanh từ nấm."},
        ],
        tags=["easy-digestion", "low-gi", "umami-flavor"],
        desc="Món ăn có kết cấu mềm mại, dễ hấp thụ, cung cấp protein chất lượng cao và polysaccharides từ nấm giúp ổn định đường huyết và tăng cường miễn dịch."
    ),

    R(
        "Sinh tố xanh (Cải xoăn, dưa chuột, táo xanh)",
        "Green Glow Smoothie (Kale, Cucumber, Green Apple)",
        category="Cleanse",
        cuisine="beverage",
        calories=110,
        protein=3,
        carbs=22,
        fat=1,
        fiber=6,
        prep=10,
        cook=0,
        steps=[
            {"step": 1, "text": "Cải xoăn (Kale) bỏ cuống cứng, dưa chuột và táo xanh rửa sạch, cắt miếng nhỏ."},
            {"step": 2, "text": "Cho tất cả nguyên liệu vào máy xay cùng một ít nước lọc hoặc nước dừa tươi."},
            {"step": 3, "text": "Xay đến khi hỗn hợp nhuyễn mịn hoàn toàn."},
            {"step": 4, "text": "Uống ngay để giữ trọn vẹn vitamin và enzyme tự nhiên. Táo xanh giúp tạo vị chua ngọt nhẹ mà không làm tăng nhanh đường huyết."},
        ],
        tags=["micronutrient-rich", "low-gi-fruit", "alkalizing"],
        desc="Đồ uống giàu chất diệp lục và vi chất. Táo xanh có hàm lượng đường thấp hơn táo đỏ, kết hợp với rau xanh giúp kiềm hóa cơ thể và hỗ trợ tiêu hóa."
    ),
    
    # Thực đơn Ketogenic (Keto Diet)

    R(
        "Cá hồi sốt bơ tỏi",
        "Garlic Butter Salmon",
        category="Keto",
        cuisine="western",
        calories=350,
        protein=24,
        fat=28,
        carbs=2,
        fiber=0,
        prep=10,
        cook=12,
        steps=[
            {"step": 1, "text": "Cá hồi phi lê thấm khô, ướp chút muối hồng và tiêu đen."},
            {"step": 2, "text": "Áp chảo cá hồi với dầu olive cho đến khi vàng đều hai mặt."},
            {"step": 3, "text": "Cho bơ lạt (unsalted butter) và tỏi băm vào chảo, rưới bơ nóng liên tục lên miếng cá để thấm vị."},
            {"step": 4, "text": "Vắt thêm một chút chanh vàng để cân bằng độ béo. Dùng kèm với măng tây áp chảo."},
        ],
        tags=["keto-staple", "omega-3", "healthy-fats"],
        desc="Sự kết hợp giữa chất béo không bão hòa (Omega-3) từ cá và chất béo bão hòa từ bơ lạt cung cấp nguồn năng lượng bền bỉ cho người theo chế độ Keto."
    ),

    R(
        "Ba chỉ heo nướng giòn da",
        "Crispy Roasted Pork Belly",
        category="Keto",
        cuisine="vietnamese",
        calories=420,
        protein=18,
        fat=38,
        carbs=1,
        fiber=0,
        prep=20,
        cook=60,
        steps=[
            {"step": 1, "text": "Lựa phần ba chỉ có tỉ lệ mỡ-thịt cân bằng. Luộc sơ phần da và dùng kim đâm đều mặt da để khi nướng được giòn."},
            {"step": 2, "text": "Ướp mặt thịt với ngũ vị hương, muối và tiêu. Mặt da phết một lớp giấm và muối mỏng."},
            {"step": 3, "text": "Nướng trong nồi chiên không dầu hoặc lò nướng ở 180°C cho đến khi thịt chín, sau đó tăng lên 200°C để da nổ giòn."},
            {"step": 4, "text": "Thái miếng vừa ăn, dùng kèm với dưa leo và các loại rau sống để chống ngấy."},
        ],
        tags=["high-fat", "zero-carb", "keto-power"],
        desc="Một món ăn 'thần thánh' cho người theo Keto. Hàm lượng chất béo cao từ ba chỉ giúp cơ thể dễ dàng duy trì trạng thái Ketosis (đốt mỡ làm năng lượng)."
    ),
    
    R(
        "Trứng cuộn phô mai béo ngậy",
        "Keto Cheesy Omelette",
        category="Keto",
        cuisine="western",
        calories=320,
        protein=18,
        fat=26,
        carbs=2,
        fiber=0,
        prep=5,
        cook=10,
        steps=[
            {"step": 1, "text": "Đánh tan trứng gà với một chút kem tươi (heavy cream) để tăng độ béo và mềm mịn."},
            {"step": 2, "text": "Làm nóng chảo với bơ lạt, đổ trứng vào dàn đều."},
            {"step": 3, "text": "Khi mặt trứng vừa se lại, rắc thật nhiều phô mai Cheddar hoặc Mozzarella bào sợi vào giữa."},
            {"step": 4, "text": "Cuộn trứng lại khéo léo để phô mai bên trong tan chảy. Dùng nóng."},
        ],
        tags=["keto-breakfast", "high-fat", "quick-meal"],
        desc="Sự kết hợp hoàn hảo giữa protein từ trứng và chất béo bão hòa từ phô mai, giúp bạn no lâu và tràn đầy năng lượng."
    ),

    R(
        "Bò bít tết sốt bơ trứng (Hollandaise)",
        "Steak with Hollandaise Sauce",
        category="Keto",
        cuisine="french-style",
        calories=510,
        protein=30,
        fat=42,
        carbs=3,
        fiber=1,
        prep=20,
        cook=15,
        steps=[
            {"step": 1, "text": "Thịt thăn bò áp chảo với bơ và tỏi đến độ chín mong muốn."},
            {"step": 2, "text": "Làm sốt Hollandaise: Đánh lòng đỏ trứng với nước cốt chanh cách thủy, sau đó rót từ từ bơ lạt đun chảy vào, khuấy đều tay đến khi sốt bông mịn."},
            {"step": 3, "text": "Rưới một lượng lớn sốt Hollandaise lên miếng bít tết."},
            {"step": 4, "text": "Dùng kèm với vài cọng măng tây hoặc bông cải xanh chần."},
        ],
        tags=["luxury-keto", "high-fat-fuel", "gourmet"],
        desc="Sốt Hollandaise là 'vua' của các loại sốt Keto, cung cấp lượng chất béo cực lớn từ lòng đỏ trứng và bơ để duy trì trạng thái Ketosis sâu."
    ),
    
    R(
        "Gà chiên bơ tỏi không bột",
        "Crispy Garlic Butter Chicken (No Flour)",
        category="Keto",
        cuisine="asian-fusion",
        calories=380,
        protein=26,
        fat=30,
        carbs=1,
        fiber=0,
        prep=15,
        cook=20,
        steps=[
            {"step": 1, "text": "Dùng cánh gà hoặc đùi gà để nguyên da. Thấm thật khô bề mặt da gà."},
            {"step": 2, "text": "Chiên gà trong dầu nóng hoặc nồi chiên không dầu ở nhiệt độ cao (200°C) để mỡ dưới da tiết ra và làm da giòn rụm mà không cần bột."},
            {"step": 3, "text": "Đun chảy bơ lạt với thật nhiều tỏi băm, thêm chút muối hồng và tiêu."},
            {"step": 4, "text": "Cho gà đã chiên giòn vào đảo đều với sốt bơ tỏi. Dùng kèm vài lát dưa leo."},
        ],
        tags=["flourless-crispy", "high-fat-skin", "keto-comfort-food"],
        desc="Tận dụng chính lớp da gà làm vỏ bọc giòn tan, kết hợp với bơ lạt giúp tối ưu hóa lượng chất béo nạp vào cơ thể mà vẫn giữ mức Carbs gần bằng 0."
    ),

    R(
        "Xà lách cuộn thịt băm sốt Mayonnaise",
        "Lettuce Wraps with Creamy Mayo Pork",
        category="Keto",
        cuisine="fusion",
        calories=310,
        protein=18,
        fat=25,
        carbs=4,
        fiber=2,
        prep=15,
        cook=10,
        steps=[
            {"step": 1, "text": "Thịt heo ba chỉ băm nhỏ, xào chín với hành tây thái hạt lựu và một chút nước tương Tamari."},
            {"step": 2, "text": "Để thịt nguội bớt, sau đó trộn đều với một lượng lớn sốt Mayonnaise (loại không đường) để tạo kết cấu béo ngậy."},
            {"step": 3, "text": "Dùng lá xà lách mỡ hoặc xà lách Roman làm vỏ cuốn."},
            {"step": 4, "text": "Đặt thịt băm vào giữa, có thể thêm vài lát bơ sáp lên trên để tăng chỉ số Fat."},
        ],
        tags=["creamy-keto", "low-carb-wrap", "quick-lunch"],
        desc="Sốt Mayonnaise đóng vai trò là 'bánh đà' năng lượng cho người theo Keto, giúp đẩy tỉ lệ chất béo lên cao nhất để duy trì trạng thái đốt mỡ."
    ),
    
    R(
        "Súp lơ trắng xào thịt ba chỉ",
        "Stir-fried Cauliflower with Pork Belly",
        category="Keto",
        cuisine="asian-fusion",
        calories=390,
        protein=16,
        fat=35,
        carbs=7,
        fiber=3,
        prep=10,
        cook=12,
        steps=[
            {"step": 1, "text": "Thịt ba chỉ thái miếng mỏng vừa ăn. Súp lơ trắng cắt bông nhỏ, rửa sạch."},
            {"step": 2, "text": "Cho ba chỉ vào chảo nóng, áp chảo cho đến khi thịt vàng đều và tiết ra lượng mỡ tự nhiên dồi dào."},
            {"step": 3, "text": "Cho súp lơ trắng vào xào trực tiếp với mỡ heo trong chảo. Súp lơ sẽ đóng vai trò như một 'miếng bọt biển' hấp thụ toàn bộ vị béo và dưỡng chất từ mỡ."},
            {"step": 4, "text": "Nêm nước tương Tamari và thật nhiều hành lá. Xào đến khi súp lơ vừa chín tới nhưng vẫn giữ được độ giòn."},
        ],
        tags=["fat-absorption", "pork-fat-flavor", "keto-dinner"],
        desc="Súp lơ trắng có cấu trúc đặc biệt giúp hấp thụ mỡ tiết ra từ ba chỉ, tạo nên món ăn giàu năng lượng, đúng chuẩn tỉ lệ Keto mà không cần thêm dầu ăn ngoài."
    ),

    R(
        "Trứng ốp la bơ quả (Avocado)",
        "Avocado Egg Boats / Sunny-side up with Avocado",
        category="Keto",
        cuisine="western",
        calories=310,
        protein=14,
        fat=26,
        carbs=4,
        fiber=7,
        prep=5,
        cook=10,
        steps=[
            {"step": 1, "text": "Bơ sáp chín tới, bổ đôi, bỏ hạt. Có thể khoét bớt một chút ruột bơ để tạo khoảng trống cho trứng."},
            {"step": 2, "text": "Đập một quả trứng gà vào giữa lòng nửa quả bơ (hoặc ốp la trứng riêng rồi đặt lên lát bơ tươi)."},
            {"step": 3, "text": "Nếu nướng: Cho vào nồi chiên không dầu ở 180°C trong 8-10 phút đến khi lòng trắng đông lại."},
            {"step": 4, "text": "Rắc muối hồng, tiêu đen và một chút ớt bột lên trên. Dùng muỗng xúc ăn trực tiếp để tận hưởng vị béo ngậy tan chảy."},
        ],
        tags=["superfood-fat", "keto-breakfast", "high-fiber-fat"],
        desc="Bơ là 'trái cây vàng' trong Keto nhờ acid oleic (chất béo đơn không bão hòa) giúp bảo vệ tim mạch và cung cấp lượng kali dồi dào, ngăn ngừa hiện tượng 'Keto flu'."
    ),
    
    R(
        "Cá thu kho nước cốt dừa đặc",
        "Braised Mackerel in Thick Coconut Cream",
        category="Keto",
        cuisine="vietnamese-south",
        calories=410,
        protein=22,
        fat=35,
        carbs=5,
        fiber=1,
        prep=15,
        cook=20,
        steps=[
            {"step": 1, "text": "Cá thu cắt lát, rửa sạch với gừng và rượu để khử tanh, sau đó thấm thật khô."},
            {"step": 2, "text": "Dùng nước cốt dừa nguyên chất (loại đậm đặc lấy từ lần vắt đầu tiên)."},
            {"step": 3, "text": "Kho cá với nước cốt dừa, nước tương Tamari và thật nhiều hành tím, ớt hiểm ở lửa nhỏ."},
            {"step": 4, "text": "Đun đến khi nước cốt dừa quánh lại, bao phủ một lớp màng béo ngậy lên miếng cá. Vị béo của dừa sẽ trung hòa vị đậm của cá thu."},
        ],
        tags=["mcts-rich", "high-fat-braise", "keto-seafood"],
        desc="Nước cốt dừa nguyên chất rất giàu chất béo trung tính chuỗi trung bình (MCTs), giúp gan chuyển hóa nhanh thành năng lượng Ketone, cực kỳ hiệu quả cho người ăn Keto."
    ),

    R(
        "Tôm xào măng tây sốt kem (Creamy Shrimp)",
        "Creamy Garlic Shrimp with Asparagus",
        category="Keto",
        cuisine="western-fusion",
        calories=340,
        protein=24,
        fat=26,
        carbs=6,
        fiber=3,
        prep=15,
        cook=10,
        steps=[
            {"step": 1, "text": "Tôm bóc vỏ, bỏ chỉ lưng. Măng tây cắt khúc vừa ăn, chần sơ qua nước sôi."},
            {"step": 2, "text": "Xào tôm với bơ và tỏi băm cho đến khi tôm chuyển sang màu hồng."},
            {"step": 3, "text": "Cho Heavy Cream (hoặc Whipping Cream không đường) vào chảo, hạ lửa nhỏ và khuấy nhẹ cho đến khi sốt hơi sệt lại."},
            {"step": 4, "text": "Cho măng tây vào đảo đều với sốt kem, rắc thêm một chút phô mai bột (Parmesan) và tiêu đen trước khi tắt bếp."},
        ],
        tags=["creamy-sauce", "high-fat-protein", "low-carb-luxury"],
        desc="Sử dụng kem béo (Heavy cream) không chỉ tạo nên hương vị sang trọng mà còn là cách đơn giản nhất để tăng lượng Fat nạp vào, giúp duy trì Ketosis bền bỉ."
    ),
    
    R(
        "Salad nấm áp chảo và hạt óc chó",
        "Pan-seared Mushroom & Walnut Salad",
        category="Keto",
        cuisine="western-fusion",
        calories=285,
        protein=8,
        fat=26,
        carbs=5,
        fiber=4,
        prep=10,
        cook=10,
        steps=[
            {"step": 1, "text": "Nấm đùi gà hoặc nấm mỡ thái lát, áp chảo với bơ tỏi cho đến khi sém vàng và thơm nồng."},
            {"step": 2, "text": "Hạt óc chó bẻ nhỏ, rang sơ trên chảo nóng để kích hoạt tinh dầu và độ giòn."},
            {"step": 3, "text": "Trộn nấm với các loại rau mầm, rưới nước sốt gồm dầu olive, giấm táo và muối hồng."},
            {"step": 4, "text": "Rắc hạt óc chó lên trên cùng. Hạt óc chó cung cấp chất béo chất lượng cao (ALA) mà không chứa tinh bột."},
        ],
        tags=["omega-3-fat", "no-carb-crunch", "keto-salad"],
        desc="Sự kết hợp giữa chất béo thực vật từ hạt óc chó và vị ngọt umami của nấm áp chảo bơ, tạo nên món salad giàu năng lượng và nhẹ bụng."
    ),

    R(
        "Mướp đắng nhồi thịt mỡ hấp",
        "Steamed Bitter Melon stuffed with Fatty Pork",
        category="Keto",
        cuisine="vietnamese",
        calories=320,
        protein=16,
        fat=28,
        carbs=6,
        fiber=3,
        prep=20,
        cook=25,
        steps=[
            {"step": 1, "text": "Mướp đắng cắt khúc, bỏ ruột. Ngâm nước muối loãng để giảm vị đắng nếu cần."},
            {"step": 2, "text": "Nhân thịt: Dùng thịt vai sấn hoặc ba chỉ băm nhỏ (tỉ lệ mỡ cao), trộn cùng mộc nhĩ, hành tím và tiêu."},
            {"step": 3, "text": "Nhồi thịt chặt vào lòng mướp đắng, đem hấp cách thủy trong khoảng 20-25 phút."},
            {"step": 4, "text": "Khi hấp, mỡ từ thịt sẽ tan chảy và thấm vào lớp vỏ mướp đắng, tạo vị béo ngậy đặc trưng. Dùng kèm nước tương Tamari."},
        ],
        tags=["high-fat-stuffing", "bitter-melon-keto", "blood-sugar-friendly"],
        desc="Phiên bản Keto của món ăn truyền thống, ưu tiên phần thịt béo để đảm bảo tỉ lệ Fat/Protein lý tưởng giúp duy trì trạng thái Ketosis lâu dài."
    ),
    
    R(
        "Thăn heo cuộn phô mai nướng",
        "Pork Tenderloin Cheese Rolls",
        category="Keto",
        cuisine="western-fusion",
        calories=380,
        protein=28,
        fat=28,
        carbs=1,
        fiber=0,
        prep=15,
        cook=20,
        steps=[
            {"step": 1, "text": "Thăn heo thái lát mỏng, dùng búa dần cho thịt thật mềm và dàn mỏng."},
            {"step": 2, "text": "Đặt một lát phô mai (Cheddar hoặc Mozzarella) vào giữa miếng thịt rồi cuộn chặt lại."},
            {"step": 3, "text": "Phết một lớp bơ tỏi và lá thơm bên ngoài cuộn thịt."},
            {"step": 4, "text": "Nướng trong nồi chiên không dầu ở 180°C trong 15-18 phút. Khi chín, phô mai sẽ chảy ra hòa quyện cùng nước thịt."},
        ],
        tags=["high-fat-protein", "zero-carb", "cheese-lover"],
        desc="Sự kết hợp giữa đạm nạc từ thăn heo và chất béo đậm đặc từ phô mai tạo nên một bữa ăn giàu năng lượng, giúp duy trì cảm giác no lâu mà không làm tăng đường huyết."
    ),

    R(
        "Cơm súp lơ trắng chiên trứng và mỡ lợn",
        "Cauliflower Fried Rice with Lard & Eggs",
        category="Keto",
        cuisine="vietnamese-keto",
        calories=310,
        protein=12,
        fat=26,
        carbs=8,
        fiber=4,
        prep=15,
        cook=10,
        steps=[
            {"step": 1, "text": "Súp lơ trắng băm nhỏ hoặc xay vụn như hạt cơm, thấm thật khô nước."},
            {"step": 2, "text": "Dùng mỡ lợn (Lard) thắng từ tóp mỡ để chiên súp lơ. Mỡ lợn giúp hạt 'cơm' súp lơ bóng mượt và thơm ngậy."},
            {"step": 3, "text": "Đánh tan trứng gà rồi đổ vào chảo, đảo nhanh tay để trứng bám đều quanh các hạt súp lơ."},
            {"step": 4, "text": "Thêm tóp mỡ giòn, hành lá và tiêu đen. Đây là món thay thế cơm trắng hoàn hảo cho người ăn Keto."},
        ],
        tags=["animal-fat-boost", "keto-rice-substitute", "comfort-food"],
        desc="Sử dụng mỡ lợn thay cho dầu thực vật giúp món ăn đậm đà vị truyền thống và cung cấp lượng chất béo bão hòa lành mạnh cần thiết để cơ thể vận hành trạng thái Ketosis."
    ),
    
    R(
        "Ức gà bọc da nướng",
        "Skin-on Chicken Breast Roast",
        category="Keto",
        cuisine="western-fusion",
        calories=340,
        protein=30,
        fat=22,
        carbs=0,
        fiber=0,
        prep=15,
        cook=25,
        steps=[
            {"step": 1, "text": "Ức gà giữ nguyên lớp da bao quanh. Khía nhẹ mặt da để gia vị thấm sâu."},
            {"step": 2, "text": "Ướp gà với muối hồng, tiêu đen và lá hương thảo (Rosemary)."},
            {"step": 3, "text": "Nướng trong lò hoặc nồi chiên không dầu ở 180°C. Ban đầu úp mặt da xuống, sau đó lật ngược lại để da nổ giòn."},
            {"step": 4, "text": "Lớp mỡ dưới da sẽ tan chảy, thấm ngược vào phần thịt ức giúp gà mềm mọng, không bị khô như cách nấu thông thường."},
        ],
        tags=["fat-encapsulation", "high-protein-fat", "juicy-chicken"],
        desc="Khác với Eat Clean, Keto tận dụng lớp da gà để cung cấp chất béo và giữ cho ức gà luôn ẩm mượt, tạo nên một nguồn năng lượng bền bỉ."
    ),

    R(
        "Cà tím nướng mỡ hành và lạc rang",
        "Grilled Eggplant with Scallion Oil & Peanuts",
        category="Keto",
        cuisine="vietnamese",
        calories=210,
        protein=4,
        fat=18,
        carbs=11,
        fiber=6,
        prep=10,
        cook=15,
        steps=[
            {"step": 1, "text": "Cà tím để nguyên quả, nướng trên lửa than hoặc lò nướng cho đến khi vỏ cháy xém và ruột chín mềm."},
            {"step": 2, "text": "Lột vỏ cà tím, dùng nĩa tước dọc thân quả cà."},
            {"step": 3, "text": "Làm mỡ hành: Đun nóng mỡ lợn hoặc dầu olive, dội trực tiếp vào hành lá thái nhỏ."},
            {"step": 4, "text": "Rưới mỡ hành lên cà tím và rắc thật nhiều lạc rang giã dập để tăng độ béo và mùi thơm."},
        ],
        tags=["plant-fat-combo", "fiber-rich", "vietnamese-keto"],
        desc="Cà tím có khả năng hấp thụ chất béo cực tốt. Khi kết hợp với mỡ hành và lạc rang, nó trở thành món ăn phụ hoàn hảo để đẩy tỉ lệ Fat lên cao."
    ),
    
    R(
        "Cá ngừ đại dương trộn sốt Mayonnaise và hành tây",
        "Tuna Mayo Salad with Onions",
        category="Keto",
        cuisine="western-fusion",
        calories=310,
        protein=24,
        fat=22,
        carbs=3,
        fiber=1,
        prep=10,
        cook=0,
        steps=[
            {"step": 1, "text": "Cá ngừ ngâm dầu (hoặc cá ngừ tươi áp chảo thái hạt lựu) để ráo."},
            {"step": 2, "text": "Hành tây tím thái hạt lựu nhỏ, ngâm nước đá để giảm vị hăng."},
            {"step": 3, "text": "Trộn cá ngừ, hành tây với một lượng lớn sốt Mayonnaise không đường và một ít tiêu đen."},
            {"step": 4, "text": "Dùng kèm với lá xà lách hoặc dưa leo lát mỏng để tăng độ giòn mát."},
        ],
        tags=["high-fat-salad", "omega-3", "no-cook-meal"],
        desc="Món salad lạnh cực kỳ tiện lợi, cung cấp nguồn chất béo bão hòa từ Mayonnaise và đạm chất lượng cao từ cá ngừ, giúp duy trì Ketosis ngay cả khi bận rộn."
    ),

    R(
        "Sườn heo nướng muối ớt không mật ong",
        "Spicy Salt Grilled Pork Ribs (Sugar-free)",
        category="Keto",
        cuisine="vietnamese",
        calories=450,
        protein=22,
        fat=38,
        carbs=1,
        fiber=1,
        prep=15,
        cook=35,
        steps=[
            {"step": 1, "text": "Sườn bẹ heo chặt miếng vừa ăn, thấm khô."},
            {"step": 2, "text": "Ướp sườn với muối hồng, ớt băm, tỏi băm và một lượng lớn dầu Olive (để giữ độ ẩm vì không có đường/mật ong)."},
            {"step": 3, "text": "Nướng trong nồi chiên không dầu ở 180°C trong 25-30 phút cho đến khi sườn cháy cạnh thơm nồng."},
            {"step": 4, "text": "Vắt thêm một chút chanh tươi trước khi ăn để làm nổi bật vị cay mặn mà không cần chất tạo ngọt."},
        ],
        tags=["zero-sugar-grill", "high-fat-ribs", "keto-bbq"],
        desc="Bằng cách loại bỏ mật ong và các loại sốt ướp công nghiệp, món sườn này giúp bạn tận hưởng trọn vẹn vị béo của thịt heo và chất béo tốt từ dầu Olive mà không lo bị tăng đường huyết."
    ),
    
    R(
        "Thăn bò cuộn măng tây nướng bơ",
        "Butter-Glazed Beef Wrapped Asparagus",
        category="Keto",
        cuisine="western-fusion",
        calories=360,
        protein=26,
        fat=28,
        carbs=4,
        fiber=2,
        prep=15,
        cook=12,
        steps=[
            {"step": 1, "text": "Thịt thăn bò thái lát mỏng, to bản. Măng tây cắt bỏ phần gốc già."},
            {"step": 2, "text": "Đặt măng tây vào giữa miếng bò, cuộn chặt tay và cố định bằng tăm."},
            {"step": 3, "text": "Đun chảy bơ lạt với tỏi băm và lá thyme, sau đó phết đều lên các cuộn bò."},
            {"step": 4, "text": "Nướng ở 190°C trong 10-12 phút. Bơ sẽ thấm sâu vào thịt bò và làm măng tây giòn ngọt."},
        ],
        tags=["luxury-keto", "high-protein-fat", "gourmet-dinner"],
        desc="Sự kết hợp giữa đạm đỏ chất lượng cao và chất béo bão hòa từ bơ lạt, mang lại bữa tối sang trọng và tràn đầy năng lượng."
    ),

    R(
        "Cà phê béo (Bulletproof Coffee)",
        "Bulletproof Coffee (Keto Coffee)",
        category="Keto",
        cuisine="beverage",
        calories=250,
        protein=1,
        fat=27,
        carbs=0,
        fiber=0,
        prep=5,
        cook=0,
        steps=[
            {"step": 1, "text": "Pha 1 tách cà phê đen nguyên chất nóng (khoảng 200-250ml)."},
            {"step": 2, "text": "Cho cà phê vào máy xay cùng 1 thìa canh bơ lạt (grass-fed butter) và 1 thìa canh dầu dừa (hoặc dầu MCT)."},
            {"step": 3, "text": "Xay ở tốc độ cao trong 20-30 giây cho đến khi hỗn hợp sủi bọt mịn như một ly Latte."},
            {"step": 4, "text": "Thưởng thức ngay khi còn nóng. Đồ uống này giúp cung cấp năng lượng tức thì cho não bộ và dập tắt cảm giác đói."},
        ],
        tags=["mental-clarity", "mct-fuel", "fat-bomb-drink"],
        desc="Đồ uống kinh điển của người ăn Keto. Sự kết hợp giữa Caffeine và chất béo chuỗi trung bình (MCTs) giúp tinh thần tỉnh táo cực độ mà không gây sụt giảm năng lượng giữa chừng."
    ),
    
    # Giải độc và Thanh lọc (Detox & Glow)
    
    R(
        "Salad cầu vồng ngũ sắc",
        "Rainbow Phytonutrient Salad",
        category="Cleanse",
        cuisine="global",
        calories=180,
        protein=4,
        fat=12,
        carbs=18,
        fiber=8,
        prep=20,
        cook=0,
        steps=[
            {"step": 1, "text": "Sơ chế: Bắp cải tím thái sợi, ớt chuông đỏ thái thanh, cà rốt bào sợi, xà lách xanh cắt miếng, ngô ngọt luộc sơ."},
            {"step": 2, "text": "Sắp xếp các nguyên liệu theo từng dải màu sắc để tạo hiệu ứng thị giác mạnh mẽ."},
            {"step": 3, "text": "Pha sốt: Dầu olive, nước cốt chanh, một chút mù tạt vàng và tiêu đen."},
            {"step": 4, "text": "Trộn đều ngay trước khi ăn để giữ độ giòn và bảo toàn tối đa các vitamin nhạy cảm với nhiệt."},
        ],
        tags=["phytonutrients", "anti-inflammatory", "fiber-bomb"],
        desc="Sự kết hợp của 5 nhóm màu sắc cung cấp đầy đủ các hợp chất thực vật (Phytonutrients) giúp bảo vệ tế bào và tăng cường hệ miễn dịch."
    ),

    R(
        "Súp củ dền và gừng tươi",
        "Detox Beetroot & Ginger Soup",
        category="Healthy",
        cuisine="western-style",
        calories=145,
        protein=3,
        fat=5,
        carbs=22,
        fiber=5,
        prep=15,
        cook=30,
        steps=[
            {"step": 1, "text": "Củ dền và khoai tây gọt vỏ, cắt khối vuông nhỏ. Gừng tươi băm nhuyễn."},
            {"step": 2, "text": "Xào thơm gừng với một ít dầu olive, sau đó cho củ dền và khoai tây vào đảo đều."},
            {"step": 3, "text": "Thêm nước dùng rau củ và hầm đến khi các loại củ mềm nhừ."},
            {"step": 4, "text": "Dùng máy xay cầm tay xay mịn hỗn hợp ngay trong nồi. Thêm một chút nước cốt dừa hoặc sữa hạnh nhân để tạo độ béo nhẹ."},
        ],
        tags=["liver-detox", "blood-circulation", "warming-soup"],
        desc="Củ dền giàu Betalain hỗ trợ giải độc gan, kết hợp với gừng giúp làm ấm cơ thể, kích thích tiêu hóa và thúc đẩy tuần hoàn máu."
    ),
    
    R(
        "Nước Detox Chanh Bạc Hà Dưa Chuột",
        "Classic Detox Infused Water",
        category="Cleanse",
        cuisine="beverage",
        calories=10,
        protein=0,
        fat=0,
        carbs=2,
        fiber=1,
        prep=10,
        cook=0,
        steps=[
            {"step": 1, "text": "Rửa sạch chanh, dưa chuột và lá bạc hà bằng nước muối loãng."},
            {"step": 2, "text": "Thái lát mỏng chanh và dưa chuột, lá bạc hà vò nhẹ để tiết ra tinh dầu."},
            {"step": 3, "text": "Cho tất cả nguyên liệu vào bình thủy tinh lớn, thêm 1.5 - 2 lít nước lọc."},
            {"step": 4, "text": "Để trong ngăn mát tủ lạnh ít nhất 2-4 tiếng trước khi uống để các hoạt chất thẩm thấu hoàn toàn."},
        ],
        tags=["hydration", "alkalizing", "daily-detox"],
        desc="Thức uống đơn giản nhưng mạnh mẽ giúp thúc đẩy quá trình đào thải độc tố, hỗ trợ tiêu hóa và giữ cho làn da luôn căng mọng."
    ),

    R(
        "Sinh tố xanh 'Glowing Green'",
        "Glowing Green Smoothie (GGS)",
        category="Cleanse",
        cuisine="beverage",
        calories=120,
        protein=4,
        fat=1,
        carbs=25,
        fiber=7,
        prep=10,
        cook=0,
        steps=[
            {"step": 1, "text": "Cải bó xôi (spinach) rửa sạch, táo xanh và dưa chuột cắt miếng nhỏ."},
            {"step": 2, "text": "Cho rau và quả vào máy xay, thêm một chút nước lọc và nước cốt chanh tươi."},
            {"step": 3, "text": "Xay ở tốc độ cao cho đến khi hỗn hợp thật mịn và đồng nhất."},
            {"step": 4, "text": "Uống ngay khi vừa xay xong để bảo toàn các enzyme sống và lượng Vitamin C dồi dào."},
        ],
        tags=["beauty-food", "rich-in-enzymes", "liquid-nutrients"],
        desc="Công thức nổi tiếng giúp trẻ hóa làn da từ bên trong nhờ lượng chất diệp lục (chlorophyll) cực cao và các enzyme hỗ trợ tái tạo tế bào."
    ),
    
    R(
        "Canh rong biển đậu hũ non",
        "Seaweed Soup with Silken Tofu",
        category="Cleanse",
        cuisine="asian",
        calories=115,
        protein=9,
        carbs=6,
        fat=4,
        fiber=3,
        prep=15,
        cook=10,
        steps=[
            {"step": 1, "text": "Rong biển khô ngâm nước cho nở đều, rửa sạch và cắt khúc vừa ăn."},
            {"step": 2, "text": "Đậu hũ non cắt khối vuông nhỏ. Gừng thái sợi để khử mùi tanh của rong biển."},
            {"step": 3, "text": "Đun sôi nước dùng rau củ, cho rong biển và gừng vào nấu sôi khoảng 5 phút."},
            {"step": 4, "text": "Cho đậu hũ non vào, nêm muối hồng và nước tương Tamari, tắt bếp ngay để đậu không bị nát."},
        ],
        tags=["iodine-rich", "blood-purifier", "alkalizing"],
        desc="Rong biển giàu I-ốt và các khoáng chất biển sâu giúp hỗ trợ tuyến giáp và thanh lọc các kim loại nặng trong máu."
    ),

    R(
        "Bông cải xanh hấp sốt chanh leo",
        "Steamed Broccoli with Passion Fruit Glaze",
        category="Healthy",
        cuisine="western-fusion",
        calories=130,
        protein=4,
        carbs=14,
        fat=5,
        fiber=6,
        prep=10,
        cook=7,
        steps=[
            {"step": 1, "text": "Bông cải xanh cắt miếng, hấp cách thủy trong 5 phút để giữ độ giòn và hoạt chất Sulforaphane."},
            {"step": 2, "text": "Làm sốt: Lấy cốt chanh leo, hòa cùng một chút mật ong (hoặc cỏ ngọt) và dầu olive."},
            {"step": 3, "text": "Đun nhẹ hỗn hợp sốt cho hơi sệt lại (không đun sôi quá lâu)."},
            {"step": 4, "text": "Rưới sốt chanh leo lên bông cải xanh đã hấp chín. Vị chua thanh giúp kích thích vị giác và tăng hấp thụ vi chất."},
        ],
        tags=["sulforaphane", "vitamin-c-boost", "liver-support"],
        desc="Sulforaphane trong bông cải xanh kết hợp với Vitamin C từ chanh leo tạo nên một lá chắn giải độc mạnh mẽ cho gan và tế bào."
    ),
    
    R(
        "Salad hạt lanh và quả bơ",
        "Flaxseed & Avocado Gut-Cleanse Salad",
        category="Keto",
        cuisine="western-fusion",
        calories=295,
        protein=6,
        fat=25,
        carbs=12,
        fiber=10,
        prep=10,
        cook=0,
        steps=[
            {"step": 1, "text": "Hạt lanh nên xay vỡ nhẹ ngay trước khi dùng để cơ thể dễ hấp thụ Omega-3."},
            {"step": 2, "text": "Bơ sáp thái lát mỏng hoặc khối vuông vừa ăn."},
            {"step": 3, "text": "Trộn bơ với rau bina (spinach) và hạt lanh đã xay."},
            {"step": 4, "text": "Sốt trộn: Dầu olive, nước cốt chanh và một chút muối hồng. Hạt lanh sẽ tạo độ bùi và độ nhầy nhẹ rất tốt cho đại tràng."},
        ],
        tags=["omega-3-alfa", "colon-health", "high-fiber"],
        desc="Hạt lanh là nguồn cung cấp chất xơ hòa tan và không hòa tan dồi dào, giúp làm sạch đại tràng và cung cấp chất béo Omega-3 (ALA) kháng viêm."
    ),

    R(
        "Súp cà rốt và nghệ tươi",
        "Anti-Inflammatory Carrot & Turmeric Soup",
        category="Healthy",
        cuisine="western-style",
        calories=155,
        protein=3,
        fat=6,
        carbs=24,
        fiber=6,
        prep=15,
        cook=25,
        steps=[
            {"step": 1, "text": "Cà rốt gọt vỏ, thái khoanh. Nghệ tươi giã nhuyễn hoặc dùng bột nghệ nguyên chất."},
            {"step": 2, "text": "Xào hành tây và nghệ với dầu olive cho dậy mùi thơm."},
            {"step": 3, "text": "Cho cà rốt vào hầm cùng nước dùng rau củ đến khi chín mềm."},
            {"step": 4, "text": "Xay mịn súp, thêm một chút tiêu đen (giúp tăng hấp thụ Curcumin trong nghệ) và dùng nóng."},
        ],
        tags=["curcumin-boost", "skin-health", "anti-inflammatory"],
        desc="Curcumin trong nghệ kết hợp với Beta-carotene trong cà rốt tạo thành bộ đôi kháng viêm và tái tạo làn da mạnh mẽ từ cấp độ tế bào."
    ),
    
    R(
        "Nước ép cần tây nguyên chất",
        "Pure Celery Juice",
        category="Cleanse",
        cuisine="beverage",
        calories=45,
        protein=2,
        fat=0,
        carbs=9,
        fiber=4,
        prep=10,
        cook=0,
        steps=[
            {"step": 1, "text": "Cần tây chọn loại bẹ lớn, rửa sạch từng kẽ lá dưới vòi nước chảy để loại bỏ hoàn toàn bụi bẩn."},
            {"step": 2, "text": "Cắt cần tây thành từng đoạn vừa với miệng máy ép."},
            {"step": 3, "text": "Ép lấy nước nguyên chất, không thêm nước lọc hay đường để bảo toàn các muối cụm natri (sodium cluster salts)."},
            {"step": 4, "text": "Uống ngay khi bụng rỗng vào buổi sáng để đạt hiệu quả thanh lọc và cân bằng pH dạ dày tốt nhất."},
        ],
        tags=["alkalizing", "gastric-health", "morning-detox"],
        desc="Nước ép cần tây chứa các muối khoáng đặc biệt giúp phục hồi nồng độ acid hydrochloric trong dạ dày, giảm tình trạng đầy hơi và kháng viêm mạnh mẽ."
    ),

    R(
        "Chè dưỡng nhan ít đường",
        "Beauty Collagen Dessert Soup (Peach Gum & Red Dates)",
        category="Healthy",
        cuisine="asian-traditional",
        calories=120,
        protein=3,
        fat=1,
        carbs=28,
        fiber=5,
        prep=720,
        cook=45,
        steps=[
            {"step": 1, "text": "Nhựa đào, bồ mễ và tuyết yến ngâm nước ít nhất 12-15 tiếng cho nở hoàn toàn, loại bỏ tạp chất."},
            {"step": 2, "text": "Nấu táo đỏ và kỷ tử với nước lọc trong 20 phút để lấy vị ngọt tự nhiên."},
            {"step": 3, "text": "Cho nhựa đào, bồ mễ vào nấu thêm 15 phút. Cuối cùng cho tuyết yến vào đun sôi thêm 5 phút (tránh nấu lâu tuyết yến sẽ tan thành nước)."},
            {"step": 4, "text": "Dùng đường phèn rất ít hoặc thay bằng cỏ ngọt Stevia. Dùng nóng hoặc lạnh đều hỗ trợ làm đẹp da rất tốt."},
        ],
        tags=["collagen-boost", "anti-aging", "traditional-medicine"],
        desc="Sự kết hợp của các loại thảo dược quý giúp bổ sung độ ẩm cho tế bào, thúc đẩy quá trình sản sinh collagen tự nhiên và làm dịu tinh thần."
    ),
    
    R(
        "Gỏi cuốn chay rau mầm và bún gạo lứt",
        "Sprouted Bean & Brown Rice Paper Rolls",
        category="Cleanse",
        cuisine="vietnamese",
        calories=165,
        protein=5,
        fat=3,
        carbs=28,
        fiber=6,
        prep=20,
        cook=10,
        steps=[
            {"step": 1, "text": "Bún gạo lứt luộc chín, xả nước lạnh để giữ độ dai. Rau mầm rửa sạch, để ráo."},
            {"step": 2, "text": "Chuẩn bị thêm đậu hũ thái sợi áp chảo hoặc nấm xào để tăng protein."},
            {"step": 3, "text": "Làm ướt bánh tráng, xếp rau mầm, bún gạo lứt và các loại rau thơm (húng quế, xà lách) vào rồi cuộn chặt tay."},
            {"step": 4, "text": "Pha nước chấm tương đậu phộng hoặc nước tương tỏi ớt ít đường để dùng kèm."},
        ],
        tags=["living-enzymes", "complex-carbs", "light-meal"],
        desc="Rau mầm chứa hàm lượng enzyme sống cực cao giúp hỗ trợ tiêu hóa mạnh mẽ, kết hợp với tinh bột chậm từ gạo lứt tạo nên bữa ăn lành mạnh, không gây đầy bụng."
    ),

    R(
        "Bí ngòi xào tỏi và hạt mè",
        "Stir-fried Zucchini with Garlic & Sesame Seeds",
        category="Healthy",
        cuisine="asian-fusion",
        calories=95,
        protein=3,
        fat=6,
        carbs=8,
        fiber=3,
        prep=10,
        cook=7,
        steps=[
            {"step": 1, "text": "Bí ngòi rửa sạch, thái lát mỏng hoặc cắt sợi dài tùy ý."},
            {"step": 2, "text": "Phi thơm tỏi băm với một chút dầu olive hoặc dầu mè."},
            {"step": 3, "text": "Cho bí ngòi vào xào nhanh trên lửa lớn để giữ được độ giòn và lượng nước tự nhiên."},
            {"step": 4, "text": "Tắt bếp, rắc thật nhiều hạt mè rang (vừng) lên trên để tăng hương vị và bổ sung chất béo tốt."},
        ],
        tags=["hydration-food", "vitamin-e-boost", "quick-side-dish"],
        desc="Bí ngòi cung cấp lượng nước dồi dào cho tế bào, trong khi hạt mè bổ sung Vitamin E và các khoáng chất giúp da dẻ mịn màng."
    ),
    
    R(
        "Canh khổ qua nấu nấm thanh đạm",
        "Bitter Melon & Mushroom Clear Soup",
        category="Cleanse",
        cuisine="vietnamese",
        calories=110,
        protein=6,
        carbs=12,
        fat=2,
        fiber=5,
        prep=15,
        cook=15,
        steps=[
            {"step": 1, "text": "Khổ qua bỏ ruột, thái lát mỏng. Nấm (nấm rơm hoặc nấm kim châm) rửa sạch."},
            {"step": 2, "text": "Đun sôi nước dùng rau củ, cho khổ qua vào nấu trước khoảng 5 phút."},
            {"step": 3, "text": "Cho nấm vào nấu cùng, nêm muối hồng và một chút hành ngò."},
            {"step": 4, "text": "Tắt bếp ngay khi khổ qua vừa chín tới để giữ được màu xanh và vị đắng thanh đặc trưng."},
        ],
        tags=["liver-detox", "cooling-soup", "low-calorie"],
        desc="Sự kết hợp giữa khổ qua giúp thanh nhiệt gan và nấm giàu vi chất giúp bồi bổ cơ thể mà không gây áp lực cho hệ tiêu hóa."
    ),

    R(
        "Yến mạch ngâm qua đêm (Overnight Oats) với quả mọng",
        "Overnight Oats with Mixed Berries",
        category="Healthy",
        cuisine="western",
        calories=280,
        protein=10,
        carbs=42,
        fat=7,
        fiber=11,
        prep=5,
        cook=0,
        steps=[
            {"step": 1, "text": "Cho yến mạch cán dẹt vào hũ thủy tinh, thêm sữa hạnh nhân hoặc sữa đậu nành không đường."},
            {"step": 2, "text": "Thêm một thìa hạt chia để tăng lượng chất xơ và tạo độ kết dính."},
            {"step": 3, "text": "Lên trên cùng là các loại quả mọng (việt quất, dâu tây) và một ít hạt hạnh nhân lát."},
            {"step": 4, "text": "Đậy kín nắp và để trong ngăn mát tủ lạnh qua đêm (6-8 tiếng). Sáng hôm sau trộn đều và thưởng thức."},
        ],
        tags=["high-fiber", "soluble-fiber", "gut-health"],
        desc="Yến mạch ngâm qua đêm giữ trọn vẹn chất xơ hòa tan Beta-glucan, giúp nuôi dưỡng vi khuẩn có lợi trong đường ruột và nhuận tràng hiệu quả."
    ),
    
    R(
        "Súp lơ trắng nghiền tỏi (Cauliflower Mash)",
        "Garlic Cauliflower Mash",
        category="Keto",
        cuisine="western",
        calories=110,
        protein=4,
        fat=7,
        carbs=9,
        fiber=4,
        prep=10,
        cook=15,
        steps=[
            {"step": 1, "text": "Súp lơ trắng cắt nhỏ, hấp chín mềm cùng với vài tép tỏi tươi."},
            {"step": 2, "text": "Cho súp lơ và tỏi đã hấp vào máy xay (hoặc dùng dụng cụ nghiền thủ công)."},
            {"step": 3, "text": "Thêm một chút bơ lạt hoặc sữa hạnh nhân không đường để tạo độ ngậy mượt."},
            {"step": 4, "text": "Nêm muối hồng và tiêu trắng. Dùng thay thế hoàn toàn cho khoai tây nghiền trong các bữa ăn tối."},
        ],
        tags=["potato-substitute", "low-gi", "antioxidant-rich"],
        desc="Súp lơ trắng nghiền cung cấp kết cấu tương tự khoai tây nhưng với lượng Carbs cực thấp và chứa nhiều hợp chất chống oxy hóa giúp bảo vệ tế bào."
    ),

    R(
        "Nước đậu đen xanh lòng rang",
        "Roasted Black Bean Tea",
        category="Cleanse",
        cuisine="vietnamese",
        calories=45,
        protein=2,
        fat=1,
        carbs=8,
        fiber=3,
        prep=15,
        cook=20,
        steps=[
            {"step": 1, "text": "Đậu đen xanh lòng rửa sạch, loại bỏ hạt lép, để ráo nước."},
            {"step": 2, "text": "Rang đậu trên lửa nhỏ cho đến khi dậy mùi thơm và vỏ đậu hơi nứt nhẹ."},
            {"step": 3, "text": "Đun sôi đậu rang với nước lọc trong 15 phút, sau đó ủ thêm 10 phút để dưỡng chất tiết ra hết."},
            {"step": 4, "text": "Lọc lấy nước uống trong ngày. Có thể uống nóng hoặc để mát để hỗ trợ giải độc gan và giảm mỡ."},
        ],
        tags=["traditional-detox", "liver-support", "weight-loss-aid"],
        desc="Nước đậu đen xanh lòng rang là bài thuốc dân gian giúp thanh nhiệt, giải độc và hỗ trợ quá trình chuyển hóa mỡ thừa hiệu quả."
    ),
    
    R(
        "Cà chua bi trộn giấm táo và mật ong",
        "Cherry Tomato Salad with Apple Cider Vinaigrette",
        category="Healthy",
        cuisine="western-fusion",
        calories=125,
        protein=2,
        fat=5,
        carbs=18,
        fiber=3,
        prep=10,
        cook=0,
        steps=[
            {"step": 1, "text": "Cà chua bi rửa sạch, bổ đôi để dưỡng chất dễ thấm thấu."},
            {"step": 2, "text": "Pha sốt: 2 muỗng giấm táo hữu cơ, 1 muỗng mật ong rừng và một chút muối hồng."},
            {"step": 3, "text": "Trộn đều cà chua với nước sốt, có thể thêm vài lá húng tây (basil) để tăng hương vị."},
            {"step": 4, "text": "Để thấm trong 5-10 phút trước khi dùng. Giấm táo giúp kích thích tiêu hóa và làm sạch đường ruột."},
        ],
        tags=["skin-protection", "lycopene-boost", "gut-health"],
        desc="Lycopene trong cà chua là chất chống oxy hóa mạnh giúp bảo vệ cấu trúc da, kết hợp với giấm táo giúp cân bằng hệ vi sinh đường ruột."
    ),

    R(
        "Măng tây nướng tỏi và tiêu",
        "Garlic Roasted Asparagus",
        category="Keto",
        cuisine="western",
        calories=140,
        protein=4,
        fat=9,
        carbs=6,
        fiber=4,
        prep=10,
        cook=12,
        steps=[
            {"step": 1, "text": "Măng tây rửa sạch, cắt bỏ phần gốc già và cứng."},
            {"step": 2, "text": "Trộn măng tây với dầu olive, tỏi băm nhuyễn và tiêu đen."},
            {"step": 3, "text": "Nướng trong lò hoặc nồi chiên không dầu ở 190°C trong khoảng 10-12 phút cho đến khi vừa chín tới."},
            {"step": 4, "text": "Dùng ngay khi còn nóng. Măng tây có tác dụng lợi tiểu tự nhiên rất tốt."},
        ],
        tags=["diuretic-aid", "kidney-support", "low-carb-veggie"],
        desc="Măng tây chứa asparagine giúp kích thích thận đào thải nước và muối dư thừa, giảm tình trạng tích nước và hỗ trợ ổn định huyết áp."
    ),
    
    R(
        "Trà Kombucha trái cây tươi",
        "Fruit Infused Kombucha",
        category="Cleanse",
        cuisine="beverage",
        calories=60,
        protein=0,
        fat=0,
        carbs=14,
        fiber=1,
        prep=10,
        cook=0,
        steps=[
            {"step": 1, "text": "Sử dụng nước trà Kombucha đã lên men F1 chuẩn vị chua thanh."},
            {"step": 2, "text": "Trái cây tươi (dâu tây, vải, hoặc xoài) cắt nhỏ cho vào bình thủy tinh."},
            {"step": 3, "text": "Rót Kombucha vào, đậy kín nắp và để lên men lần 2 (F2) trong khoảng 12-24 giờ ở nhiệt độ phòng để tạo gas tự nhiên."},
            {"step": 4, "text": "Lọc bỏ xác quả hoặc để nguyên, ướp lạnh trước khi uống để giải khát và bổ sung lợi khuẩn."},
        ],
        tags=["probiotics", "gut-health", "living-beverage"],
        desc="Kombucha là nguồn cung cấp Probiotics dồi dào, giúp cân bằng hệ vi sinh đường ruột, hỗ trợ miễn dịch và làm sạch hệ tiêu hóa."
    ),

    R(
        "Canh mướp nấu lạc giã",
        "Luffa Soup with Crushed Peanuts",
        category="Healthy",
        cuisine="vietnamese",
        calories=185,
        protein=6,
        fat=12,
        carbs=15,
        fiber=4,
        prep=15,
        cook=10,
        steps=[
            {"step": 1, "text": "Lạc nhân ngâm nước cho mềm, sau đó giã dập để tiết ra sữa lạc béo bùi."},
            {"step": 2, "text": "Mướp hương gọt vỏ, thái miếng vừa ăn."},
            {"step": 3, "text": "Đun sôi nước, cho lạc giã vào nấu trước cho đến khi nước canh hơi đục màu sữa và thơm mùi lạc."},
            {"step": 4, "text": "Cho mướp vào nấu chín tới, nêm muối hồng và hành lá. Vị béo của lạc hòa quyện với vị ngọt của mướp rất hấp dẫn."},
        ],
        tags=["plant-based-fat", "skin-beauty", "cooling-soup"],
        desc="Mướp có tính mát giúp thanh nhiệt, kết hợp với vitamin E và chất béo tốt trong lạc giúp da dẻ mịn màng và hồng hào."
    ),
    
    # Thực đơn tiết kiệm/Sinh viên (Budget Friendly)
    
    R(
        "Trứng rán ngải cứu",
        "Mugwort Omelet",
        category="Healthy",
        cuisine="vietnamese",
        calories=155,
        protein=12,
        fat=10,
        carbs=3,
        fiber=2,
        prep=10,
        cook=10,
        steps=[
            {"step": 1, "text": "Ngải cứu chọn lá non, rửa sạch, thái nhỏ."},
            {"step": 2, "text": "Đập trứng vào tô, cho ngải cứu vào đánh tan cùng chút nước mắm và tiêu."},
            {"step": 3, "text": "Làm nóng chảo với một ít dầu, đổ hỗn hợp vào chiên vàng đều hai mặt."},
            {"step": 4, "text": "Dùng nóng để cảm nhận vị đắng nhẹ đặc trưng và hương thơm của dược liệu."},
        ],
        tags=["blood-tonic", "traditional-medicine", "low-cost"],
        desc="Món ăn bài thuốc giúp bổ máu, điều hòa khí huyết và giảm đau đầu, cực kỳ tiết kiệm nhưng mang lại giá trị sức khỏe lớn."
    ),

    R(
        "Đậu hũ sốt cà chua",
        "Tofu in Tomato Sauce",
        category="Healthy",
        cuisine="vietnamese",
        calories=190,
        protein=14,
        fat=11,
        carbs=9,
        fiber=3,
        prep=10,
        cook=15,
        steps=[
            {"step": 1, "text": "Đậu hũ thái khối vuông, có thể chiên sơ hoặc để trắng tùy sở thích."},
            {"step": 2, "text": "Cà chua băm nhỏ, xào với hành tím cho đến khi chín nhừ thành sốt."},
            {"step": 3, "text": "Cho đậu hũ vào rim cùng sốt cà chua, thêm chút nước và gia vị, đậy nắp để đậu thấm vị."},
            {"step": 4, "text": "Rắc hành lá và tiêu lên trên. Món ăn này giàu đạm thực vật và Lycopene rất tốt cho tim mạch."},
        ],
        tags=["plant-protein", "lycopene-source", "classic-dish"],
        desc="Món ăn kinh điển của mọi gia đình Việt, cung cấp đạm lành mạnh và chất chống oxy hóa với chi phí nguyên liệu chỉ vài ngàn đồng."
    ),
    
    R(
        "Lạc rang muối",
        "Roasted Salty Peanuts",
        category="Healthy",
        cuisine="vietnamese",
        calories=250,
        protein=11,
        fat=21,
        carbs=6,
        fiber=4,
        prep=5,
        cook=10,
        steps=[
            {"step": 1, "text": "Lạc chọn hạt đều, bỏ hạt hỏng."},
            {"step": 2, "text": "Rang lạc trên lửa nhỏ, đảo đều tay cho đến khi hạt chín vàng thơm và lớp vỏ lụa nứt nhẹ."},
            {"step": 3, "text": "Thêm một chút dầu ăn để tạo độ bóng, sau đó tắt bếp."},
            {"step": 4, "text": "Rắc muối hồng hoặc muối biển, xóc đều khi lạc còn nóng. Để nguội và bảo quản trong hũ kín."},
        ],
        tags=["long-storage", "plant-fat", "convenient-snack"],
        desc="Nguồn cung cấp chất béo và đạm thực vật bền bỉ, cực kỳ tiện lợi cho việc tích trữ và bổ sung năng lượng nhanh."
    ),

    R(
        "Rau muống xào tỏi",
        "Stir-fried Morning Glory with Garlic",
        category="Healthy",
        cuisine="vietnamese",
        calories=120,
        protein=3,
        fat=8,
        carbs=5,
        fiber=3,
        prep=10,
        cook=5,
        steps=[
            {"step": 1, "text": "Rau muống nhặt sạch, rửa nhiều lần, để ráo."},
            {"step": 2, "text": "Tỏi băm nhỏ, phi thơm với dầu hoặc mỡ cho đến khi ngả vàng."},
            {"step": 3, "text": "Cho rau muống vào xào nhanh tay trên lửa lớn để rau giữ được độ xanh và giòn."},
            {"step": 4, "text": "Nêm gia vị vừa ăn, tắt bếp ngay để bảo toàn chất xơ và sắt."},
        ],
        tags=["iron-rich", "high-fiber", "classic-veggie"],
        desc="Loại rau quốc dân giàu sắt và chất xơ, giúp hỗ trợ tiêu hóa và bổ máu hiệu quả."
    ),
    
    R(
        "Trứng chưng cà chua truyền thống",
        "Traditional Scrambled Eggs with Tomatoes",
        category="Healthy",
        cuisine="vietnamese",
        calories=170,
        protein=13,
        fat=11,
        carbs=5,
        fiber=1,
        prep=5,
        cook=7,
        steps=[
            {"step": 1, "text": "Cà chua rửa sạch, thái múi cau hoặc băm nhỏ. Hành tím băm nhuyễn."},
            {"step": 2, "text": "Phi thơm hành với một chút dầu, cho cà chua vào xào đến khi chín nhừ."},
            {"step": 3, "text": "Đập trứng vào chảo, nêm gia vị và đảo đều tay cho đến khi trứng quyện vào cà chua và đặc lại theo ý muốn."},
            {"step": 4, "text": "Rắc hành lá lên trên. Dùng kèm cơm nóng là ngon nhất."},
        ],
        tags=["quick-meal", "budget-friendly", "lycopene-boost"],
        desc="Món ăn nhanh gọn, cung cấp đạm và chất chống oxy hóa Lycopene, hoàn hảo cho những ngày bận rộn."
    ),

    R(
        "Đậu hũ luộc chấm mắm tôm/tương",
        "Boiled Tofu with Fermented Shrimp Paste",
        category="Cleanse",
        cuisine="vietnamese",
        calories=145,
        protein=15,
        fat=8,
        carbs=3,
        fiber=1,
        prep=5,
        cook=5,
        steps=[
            {"step": 1, "text": "Đậu hũ trắng rửa nhẹ qua nước sạch, cắt miếng vừa ăn."},
            {"step": 2, "text": "Đun sôi nước, cho đậu vào luộc khoảng 3-5 phút cho nóng rồi vớt ra ráo nước."},
            {"step": 3, "text": "Pha nước chấm: Mắm tôm đánh sủi bọt với chanh, đường, ớt hoặc dùng tương bần nguyên chất."},
            {"step": 4, "text": "Món ăn giữ nguyên vị ngọt thanh của đậu hũ và không chứa dầu mỡ."},
        ],
        tags=["oil-free", "pure-protein", "eco-friendly-cooking"],
        desc="Cách chế biến giữ trọn vẹn tinh túy của đậu nành, ít calo và tiết kiệm tối đa nhiên liệu."
    ),
    
    R(
        "Canh trứng nấu cà chua (Canh mây)",
        "Egg Drop Tomato Soup",
        category="Healthy",
        cuisine="vietnamese",
        calories=110,
        protein=8,
        fat=7,
        carbs=4,
        fiber=1,
        prep=5,
        cook=5,
        steps=[
            {"step": 1, "text": "Xào cà chua với hành tím cho chín mềm để lấy màu tự nhiên."},
            {"step": 2, "text": "Đổ nước vào đun sôi, nêm gia vị vừa ăn."},
            {"step": 3, "text": "Đánh tan trứng, vừa đổ từ từ vào nồi nước đang sôi vừa khuấy nhẹ để tạo vân mây."},
            {"step": 4, "text": "Tắt bếp, rắc hành lá và tiêu. Món canh này cực kỳ ấm bụng và dễ tiêu hóa."},
        ],
        tags=["comfort-food", "ultra-low-cost", "quick-soup"],
        desc="Món canh huyền thoại giúp bổ sung dinh dưỡng tức thì với chi phí cực thấp."
    ),

    R(
        "Gan gà/lợn xào hành tây",
        "Sautéed Liver with Onions",
        category="Healthy",
        cuisine="vietnamese",
        calories=210,
        protein=18,
        fat=12,
        carbs=7,
        fiber=2,
        prep=15,
        cook=8,
        steps=[
            {"step": 1, "text": "Gan thái lát, ngâm sữa tươi 15 phút để khử mùi và độc tố, sau đó rửa sạch."},
            {"step": 2, "text": "Phi thơm tỏi, cho gan vào xào trên lửa lớn để gan chín đều mà không bị khô."},
            {"step": 3, "text": "Cho hành tây thái múi cau vào đảo cùng cho đến khi hành vừa chín tái."},
            {"step": 4, "text": "Thêm nhiều hạt tiêu để tăng hương vị. Gan cung cấp lượng sắt và vitamin A khổng lồ."},
        ],
        tags=["iron-rich", "vitamin-a-boost", "organ-meat"],
        desc="Nguồn bổ máu từ nội tạng sạch với giá thành rẻ hơn nhiều so với thịt nạc."
    ),
    
    R(
        "Cá nục/Cá trích kho trà xanh",
        "Braised Sardines with Green Tea Leaves",
        category="Healthy",
        cuisine="vietnamese",
        calories=240,
        protein=21,
        fat=14,
        carbs=2,
        fiber=1,
        prep=15,
        cook=40,
        steps=[
            {"step": 1, "text": "Cá làm sạch, để ráo. Lá trà xanh rửa sạch, vò nhẹ."},
            {"step": 2, "text": "Lót một lớp lá trà và gừng lát dưới đáy nồi để chống cháy và khử tanh."},
            {"step": 3, "text": "Xếp cá lên trên, nêm nước mắm, tiêu và nước màu vừa ăn."},
            {"step": 4, "text": "Kho lửa nhỏ cho đến khi nước cạn gần hết. Axit tannic trong trà giúp xương cá mềm và thịt chắc hơn."},
        ],
        tags=["omega-3-rich", "anti-inflammatory", "budget-seafood"],
        desc="Cá biển nhỏ giàu chất béo tốt, kết hợp trà xanh tạo nên món ăn bổ dưỡng cho tim mạch và não bộ."
    ),

    R(
        "Tép riu rang lá chanh",
        "Crispy Tiny Shrimp with Lime Leaves",
        category="Healthy",
        cuisine="vietnamese",
        calories=160,
        protein=18,
        fat=9,
        carbs=1,
        fiber=1,
        prep=10,
        cook=10,
        steps=[
            {"step": 1, "text": "Tép riu rửa sạch bằng nước muối loãng, nhặt bỏ tạp chất, để thật ráo."},
            {"step": 2, "text": "Cho tép vào chảo khô, rang đến khi tép cạn nước và chuyển màu hồng."},
            {"step": 3, "text": "Thêm dầu ăn, nước mắm, đường và hành tím băm, đảo đến khi tép khô giòn và thấm vị."},
            {"step": 4, "text": "Tắt bếp, rắc lá chanh thái sợi nhỏ vào đảo đều. Ăn cả vỏ giúp cung cấp lượng canxi cực lớn."},
        ],
        tags=["calcium-boost", "high-protein", "traditional-vietnamese"],
        desc="Món ăn dân dã, rẻ tiền nhưng là nguồn canxi tự nhiên tốt nhất cho xương khớp."
    ),
    
    R(
        "Rau khoai lang xào tỏi",
        "Stir-fried Sweet Potato Leaves with Garlic",
        category="Healthy",
        cuisine="vietnamese",
        calories=110,
        protein=3,
        fat=8,
        carbs=6,
        fiber=4,
        prep=10,
        cook=5,
        steps=[
            {"step": 1, "text": "Rau lang nhặt lấy lá và ngọn non, rửa sạch."},
            {"step": 2, "text": "Chần sơ rau qua nước sôi có chút muối để rau xanh và bớt vị chát, vớt ra để ráo."},
            {"step": 3, "text": "Phi thơm tỏi băm với dầu, cho rau vào xào nhanh tay trên lửa lớn."},
            {"step": 4, "text": "Nêm gia vị vừa ăn. Rau lang cực tốt cho việc nhuận tràng và làm sạch đường ruột."},
        ],
        tags=["digestive-support", "low-cost", "traditional-green"],
        desc="Món rau dân dã, rẻ tiền nhưng được coi là 'sâm nam' nhờ khả năng giải độc và hỗ trợ tiêu hóa tuyệt vời."
    ),

    R(
        "Nộm bắp cải giòn tan",
        "Crunchy Cabbage Salad",
        category="Cleanse",
        cuisine="vietnamese",
        calories=140,
        protein=4,
        fat=7,
        carbs=16,
        fiber=5,
        prep=15,
        cook=0,
        steps=[
            {"step": 1, "text": "Bắp cải tím hoặc trắng thái sợi thật mỏng, cà rốt bào sợi."},
            {"step": 2, "text": "Pha nước trộn: Giấm táo, đường (hoặc cỏ ngọt), nước mắm và tỏi ớt băm."},
            {"step": 3, "text": "Trộn đều rau củ với nước sốt, để thấm trong 5-10 phút."},
            {"step": 4, "text": "Rắc lạc rang và rau thơm lên trên. Bắp cải giàu Vitamin C giúp tăng cường đề kháng hiệu quả."},
        ],
        tags=["vitamin-c-boost", "extreme-budget", "fresh-veggie"],
        desc="Sử dụng loại rau rẻ nhất thị trường để tạo nên món ăn giàu vitamin và khoáng chất."
    ),
    
    R(
        "Canh rau tập tàng nấu tôm khô",
        "Mixed Garden Greens with Dried Shrimp",
        category="Healthy",
        cuisine="vietnamese",
        calories=130,
        protein=9,
        fat=3,
        carbs=12,
        fiber=6,
        prep=15,
        cook=10,
        steps=[
            {"step": 1, "text": "Thu hoạch và nhặt sạch các loại rau vườn (rau dền, mồng tơi, rau lang...)."},
            {"step": 2, "text": "Tôm khô ngâm mềm, giã nhẹ để tiết ra vị ngọt."},
            {"step": 3, "text": "Nấu sôi nước với tôm khô, cho rau vào nấu chín tới trên lửa lớn."},
            {"step": 4, "text": "Nêm muối, tiêu. Món canh tổng hợp này rất giàu vi chất và giúp thanh nhiệt cơ thể."},
        ],
        tags=["home-grown", "zero-waste", "detox-soup"],
        desc="Tận dụng đa dạng các loại rau vườn giúp bổ sung đầy đủ vitamin và khoáng chất với chi phí gần như bằng không."
    ),

    R(
        "Canh bí đỏ hầm đậu phộng",
        "Pumpkin Soup with Crushed Peanuts",
        category="Healthy",
        cuisine="vietnamese",
        calories=220,
        protein=7,
        fat=14,
        carbs=22,
        fiber=5,
        prep=15,
        cook=25,
        steps=[
            {"step": 1, "text": "Bí đỏ gọt vỏ, thái miếng vừa ăn. Đậu phộng giã dập."},
            {"step": 2, "text": "Đun sôi nước, cho đậu phộng vào hầm trước 10 phút để lấy độ béo bùi."},
            {"step": 3, "text": "Cho bí đỏ vào hầm cùng cho đến khi chín mềm nhừ."},
            {"step": 4, "text": "Nêm gia vị và hành lá. Bí đỏ giàu Vitamin A kết hợp chất béo từ lạc rất tốt cho não bộ và da."},
        ],
        tags=["vitamin-a-rich", "brain-food", "comfort-food"],
        desc="Món canh béo bùi tự nhiên, cung cấp năng lượng và hỗ trợ hệ tiêu hóa khỏe mạnh."
    ),
    
    R(
        "Hành tây bọc trứng chiên",
        "Onion Ring Egg Rings",
        category="Healthy",
        cuisine="fusion",
        calories=145,
        protein=9,
        fat=8,
        carbs=10,
        fiber=2,
        prep=10,
        cook=10,
        steps=[
            {"step": 1, "text": "Hành tây cắt thành các vòng tròn dày khoảng 1-1.5cm."},
            {"step": 2, "text": "Đặt các vòng hành lên chảo nóng có chút dầu."},
            {"step": 3, "text": "Đánh tan trứng với hành lá và gia vị, sau đó đổ khéo léo vào giữa vòng hành."},
            {"step": 4, "text": "Chiên vàng đều hai mặt. Món ăn này vừa đẹp mắt vừa giúp trẻ em ăn hành tây dễ dàng hơn."},
        ],
        tags=["creative-cooking", "pantry-staples", "kid-friendly"],
        desc="Biến tấu thú vị từ những nguyên liệu cơ bản nhất, giàu quercetin từ hành tây và đạm từ trứng."
    ),

    R(
        "Nấm mỡ/Nấm rơm xào đậu hũ",
        "Stir-fried Mushrooms with Tofu",
        category="Healthy",
        cuisine="asian",
        calories=180,
        protein=14,
        fat=9,
        carbs=8,
        fiber=3,
        prep=10,
        cook=10,
        steps=[
            {"step": 1, "text": "Nấm rửa sạch, bổ đôi. Đậu hũ thái miếng nhỏ áp chảo cho vàng các mặt."},
            {"step": 2, "text": "Phi thơm hành tím, cho nấm vào xào trên lửa lớn để giữ độ ngọt."},
            {"step": 3, "text": "Cho đậu hũ vào đảo cùng nấm, nêm nước tương và tiêu."},
            {"step": 4, "text": "Tắt bếp, rắc hành lá. Đây là món ăn thay thế thịt lý tưởng cho các bữa ăn nhẹ bụng."},
        ],
        tags=["meat-substitute", "high-protein-veg", "umami-flavor"],
        desc="Sự kết hợp hoàn hảo giữa đạm thực vật và hương vị umami tự nhiên từ nấm."
    ),
    
    R(
        "Cơm gạo lứt muối mè",
        "Brown Rice with Toasted Sesame Salt",
        category="Healthy",
        cuisine="vietnamese",
        calories=320,
        protein=8,
        fat=9,
        carbs=52,
        fiber=7,
        prep=10,
        cook=45,
        steps=[
            {"step": 1, "text": "Gạo lứt vo sạch, ngâm nước ấm ít nhất 4 tiếng để cơm mềm và loại bỏ axit phytic."},
            {"step": 2, "text": "Nấu cơm với lượng nước vừa đủ (tỷ lệ 1 gạo : 1.5 - 2 nước)."},
            {"step": 3, "text": "Mè rang vàng trên lửa nhỏ cho đến khi dậy mùi thơm, trộn cùng muối hầm rồi giã nhẹ."},
            {"step": 4, "text": "Ăn cơm kèm muối mè. Đây là bữa ăn cân bằng, giúp ổn định đường huyết và hỗ trợ tiêu hóa."},
        ],
        tags=["complex-carbs", "macrobiotic", "ultra-low-cost"],
        desc="Giải pháp ăn sạch tiết kiệm nhất, cung cấp năng lượng bền bỉ và nhiều vitamin nhóm B."
    ),

    R(
        "Canh bí xanh nấu tôm khô",
        "Winter Melon Soup with Dried Shrimp",
        category="Cleanse",
        cuisine="vietnamese",
        calories=120,
        protein=10,
        fat=2,
        carbs=15,
        fiber=4,
        prep=15,
        cook=15,
        steps=[
            {"step": 1, "text": "Bí xanh gọt vỏ, bỏ ruột, thái miếng vừa ăn."},
            {"step": 2, "text": "Tôm khô ngâm nước nóng cho mềm, vớt ra giã dập."},
            {"step": 3, "text": "Đun sôi nước, cho tôm khô vào nấu khoảng 5 phút để lấy nước dùng ngọt."},
            {"step": 4, "text": "Cho bí xanh vào nấu đến khi bí trong lại, nêm gia vị và hành lá. Bí xanh giúp giải nhiệt và thanh lọc cơ thể."},
        ],
        tags=["cooling-soup", "weight-loss-friendly", "pantry-staples"],
        desc="Món canh thanh đạm, tiện lợi nhờ nguyên liệu bảo quản được lâu, hỗ trợ lợi tiểu và giảm cân."
    ),
    
    R(
        "Thịt lợn vụn xào sả ớt",
        "Stir-fried Pork Trims with Lemongrass & Chili",
        category="Healthy",
        cuisine="vietnamese",
        calories=280,
        protein=18,
        fat=15,
        carbs=5,
        fiber=2,
        prep=10,
        cook=10,
        steps=[
            {"step": 1, "text": "Thịt vụn rửa sạch với nước muối, thái miếng nhỏ vừa ăn."},
            {"step": 2, "text": "Ướp thịt với một chút nước mắm, tiêu và hành băm."},
            {"step": 3, "text": "Phi thơm thật nhiều sả băm và ớt tươi trên chảo nóng."},
            {"step": 4, "text": "Cho thịt vào xào săn trên lửa lớn cho đến khi sả ớt bám đều và thịt dậy mùi thơm. Món này rất đưa cơm và giàu đạm."},
        ],
        tags=["high-protein", "budget-meat", "metabolism-boost"],
        desc="Sử dụng phần thịt tỉa giúp tiết kiệm chi phí đáng kể mà vẫn cung cấp đủ lượng đạm cần thiết cho cơ thể."
    ),

    R(
        "Chuối luộc / Khoai lang luộc",
        "Boiled Bananas & Sweet Potatoes",
        category="Cleanse",
        cuisine="vietnamese",
        calories=160,
        protein=2,
        fat=0,
        carbs=38,
        fiber=6,
        prep=5,
        cook=20,
        steps=[
            {"step": 1, "text": "Chuối xanh (hoặc chín vừa) và khoai lang rửa sạch bùn đất."},
            {"step": 2, "text": "Cho vào nồi luộc ngập nước với một chút muối."},
            {"step": 3, "text": "Luộc khoảng 15-20 phút cho đến khi chín mềm (kiểm tra bằng cách xiên tăm qua)."},
            {"step": 4, "text": "Dùng thay thế tinh bột trắng hoặc làm món ăn xế. Chúng cung cấp tinh bột kháng rất tốt cho lợi khuẩn đường ruột."},
        ],
        tags=["resistant-starch", "low-gi", "digestive-health"],
        desc="Nguồn tinh bột chậm lành mạnh, giúp no lâu, ổn định đường huyết và cực kỳ kinh tế."
    ),
]

# ========== CATEGORY NORMALIZATION (chuẩn hóa category) ==========
CATEGORY_MAP = {
    "Healthy": "High Protein",
    "Balanced": "Lunch/Dinner",
    "Keto": "Low Carb",
    "Soup": "Noodle Soup",
    "Street Food": "Bread/Pastry",
    "Rice Dish": "Rice Dish",
    "Vegetarian": "Vegetarian",
    "Breakfast": "Breakfast",
    "Side": "Side Dish",
    "Cleanse": "Detox",
    "Other": "Other",
    # ... bổ sung nếu có ...
}

def normalize_category(cat):
    return CATEGORY_MAP.get(cat, "Other")

# Áp dụng chuẩn hóa cho toàn bộ RECIPES_DATA
for recipe in RECIPES_DATA:
    recipe["category"] = normalize_category(recipe["category"])

# ==========================================
# MAIN SEED FUNCTION
# ==========================================

def seed_recipes():
    print("=" * 70)
    print("🍳 BẮT ĐẦU NẠP DỮ LIỆU RECIPES")
    print("-" * 70)

    success = 0
    skip = 0
    error = 0

    for data in RECIPES_DATA:
        try:
            exists = db.query(Recipe).filter(
                or_(
                    Recipe.name_vi == data["name_vi"],
                    Recipe.name_en == data["name_en"]
                )
            ).first()

            if exists:
                print(f"⏭️  Bỏ qua: {data['name_vi']} (Đã tồn tại)")
                skip += 1
                continue

            recipe = Recipe(
                name_vi=data["name_vi"],
                name_en=data["name_en"],
                description=data["description"],
                category=data["category"],
                cuisine_type=data["cuisine_type"],
                prep_time_minutes=data["prep_time_minutes"],
                cook_time_minutes=data["cook_time_minutes"],
                difficulty_level=data["difficulty_level"],
                instructions=data["instructions"],
                instructions_steps=data["instructions_steps"],
                calories_per_serving=Decimal(str(data["calories_per_serving"])),
                protein_per_serving=Decimal(str(data["protein_per_serving"])),
                carbs_per_serving=Decimal(str(data["carbs_per_serving"])),
                fat_per_serving=Decimal(str(data["fat_per_serving"])),
                fiber_per_serving=Decimal(str(data["fiber_per_serving"])),
                tags=data["tags"],
                source="admin_seed_v1.0",
                is_verified=True,
                is_public=True,
                is_deleted=False,
            )

            db.add(recipe)
            db.commit()
            success += 1
            print(f"✅ Đã nạp: {recipe.name_vi}")

        except Exception as e:
            db.rollback()
            print(f"❌ Lỗi tại recipe {data.get('name_vi')}: {str(e)}")
            error += 1

    print("-" * 70)
    print(f"📊 TỔNG KẾT: Thành công {success} | Bỏ qua {skip} | Lỗi {error}")
    print("=" * 70)

# ==========================================
# ENTRY POINT
# ==========================================

if __name__ == "__main__":
    seed_recipes()
    db.close()
