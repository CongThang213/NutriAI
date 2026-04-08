"""
Seed core Vietnamese dataset for vision demos and common meal logging.

This script supplements the larger baseline seeds with:
- Raw ingredients/components in `foods`
- Popular prepared dishes in `recipes`

It is intentionally idempotent:
- Reuses exact-match foods when they already exist
- Creates missing foods, servings, recipes, recipe ingredients, and presets
- Updates records created by this script on later runs
- Soft-deletes legacy "dish-as-food" rows previously created by older versions

Usage:
    python -m scripts.seed_vietnamese_core_dataset
    python -m scripts.seed_vietnamese_core_dataset --dry-run
"""

import logging
import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.database import SessionLocal
from app.models.food import Food, FoodServing, PortionPreset
from app.models.recipe import Recipe, RecipeIngredient
from app.services.recipe_service import calculate_recipe_nutrition


logging.basicConfig(level=logging.INFO, format="%(levelname)s:%(name)s:%(message)s")
logger = logging.getLogger(__name__)


SCRIPT_SOURCE = "seed_vietnamese_core"


FOOD_SERVING_TEMPLATES = {
    "default_100g": [
        {"description": "100g", "size_g": 100, "is_default": True},
    ],
    "bowl": [
        {"description": "1 tô nhỏ (350g)", "size_g": 350, "is_default": False},
        {"description": "1 tô vừa (500g)", "size_g": 500, "is_default": True},
        {"description": "1 tô lớn (650g)", "size_g": 650, "is_default": False},
    ],
    "plate": [
        {"description": "1 dĩa nhỏ (300g)", "size_g": 300, "is_default": False},
        {"description": "1 dĩa vừa (400g)", "size_g": 400, "is_default": True},
        {"description": "1 dĩa lớn (550g)", "size_g": 550, "is_default": False},
    ],
    "bread": [
        {"description": "1 ổ nhỏ (140g)", "size_g": 140, "is_default": False},
        {"description": "1 ổ vừa (180g)", "size_g": 180, "is_default": True},
        {"description": "1 ổ lớn (220g)", "size_g": 220, "is_default": False},
    ],
    "roll": [
        {"description": "1 cuốn", "size_g": 120, "is_default": True},
        {"description": "2 cuốn", "size_g": 240, "is_default": False},
    ],
    "component": [
        {"description": "100g", "size_g": 100, "is_default": True},
        {"description": "1 phần nhỏ (50g)", "size_g": 50, "is_default": False},
    ],
}


PORTION_PRESET_TEMPLATES = {
    "bowl": {
        "unit_type": "bowl",
        "unit_display_vi": "tô",
        "unit_display_en": "bowl",
        "sizes": [
            {"label": "small", "display_vi": "Tô nhỏ", "display_en": "Small bowl", "grams": 350, "is_default": False, "sort_order": 1},
            {"label": "medium", "display_vi": "Tô vừa", "display_en": "Medium bowl", "grams": 500, "is_default": True, "sort_order": 2},
            {"label": "large", "display_vi": "Tô lớn", "display_en": "Large bowl", "grams": 650, "is_default": False, "sort_order": 3},
        ],
    },
    "plate": {
        "unit_type": "plate",
        "unit_display_vi": "dĩa",
        "unit_display_en": "plate",
        "sizes": [
            {"label": "small", "display_vi": "Dĩa nhỏ", "display_en": "Small plate", "grams": 300, "is_default": False, "sort_order": 1},
            {"label": "medium", "display_vi": "Dĩa vừa", "display_en": "Medium plate", "grams": 400, "is_default": True, "sort_order": 2},
            {"label": "large", "display_vi": "Dĩa lớn", "display_en": "Large plate", "grams": 550, "is_default": False, "sort_order": 3},
        ],
    },
    "bread": {
        "unit_type": "piece",
        "unit_display_vi": "ổ",
        "unit_display_en": "piece",
        "sizes": [
            {"label": "small", "display_vi": "1 ổ nhỏ", "display_en": "1 small piece", "grams": 140, "is_default": False, "sort_order": 1},
            {"label": "medium", "display_vi": "1 ổ vừa", "display_en": "1 medium piece", "grams": 180, "is_default": True, "sort_order": 2},
            {"label": "large", "display_vi": "1 ổ lớn", "display_en": "1 large piece", "grams": 220, "is_default": False, "sort_order": 3},
        ],
    },
    "roll": {
        "unit_type": "piece",
        "unit_display_vi": "cuốn",
        "unit_display_en": "roll",
        "sizes": [
            {"label": "single", "display_vi": "1 cuốn", "display_en": "1 roll", "grams": 120, "is_default": True, "sort_order": 1},
            {"label": "double", "display_vi": "2 cuốn", "display_en": "2 rolls", "grams": 240, "is_default": False, "sort_order": 2},
            {"label": "triple", "display_vi": "3 cuốn", "display_en": "3 rolls", "grams": 360, "is_default": False, "sort_order": 3},
        ],
    },
}


CORE_FOODS = [
    {
        "name_vi": "Bánh phở tươi",
        "name_en": "Fresh Rice Noodles",
        "category": "carbs",
        "cuisine_type": "vietnamese",
        "description": "Sợi bánh phở tươi dùng cho các món phở Việt Nam.",
        "calories_per_100g": 109,
        "protein_per_100g": 2.1,
        "carbs_per_100g": 24.4,
        "fat_per_100g": 0.2,
        "fiber_per_100g": 0.6,
        "servings_template": "component",
    },
    {
        "name_vi": "Bún tươi",
        "name_en": "Fresh Rice Vermicelli",
        "category": "carbs",
        "cuisine_type": "vietnamese",
        "description": "Bún gạo tươi dùng cho bún chả, bún bò và gỏi cuốn.",
        "calories_per_100g": 110,
        "protein_per_100g": 1.8,
        "carbs_per_100g": 25.3,
        "fat_per_100g": 0.2,
        "fiber_per_100g": 0.5,
        "servings_template": "component",
    },
    {
        "name_vi": "Hủ tiếu sợi",
        "name_en": "Hu Tieu Noodles",
        "category": "carbs",
        "cuisine_type": "vietnamese",
        "description": "Sợi hủ tiếu mềm, dùng cho các món nước và khô kiểu Nam Bộ.",
        "calories_per_100g": 112,
        "protein_per_100g": 1.6,
        "carbs_per_100g": 26.1,
        "fat_per_100g": 0.2,
        "fiber_per_100g": 0.4,
        "servings_template": "component",
    },
    {
        "name_vi": "Bánh mì baguette",
        "name_en": "Vietnamese Baguette",
        "category": "carbs",
        "cuisine_type": "vietnamese",
        "description": "Ổ bánh mì kiểu Việt, vỏ giòn ruột xốp.",
        "calories_per_100g": 289,
        "protein_per_100g": 8.8,
        "carbs_per_100g": 56.5,
        "fat_per_100g": 2.3,
        "fiber_per_100g": 2.2,
        "servings_template": "bread",
    },
    {
        "name_vi": "Bánh tráng cuốn",
        "name_en": "Rice Paper Wrappers",
        "category": "carbs",
        "cuisine_type": "vietnamese",
        "description": "Bánh tráng dùng để cuốn gỏi cuốn và các món cuốn tươi.",
        "calories_per_100g": 333,
        "protein_per_100g": 5.2,
        "carbs_per_100g": 78.1,
        "fat_per_100g": 0.4,
        "fiber_per_100g": 1.1,
        "servings_template": "component",
    },
    {
        "name_vi": "Nước dùng bò",
        "name_en": "Beef Broth",
        "category": "soup_base",
        "cuisine_type": "vietnamese",
        "description": "Nước dùng bò ninh từ xương và gia vị, dùng cho phở và bún bò.",
        "calories_per_100g": 15,
        "protein_per_100g": 1.5,
        "carbs_per_100g": 0.8,
        "fat_per_100g": 0.5,
        "fiber_per_100g": 0.0,
        "sodium_per_100g": 320,
        "servings_template": "component",
    },
    {
        "name_vi": "Nước dùng heo",
        "name_en": "Pork Broth",
        "category": "soup_base",
        "cuisine_type": "vietnamese",
        "description": "Nước dùng heo trong, dùng cho hủ tiếu và các món nước Nam Bộ.",
        "calories_per_100g": 12,
        "protein_per_100g": 1.2,
        "carbs_per_100g": 0.7,
        "fat_per_100g": 0.4,
        "fiber_per_100g": 0.0,
        "sodium_per_100g": 280,
        "servings_template": "component",
    },
    {
        "name_vi": "Nước dùng riêu cua",
        "name_en": "Crab Tomato Broth",
        "category": "soup_base",
        "cuisine_type": "vietnamese",
        "description": "Nước dùng bún riêu có vị cua và cà chua chua thanh.",
        "calories_per_100g": 18,
        "protein_per_100g": 1.6,
        "carbs_per_100g": 1.3,
        "fat_per_100g": 0.6,
        "fiber_per_100g": 0.2,
        "sodium_per_100g": 340,
        "servings_template": "component",
    },
    {
        "name_vi": "Sườn cốt lết heo",
        "name_en": "Pork Chop",
        "category": "protein",
        "cuisine_type": "vietnamese",
        "description": "Sườn cốt lết dùng cho cơm tấm và các món nướng.",
        "calories_per_100g": 255,
        "protein_per_100g": 18.0,
        "carbs_per_100g": 0.0,
        "fat_per_100g": 19.5,
        "fiber_per_100g": 0.0,
        "servings_template": "component",
    },
    {
        "name_vi": "Thịt heo xay",
        "name_en": "Ground Pork",
        "category": "protein",
        "cuisine_type": "vietnamese",
        "description": "Thịt heo xay dùng cho hủ tiếu, chả, và nhiều món Việt.",
        "calories_per_100g": 242,
        "protein_per_100g": 17.0,
        "carbs_per_100g": 0.0,
        "fat_per_100g": 19.0,
        "fiber_per_100g": 0.0,
        "servings_template": "component",
    },
    {
        "name_vi": "Thịt nướng",
        "name_en": "Grilled Pork",
        "category": "protein",
        "cuisine_type": "vietnamese",
        "description": "Thịt heo ướp nướng dùng trong bánh mì và các món cuốn.",
        "calories_per_100g": 230,
        "protein_per_100g": 20.0,
        "carbs_per_100g": 6.0,
        "fat_per_100g": 14.0,
        "fiber_per_100g": 0.0,
        "servings_template": "component",
    },
    {
        "name_vi": "Chả nướng",
        "name_en": "Grilled Pork Patties",
        "category": "protein",
        "cuisine_type": "vietnamese",
        "description": "Chả nướng kiểu bún chả Hà Nội.",
        "calories_per_100g": 215,
        "protein_per_100g": 16.0,
        "carbs_per_100g": 6.0,
        "fat_per_100g": 14.0,
        "fiber_per_100g": 0.0,
        "servings_template": "component",
    },
    {
        "name_vi": "Tôm luộc",
        "name_en": "Boiled Shrimp",
        "category": "protein",
        "cuisine_type": "vietnamese",
        "description": "Tôm luộc bóc vỏ dùng cho gỏi cuốn và hủ tiếu.",
        "calories_per_100g": 99,
        "protein_per_100g": 24.0,
        "carbs_per_100g": 0.2,
        "fat_per_100g": 0.3,
        "fiber_per_100g": 0.0,
        "servings_template": "component",
    },
    {
        "name_vi": "Chả lụa",
        "name_en": "Vietnamese Pork Sausage",
        "category": "protein",
        "cuisine_type": "vietnamese",
        "description": "Chả lụa truyền thống dùng trong hủ tiếu và bánh mì.",
        "calories_per_100g": 185,
        "protein_per_100g": 17.0,
        "carbs_per_100g": 3.0,
        "fat_per_100g": 12.0,
        "fiber_per_100g": 0.0,
        "servings_template": "component",
    },
    {
        "name_vi": "Chả trứng hấp",
        "name_en": "Steamed Egg Meatloaf",
        "category": "protein",
        "cuisine_type": "vietnamese",
        "description": "Chả trứng hấp kiểu cơm tấm.",
        "calories_per_100g": 195,
        "protein_per_100g": 14.0,
        "carbs_per_100g": 5.0,
        "fat_per_100g": 14.0,
        "fiber_per_100g": 0.0,
        "servings_template": "component",
    },
    {
        "name_vi": "Bì heo",
        "name_en": "Shredded Pork Skin",
        "category": "protein",
        "cuisine_type": "vietnamese",
        "description": "Bì heo trộn thính dùng trong cơm tấm.",
        "calories_per_100g": 280,
        "protein_per_100g": 22.0,
        "carbs_per_100g": 0.0,
        "fat_per_100g": 21.0,
        "fiber_per_100g": 0.0,
        "servings_template": "component",
    },
    {
        "name_vi": "Pate gan",
        "name_en": "Liver Pate",
        "category": "protein",
        "cuisine_type": "vietnamese",
        "description": "Pate gan dùng cho bánh mì kiểu Việt.",
        "calories_per_100g": 310,
        "protein_per_100g": 13.0,
        "carbs_per_100g": 5.0,
        "fat_per_100g": 28.0,
        "fiber_per_100g": 0.0,
        "servings_template": "component",
    },
    {
        "name_vi": "Đồ chua cà rốt củ cải",
        "name_en": "Pickled Carrot and Daikon",
        "category": "vegetable",
        "cuisine_type": "vietnamese",
        "description": "Đồ chua ăn kèm bánh mì, cơm tấm, bún chả.",
        "calories_per_100g": 55,
        "protein_per_100g": 1.0,
        "carbs_per_100g": 12.0,
        "fat_per_100g": 0.2,
        "fiber_per_100g": 2.0,
        "servings_template": "component",
    },
    {
        "name_vi": "Rau thơm hỗn hợp",
        "name_en": "Vietnamese Mixed Herbs",
        "category": "vegetable",
        "cuisine_type": "vietnamese",
        "description": "Rau thơm, húng, quế, ngò dùng ăn kèm món Việt.",
        "calories_per_100g": 28,
        "protein_per_100g": 2.5,
        "carbs_per_100g": 4.0,
        "fat_per_100g": 0.4,
        "fiber_per_100g": 2.1,
        "servings_template": "component",
    },
    {
        "name_vi": "Mỡ hành",
        "name_en": "Scallion Oil",
        "category": "condiment",
        "cuisine_type": "vietnamese",
        "description": "Mỡ hành dùng rưới cơm tấm, bánh mì, hải sản nướng.",
        "calories_per_100g": 170,
        "protein_per_100g": 1.0,
        "carbs_per_100g": 2.0,
        "fat_per_100g": 17.0,
        "fiber_per_100g": 0.3,
        "servings_template": "component",
    },
    {
        "name_vi": "Cua đồng xay",
        "name_en": "Ground Freshwater Crab",
        "category": "protein",
        "cuisine_type": "vietnamese",
        "description": "Cua đồng xay dùng cho bún riêu.",
        "calories_per_100g": 85,
        "protein_per_100g": 14.0,
        "carbs_per_100g": 2.0,
        "fat_per_100g": 1.5,
        "fiber_per_100g": 0.0,
        "servings_template": "component",
    },
    {
        "name_vi": "Đậu hũ chiên",
        "name_en": "Fried Tofu",
        "category": "protein",
        "cuisine_type": "vietnamese",
        "description": "Đậu hũ chiên dùng trong bún riêu và các món nước.",
        "calories_per_100g": 271,
        "protein_per_100g": 13.0,
        "carbs_per_100g": 8.0,
        "fat_per_100g": 21.0,
        "fiber_per_100g": 1.0,
        "servings_template": "component",
    },
    {
        "name_vi": "Hành tây",
        "name_en": "Onion",
        "category": "vegetable",
        "cuisine_type": "global",
        "description": "Hành tây dùng cho phở và nhiều món nước.",
        "calories_per_100g": 40,
        "protein_per_100g": 1.1,
        "carbs_per_100g": 9.3,
        "fat_per_100g": 0.1,
        "fiber_per_100g": 1.7,
        "servings_template": "component",
    },
    {
        "name_vi": "Xà lách",
        "name_en": "Lettuce",
        "category": "vegetable",
        "cuisine_type": "global",
        "description": "Xà lách dùng cho gỏi cuốn và bánh mì.",
        "calories_per_100g": 15,
        "protein_per_100g": 1.4,
        "carbs_per_100g": 2.9,
        "fat_per_100g": 0.2,
        "fiber_per_100g": 1.3,
        "servings_template": "component",
    },
]


LEGACY_DISH_FOOD_NAMES = [
    "Phở bò",
    "Cơm tấm",
    "Bún bò Huế",
    "Bánh mì thịt nướng",
    "Bún chả",
    "Gỏi cuốn tôm thịt",
    "Hủ tiếu Nam Vang",
    "Bún riêu cua",
    "Cơm gà xối mỡ",
]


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

CORE_RECIPES = [
    {
        "name_vi": "Phở bò",
        "name_en": "Beef Pho",
        "description": "Phở bò truyền thống với nước dùng bò trong, thơm quế hồi và bánh phở mềm.",
        "category": "Soup",
        "cuisine_type": "vietnamese",
        "prep_time_minutes": 25,
        "cook_time_minutes": 180,
        "servings": 1,
        "difficulty_level": "medium",
        "instructions": "Nấu nước dùng, trụng bánh phở, xếp thịt và chan nước dùng nóng.",
        "instructions_steps": [
            {"step": 1, "text": "Ninh nước dùng bò với hành tây nướng và gia vị cho thơm."},
            {"step": 2, "text": "Trụng bánh phở tươi, xếp vào tô cùng thịt bò thái lát."},
            {"step": 3, "text": "Thêm hành lá, rau thơm rồi chan nước dùng nóng, nêm nước mắm vừa ăn."},
        ],
        "tags": ["vietnamese", "vision-core", "noodle-soup"],
        "portion_template": "bowl",
        "ingredients": [
            {"food_name": "Nước dùng bò", "ingredient_name": "Nước dùng bò", "quantity": 350, "unit": "ml", "notes": "Nước dùng đã ninh"},
            {"food_name": "Bánh phở tươi", "ingredient_name": "Bánh phở tươi", "quantity": 180, "unit": "g", "notes": "Trụng nóng"},
            {"food_name": "Thịt bò", "ingredient_name": "Thịt bò", "quantity": 85, "unit": "g", "notes": "Thái lát mỏng"},
            {"food_name": "Hành tây", "ingredient_name": "Hành tây", "quantity": 35, "unit": "g", "notes": "Thái mỏng"},
            {"food_name": "Hành lá", "ingredient_name": "Hành lá", "quantity": 10, "unit": "g", "notes": "Rắc lên trên"},
            {"food_name": "Rau thơm hỗn hợp", "ingredient_name": "Rau thơm hỗn hợp", "quantity": 12, "unit": "g", "notes": "Ăn kèm"},
            {"food_name": "Nước mắm (40 độ đạm)", "ingredient_name": "Nước mắm", "quantity": 8, "unit": "ml", "notes": "Nêm nước dùng"},
        ],
    },
    {
        "name_vi": "Cơm tấm",
        "name_en": "Broken Rice with Grilled Pork",
        "description": "Cơm tấm với sườn nướng, chả trứng, bì heo, đồ chua và mỡ hành.",
        "category": "Balanced",
        "cuisine_type": "vietnamese",
        "prep_time_minutes": 20,
        "cook_time_minutes": 25,
        "servings": 1,
        "difficulty_level": "medium",
        "instructions": "Chuẩn bị cơm, nướng sườn, hấp chả, bày cùng bì và đồ chua.",
        "instructions_steps": [
            {"step": 1, "text": "Nấu cơm tấm hoặc dùng cơm trắng hạt tơi."},
            {"step": 2, "text": "Áp chảo hoặc nướng sườn cốt lết cho thơm."},
            {"step": 3, "text": "Bày cơm với sườn, chả trứng hấp, bì heo, dưa leo, đồ chua và rưới mỡ hành."},
        ],
        "tags": ["vietnamese", "vision-core", "rice-dish"],
        "portion_template": "plate",
        "ingredients": [
            {"food_name": "Cơm trắng", "ingredient_name": "Cơm trắng", "quantity": 220, "unit": "g", "notes": "Cơm nóng"},
            {"food_name": "Sườn cốt lết heo", "ingredient_name": "Sườn cốt lết heo", "quantity": 120, "unit": "g", "notes": "Nướng vàng"},
            {"food_name": "Chả trứng hấp", "ingredient_name": "Chả trứng hấp", "quantity": 80, "unit": "g", "notes": "Cắt miếng"},
            {"food_name": "Bì heo", "ingredient_name": "Bì heo", "quantity": 45, "unit": "g", "notes": "Ăn kèm"},
            {"food_name": "Dưa leo", "ingredient_name": "Dưa leo", "quantity": 50, "unit": "g", "notes": "Cắt lát"},
            {"food_name": "Đồ chua cà rốt củ cải", "ingredient_name": "Đồ chua cà rốt củ cải", "quantity": 40, "unit": "g", "notes": "Ăn kèm"},
            {"food_name": "Mỡ hành", "ingredient_name": "Mỡ hành", "quantity": 12, "unit": "g", "notes": "Rưới lên cơm"},
            {"food_name": "Nước mắm (40 độ đạm)", "ingredient_name": "Nước mắm", "quantity": 12, "unit": "ml", "notes": "Nước mắm pha"},
        ],
    },
    {
        "name_vi": "Bún bò Huế",
        "name_en": "Hue Beef Noodle Soup",
        "description": "Bún bò Huế đậm vị với bò, giò heo và nước dùng cay thơm.",
        "category": "Soup",
        "cuisine_type": "vietnamese",
        "prep_time_minutes": 25,
        "cook_time_minutes": 180,
        "servings": 1,
        "difficulty_level": "medium",
        "instructions": "Nấu nước dùng, chuẩn bị thịt và chan vào tô bún nóng.",
        "instructions_steps": [
            {"step": 1, "text": "Nấu nước dùng bò với sả và gia vị cho đậm vị."},
            {"step": 2, "text": "Trụng bún, xếp bắp bò và giò heo lên trên."},
            {"step": 3, "text": "Chan nước dùng nóng, thêm rau thơm, hành lá và ớt cay."},
        ],
        "tags": ["vietnamese", "vision-core", "spicy-noodle-soup"],
        "portion_template": "bowl",
        "ingredients": [
            {"food_name": "Nước dùng bò", "ingredient_name": "Nước dùng bò", "quantity": 400, "unit": "ml", "notes": "Nước dùng chính"},
            {"food_name": "Bún tươi", "ingredient_name": "Bún tươi", "quantity": 180, "unit": "g", "notes": "Trụng nóng"},
            {"food_name": "Bắp bò", "ingredient_name": "Bắp bò", "quantity": 75, "unit": "g", "notes": "Thái lát"},
            {"food_name": "Chân giò heo", "ingredient_name": "Chân giò heo", "quantity": 70, "unit": "g", "notes": "Hầm mềm"},
            {"food_name": "Hành lá", "ingredient_name": "Hành lá", "quantity": 10, "unit": "g", "notes": "Rắc lên trên"},
            {"food_name": "Rau thơm hỗn hợp", "ingredient_name": "Rau thơm hỗn hợp", "quantity": 12, "unit": "g", "notes": "Ăn kèm"},
            {"food_name": "Ớt cay", "ingredient_name": "Ớt cay", "quantity": 4, "unit": "g", "notes": "Tạo vị cay"},
            {"food_name": "Nước mắm (40 độ đạm)", "ingredient_name": "Nước mắm", "quantity": 8, "unit": "ml", "notes": "Nêm vị"},
        ],
    },
    {
        "name_vi": "Bánh mì thịt nướng",
        "name_en": "Vietnamese Grilled Pork Banh Mi",
        "description": "Bánh mì thịt nướng với pate, đồ chua, dưa leo và rau thơm.",
        "category": "Street Food",
        "cuisine_type": "vietnamese",
        "prep_time_minutes": 20,
        "cook_time_minutes": 15,
        "servings": 1,
        "difficulty_level": "easy",
        "instructions": "Kẹp thịt nướng, pate, rau và đồ chua vào ổ bánh mì giòn.",
        "instructions_steps": [
            {"step": 1, "text": "Làm nóng ổ bánh mì cho giòn vỏ."},
            {"step": 2, "text": "Phết pate, xếp thịt nướng, dưa leo và đồ chua vào trong."},
            {"step": 3, "text": "Thêm rau thơm rồi dùng ngay khi bánh còn nóng giòn."},
        ],
        "tags": ["vietnamese", "vision-core", "street-food", "sandwich"],
        "portion_template": "bread",
        "ingredients": [
            {"food_name": "Bánh mì baguette", "ingredient_name": "Bánh mì baguette", "quantity": 120, "unit": "g", "notes": "Ổ bánh mì giòn"},
            {"food_name": "Thịt nướng", "ingredient_name": "Thịt nướng", "quantity": 90, "unit": "g", "notes": "Kẹp chính"},
            {"food_name": "Pate gan", "ingredient_name": "Pate gan", "quantity": 20, "unit": "g", "notes": "Phết mặt trong bánh"},
            {"food_name": "Dưa leo", "ingredient_name": "Dưa leo", "quantity": 20, "unit": "g", "notes": "Thái dọc"},
            {"food_name": "Đồ chua cà rốt củ cải", "ingredient_name": "Đồ chua cà rốt củ cải", "quantity": 35, "unit": "g", "notes": "Ăn kèm"},
            {"food_name": "Rau thơm hỗn hợp", "ingredient_name": "Rau thơm hỗn hợp", "quantity": 10, "unit": "g", "notes": "Rau thơm"},
            {"food_name": "Mỡ hành", "ingredient_name": "Mỡ hành", "quantity": 8, "unit": "g", "notes": "Tăng độ béo thơm"},
        ],
    },
    {
        "name_vi": "Bún chả Hà Nội",
        "name_en": "Hanoi Bun Cha",
        "description": "Bún chả Hà Nội với bún tươi, chả nướng, thịt ba chỉ và rau sống.",
        "category": "Balanced",
        "cuisine_type": "vietnamese",
        "prep_time_minutes": 20,
        "cook_time_minutes": 20,
        "servings": 1,
        "difficulty_level": "medium",
        "instructions": "Nướng chả, chuẩn bị bún và rau rồi pha nước chấm chua ngọt.",
        "instructions_steps": [
            {"step": 1, "text": "Nướng chả viên và thịt ba chỉ đến khi xém cạnh."},
            {"step": 2, "text": "Bày bún tươi cùng rau sống và đồ chua."},
            {"step": 3, "text": "Pha nước mắm chua ngọt rồi dùng cùng thịt nướng nóng."},
        ],
        "tags": ["vietnamese", "vision-core", "grilled", "noodle"],
        "portion_template": "plate",
        "ingredients": [
            {"food_name": "Bún tươi", "ingredient_name": "Bún tươi", "quantity": 180, "unit": "g", "notes": "Ăn kèm"},
            {"food_name": "Chả nướng", "ingredient_name": "Chả nướng", "quantity": 110, "unit": "g", "notes": "Chả viên"},
            {"food_name": "Thịt ba chỉ", "ingredient_name": "Thịt ba chỉ", "quantity": 60, "unit": "g", "notes": "Thịt nướng xém cạnh"},
            {"food_name": "Rau thơm hỗn hợp", "ingredient_name": "Rau thơm hỗn hợp", "quantity": 18, "unit": "g", "notes": "Rau ăn kèm"},
            {"food_name": "Đồ chua cà rốt củ cải", "ingredient_name": "Đồ chua cà rốt củ cải", "quantity": 40, "unit": "g", "notes": "Ăn kèm"},
            {"food_name": "Nước mắm (40 độ đạm)", "ingredient_name": "Nước mắm", "quantity": 15, "unit": "ml", "notes": "Pha nước chấm"},
        ],
    },
    {
        "name_vi": "Gỏi cuốn tôm thịt",
        "name_en": "Fresh Spring Rolls with Shrimp and Pork",
        "description": "Gỏi cuốn tôm thịt tươi mát với bún, rau sống, tôm và thịt ba chỉ.",
        "category": "Street Food",
        "cuisine_type": "vietnamese",
        "prep_time_minutes": 25,
        "cook_time_minutes": 10,
        "servings": 1,
        "difficulty_level": "easy",
        "instructions": "Làm mềm bánh tráng và cuốn cùng bún, tôm, thịt, rau.",
        "instructions_steps": [
            {"step": 1, "text": "Làm mềm bánh tráng bằng nước sạch."},
            {"step": 2, "text": "Xếp xà lách, bún, rau thơm, tôm và thịt ba chỉ vào giữa."},
            {"step": 3, "text": "Cuốn chặt tay, cắt đôi và dùng với nước chấm yêu thích."},
        ],
        "tags": ["vietnamese", "vision-core", "roll", "fresh"],
        "portion_template": "roll",
        "ingredients": [
            {"food_name": "Bánh tráng cuốn", "ingredient_name": "Bánh tráng cuốn", "quantity": 40, "unit": "g", "notes": "Khoảng 2 lá"},
            {"food_name": "Bún tươi", "ingredient_name": "Bún tươi", "quantity": 60, "unit": "g", "notes": "Lượng nhỏ"},
            {"food_name": "Tôm luộc", "ingredient_name": "Tôm luộc", "quantity": 60, "unit": "g", "notes": "Bóc vỏ"},
            {"food_name": "Thịt ba chỉ", "ingredient_name": "Thịt ba chỉ", "quantity": 50, "unit": "g", "notes": "Luộc chín"},
            {"food_name": "Xà lách", "ingredient_name": "Xà lách", "quantity": 30, "unit": "g", "notes": "Lót cuốn"},
            {"food_name": "Rau thơm hỗn hợp", "ingredient_name": "Rau thơm hỗn hợp", "quantity": 12, "unit": "g", "notes": "Ăn kèm"},
        ],
    },
    {
        "name_vi": "Hủ tiếu Nam Vang",
        "name_en": "Nam Vang Pork and Shrimp Noodle Soup",
        "description": "Hủ tiếu Nam Vang với nước dùng heo trong, tôm, thịt bằm và trứng cút.",
        "category": "Soup",
        "cuisine_type": "vietnamese",
        "prep_time_minutes": 20,
        "cook_time_minutes": 90,
        "servings": 1,
        "difficulty_level": "medium",
        "instructions": "Nấu nước dùng, chuẩn bị topping và chan lên sợi hủ tiếu nóng.",
        "instructions_steps": [
            {"step": 1, "text": "Nấu nước dùng heo cho trong và ngọt."},
            {"step": 2, "text": "Trụng hủ tiếu, xếp thịt bằm, tôm, trứng cút và chả lụa lên trên."},
            {"step": 3, "text": "Chan nước dùng nóng, thêm hành lá và rau thơm."},
        ],
        "tags": ["vietnamese", "vision-core", "noodle-soup", "southern"],
        "portion_template": "bowl",
        "ingredients": [
            {"food_name": "Nước dùng heo", "ingredient_name": "Nước dùng heo", "quantity": 350, "unit": "ml", "notes": "Nước dùng chính"},
            {"food_name": "Hủ tiếu sợi", "ingredient_name": "Hủ tiếu sợi", "quantity": 180, "unit": "g", "notes": "Trụng nóng"},
            {"food_name": "Thịt heo xay", "ingredient_name": "Thịt heo xay", "quantity": 60, "unit": "g", "notes": "Xào chín"},
            {"food_name": "Tôm luộc", "ingredient_name": "Tôm luộc", "quantity": 50, "unit": "g", "notes": "Bóc vỏ"},
            {"food_name": "Trứng chim cút", "ingredient_name": "Trứng chim cút", "quantity": 30, "unit": "g", "notes": "Khoảng 3 quả"},
            {"food_name": "Chả lụa", "ingredient_name": "Chả lụa", "quantity": 35, "unit": "g", "notes": "Cắt lát"},
            {"food_name": "Hành lá", "ingredient_name": "Hành lá", "quantity": 10, "unit": "g", "notes": "Rắc lên trên"},
            {"food_name": "Rau thơm hỗn hợp", "ingredient_name": "Rau thơm hỗn hợp", "quantity": 10, "unit": "g", "notes": "Ăn kèm"},
        ],
    },
    {
        "name_vi": "Bún riêu cua",
        "name_en": "Crab Tomato Vermicelli Soup",
        "description": "Bún riêu cua với riêu cua, đậu hũ chiên và cà chua chín.",
        "category": "Soup",
        "cuisine_type": "vietnamese",
        "prep_time_minutes": 25,
        "cook_time_minutes": 100,
        "servings": 1,
        "difficulty_level": "medium",
        "instructions": "Nấu riêu cua, thêm cà chua và đậu hũ rồi chan lên bún nóng.",
        "instructions_steps": [
            {"step": 1, "text": "Nấu nước dùng riêu cua với cà chua cho màu đẹp."},
            {"step": 2, "text": "Thêm riêu cua và đậu hũ chiên vào nồi nước dùng."},
            {"step": 3, "text": "Trụng bún, chan nước dùng nóng và rắc hành lá, rau thơm."},
        ],
        "tags": ["vietnamese", "vision-core", "crab-soup", "noodle-soup"],
        "portion_template": "bowl",
        "ingredients": [
            {"food_name": "Nước dùng riêu cua", "ingredient_name": "Nước dùng riêu cua", "quantity": 400, "unit": "ml", "notes": "Nước dùng chính"},
            {"food_name": "Bún tươi", "ingredient_name": "Bún tươi", "quantity": 160, "unit": "g", "notes": "Trụng nóng"},
            {"food_name": "Cua đồng xay", "ingredient_name": "Cua đồng xay", "quantity": 70, "unit": "g", "notes": "Riêu cua"},
            {"food_name": "Đậu hũ chiên", "ingredient_name": "Đậu hũ chiên", "quantity": 60, "unit": "g", "notes": "Cắt miếng"},
            {"food_name": "Cà chua", "ingredient_name": "Cà chua", "quantity": 80, "unit": "g", "notes": "Bổ múi cau"},
            {"food_name": "Hành lá", "ingredient_name": "Hành lá", "quantity": 10, "unit": "g", "notes": "Rắc lên trên"},
            {"food_name": "Rau thơm hỗn hợp", "ingredient_name": "Rau thơm hỗn hợp", "quantity": 12, "unit": "g", "notes": "Ăn kèm"},
        ],
    },
    {
        "name_vi": "Cơm gà xối mỡ",
        "name_en": "Crispy Chicken Rice",
        "description": "Cơm gà xối mỡ với gà vàng giòn, cơm nóng và rau ăn kèm.",
        "category": "Balanced",
        "cuisine_type": "vietnamese",
        "prep_time_minutes": 20,
        "cook_time_minutes": 25,
        "servings": 1,
        "difficulty_level": "medium",
        "instructions": "Chiên hoặc nướng gà, nấu cơm và bày cùng đồ chua, dưa leo.",
        "instructions_steps": [
            {"step": 1, "text": "Làm chín má đùi gà cho da vàng giòn."},
            {"step": 2, "text": "Bày cơm trắng ra dĩa, xếp gà lên trên."},
            {"step": 3, "text": "Thêm dưa leo, đồ chua và rưới một ít nước mắm hoặc mỡ hành."},
        ],
        "tags": ["vietnamese", "vision-core", "rice-dish", "crispy-chicken"],
        "portion_template": "plate",
        "ingredients": [
            {"food_name": "Cơm trắng", "ingredient_name": "Cơm trắng", "quantity": 220, "unit": "g", "notes": "Cơm nóng"},
            {"food_name": "Má đùi gà", "ingredient_name": "Má đùi gà", "quantity": 140, "unit": "g", "notes": "Chiên hoặc nướng giòn"},
            {"food_name": "Dưa leo", "ingredient_name": "Dưa leo", "quantity": 50, "unit": "g", "notes": "Ăn kèm"},
            {"food_name": "Đồ chua cà rốt củ cải", "ingredient_name": "Đồ chua cà rốt củ cải", "quantity": 40, "unit": "g", "notes": "Ăn kèm"},
            {"food_name": "Mỡ hành", "ingredient_name": "Mỡ hành", "quantity": 10, "unit": "g", "notes": "Rưới nhẹ"},
            {"food_name": "Nước mắm (40 độ đạm)", "ingredient_name": "Nước mắm", "quantity": 10, "unit": "ml", "notes": "Nước chấm"},
        ],
    },
]


def to_decimal(value) -> Decimal:
    return Decimal(str(value))


def get_active_food(db, name_vi: str):
    return db.query(Food).filter(
        Food.name_vi == name_vi,
        Food.is_deleted == False
    ).first()


def get_active_recipe(db, name_vi: str):
    return db.query(Recipe).filter(
        Recipe.name_vi == name_vi,
        Recipe.is_deleted == False
    ).first()


def ensure_food_servings(db, food: Food, template_key: str) -> int:
    template = FOOD_SERVING_TEMPLATES.get(template_key, FOOD_SERVING_TEMPLATES["default_100g"])
    created = 0

    for serving_data in template:
        serving = db.query(FoodServing).filter(
            FoodServing.food_id == food.food_id,
            FoodServing.description == serving_data["description"]
        ).first()

        if serving is None:
            serving = FoodServing(
                food_id=food.food_id,
                description=serving_data["description"],
                serving_size_g=to_decimal(serving_data["size_g"]),
                is_default=serving_data["is_default"]
            )
            db.add(serving)
            created += 1
        else:
            serving.serving_size_g = to_decimal(serving_data["size_g"])
            serving.is_default = serving_data["is_default"]

    return created


def ensure_food_presets(db, food: Food, template_key: str | None) -> int:
    if not template_key:
        return 0

    template = PORTION_PRESET_TEMPLATES[template_key]
    created = 0

    for preset_data in template["sizes"]:
        preset = db.query(PortionPreset).filter(
            PortionPreset.food_id == food.food_id,
            PortionPreset.recipe_id == None,
            PortionPreset.size_label == preset_data["label"]
        ).first()

        if preset is None:
            preset = PortionPreset(
                food_id=food.food_id,
                recipe_id=None,
                size_label=preset_data["label"]
            )
            db.add(preset)
            created += 1

        preset.display_name_vi = preset_data["display_vi"]
        preset.display_name_en = preset_data["display_en"]
        preset.unit_type = template["unit_type"]
        preset.unit_display_vi = template["unit_display_vi"]
        preset.unit_display_en = template["unit_display_en"]
        preset.grams = preset_data["grams"]
        preset.is_default = preset_data["is_default"]
        preset.sort_order = preset_data["sort_order"]

    return created


def ensure_food(db, food_data: dict) -> Food:
    food = get_active_food(db, food_data["name_vi"])
    is_new = food is None

    if is_new:
        food = Food(
            name_vi=food_data["name_vi"],
            name_en=food_data.get("name_en"),
            category=food_data["category"],
            description=food_data.get("description"),
            cuisine_type=food_data.get("cuisine_type"),
            calories_per_100g=to_decimal(food_data["calories_per_100g"]),
            protein_per_100g=to_decimal(food_data.get("protein_per_100g", 0)),
            carbs_per_100g=to_decimal(food_data.get("carbs_per_100g", 0)),
            fat_per_100g=to_decimal(food_data.get("fat_per_100g", 0)),
            source="admin",
            is_verified=True
        )
        db.add(food)
        db.flush()
        logger.info("🆕 Food created: %s", food.name_vi)
    elif food_data.get("managed"):
        food.name_en = food_data.get("name_en")
        food.category = food_data["category"]
        food.description = food_data.get("description")
        food.cuisine_type = food_data.get("cuisine_type")
        food.calories_per_100g = to_decimal(food_data["calories_per_100g"])
        food.protein_per_100g = to_decimal(food_data.get("protein_per_100g", 0))
        food.carbs_per_100g = to_decimal(food_data.get("carbs_per_100g", 0))
        food.fat_per_100g = to_decimal(food_data.get("fat_per_100g", 0))
        food.is_verified = True
        logger.info("♻️ Food updated: %s", food.name_vi)

    ensure_food_servings(db, food, food_data.get("servings_template", "default_100g"))
    ensure_food_presets(db, food, food_data.get("portion_template"))
    return food


def soft_delete_legacy_dish_foods(db) -> int:
    """
    Older versions of this script created prepared dishes as foods.

    We now keep prepared dishes in `recipes`, so those legacy food rows should be
    hidden from search while preserving historical references/log snapshots.
    """
    cleaned = 0

    legacy_rows = db.query(Food).filter(
        Food.name_vi.in_(LEGACY_DISH_FOOD_NAMES),
        Food.is_deleted == False
    ).all()

    for food in legacy_rows:
        if food.category != "prepared_meal":
            continue

        food.soft_delete()
        cleaned += 1
        logger.info("🧹 Soft-deleted legacy dish food: %s", food.name_vi)

    return cleaned


def ensure_recipe_presets(db, recipe: Recipe, template_key: str) -> int:
    template = PORTION_PRESET_TEMPLATES[template_key]
    created = 0

    for preset_data in template["sizes"]:
        preset = db.query(PortionPreset).filter(
            PortionPreset.recipe_id == recipe.recipe_id,
            PortionPreset.food_id == None,
            PortionPreset.size_label == preset_data["label"]
        ).first()

        if preset is None:
            preset = PortionPreset(
                recipe_id=recipe.recipe_id,
                food_id=None,
                size_label=preset_data["label"]
            )
            db.add(preset)
            created += 1

        preset.display_name_vi = preset_data["display_vi"]
        preset.display_name_en = preset_data["display_en"]
        preset.unit_type = template["unit_type"]
        preset.unit_display_vi = template["unit_display_vi"]
        preset.unit_display_en = template["unit_display_en"]
        preset.grams = preset_data["grams"]
        preset.is_default = preset_data["is_default"]
        preset.sort_order = preset_data["sort_order"]

    return created


def sync_recipe_ingredients(db, recipe: Recipe, recipe_data: dict):
    existing_ingredients = {
        ingredient.ingredient_name.lower(): ingredient
        for ingredient in db.query(RecipeIngredient).filter(
            RecipeIngredient.recipe_id == recipe.recipe_id
        ).all()
    }

    touched_names = set()

    for order_index, ingredient_data in enumerate(recipe_data["ingredients"]):
        ingredient_name = ingredient_data["ingredient_name"]
        food = get_active_food(db, ingredient_data["food_name"])
        if food is None:
            raise ValueError(
                f"Missing food dependency '{ingredient_data['food_name']}' for recipe '{recipe.name_vi}'"
            )

        key = ingredient_name.lower()
        ingredient = existing_ingredients.get(key)

        if ingredient is None:
            ingredient = RecipeIngredient(
                recipe_id=recipe.recipe_id,
                ingredient_name=ingredient_name,
                order_index=order_index
            )
            db.add(ingredient)

        ingredient.food_id = food.food_id
        ingredient.quantity = to_decimal(ingredient_data["quantity"])
        ingredient.unit = ingredient_data["unit"]
        ingredient.notes = ingredient_data.get("notes")
        ingredient.order_index = order_index
        touched_names.add(key)

    if recipe.source == SCRIPT_SOURCE:
        for key, ingredient in existing_ingredients.items():
            if key not in touched_names:
                db.delete(ingredient)



def ensure_recipe(db, recipe_data: dict) -> Recipe:
    recipe = get_active_recipe(db, recipe_data["name_vi"])
    is_new = recipe is None

    if is_new:
        # Chỉ lấy các trường hợp hợp lệ cho Recipe
        allowed_fields = {
            'name_vi', 'name_en', 'description', 'category', 'cuisine_type',
            'prep_time_minutes', 'cook_time_minutes', 'servings', 'difficulty_level',
            'instructions', 'instructions_steps', 'calories_per_serving', 'protein_per_serving',
            'carbs_per_serving', 'fat_per_serving', 'fiber_per_serving', 'image_url', 'video_url',
            'source', 'is_verified', 'is_public', 'created_by', 'tags', 'view_count', 'favorite_count', 'is_deleted', 'deleted_at'
        }
        recipe_data_clean = {k: v for k, v in recipe_data.items() if k in allowed_fields}
        # Đảm bảo category đã normalize, không None
        recipe_data_clean["category"] = normalize_category(recipe_data_clean.get("category")) or "Other"
        recipe = Recipe(**recipe_data_clean)
        db.add(recipe)
        db.flush()  # Đảm bảo recipe_id đã có trước khi thêm ingredients
        logger.info("🆕 Recipe created: %s", recipe.name_vi)
    elif recipe.created_by is not None:
        logger.warning("⏭️ Skipping user-owned recipe: %s", recipe.name_vi)
        return recipe

    # --- Gán tất cả các field (bao gồm Category) ---
    recipe.name_en = recipe_data.get("name_en")
    recipe.description = recipe_data.get("description")
    
    # Đảm bảo normalize_category luôn trả về giá trị (vd: "Other") nếu input là None
    recipe.category = normalize_category(recipe_data.get("category"))
    
    recipe.cuisine_type = recipe_data.get("cuisine_type")
    recipe.prep_time_minutes = recipe_data.get("prep_time_minutes")
    recipe.cook_time_minutes = recipe_data.get("cook_time_minutes")
    recipe.servings = recipe_data.get("servings", 1)
    recipe.difficulty_level = recipe_data.get("difficulty_level")
    recipe.instructions = recipe_data.get("instructions")
    recipe.instructions_steps = recipe_data.get("instructions_steps")
    recipe.tags = recipe_data.get("tags", [])
    recipe.is_verified = True
    recipe.is_public = True
    recipe.source = SCRIPT_SOURCE

    # --- Bây giờ mới Flush ---
    sync_recipe_ingredients(db, recipe, recipe_data)
    
    try:
        db.flush() # Flush ở đây là an toàn vì category đã có giá trị
    except Exception as e:
        logger.error("❌ Error flushing recipe %s: %s", recipe.name_vi, str(e))
        raise e

    calculate_recipe_nutrition(db, recipe)
    ensure_recipe_presets(db, recipe, recipe_data["portion_template"])
    
    return recipe


def seed_vietnamese_core_dataset(dry_run: bool = False):
    # Chuẩn hóa category cho toàn bộ CORE_RECIPES trước khi seed
    for recipe in CORE_RECIPES:
        cat = recipe.get("category")
        if not cat:
            logger.warning(f"⚠️ Recipe '{recipe.get('name_vi')}' missing category, set to 'Other'")
            cat = "Other"
        recipe["category"] = normalize_category(cat)
    db = SessionLocal()

    created_foods = 0
    created_recipes = 0
    cleaned_legacy_foods = 0

    try:
        logger.info("🚀 Seeding Vietnamese core dataset...")
        logger.info("   Dry run: %s", dry_run)

        for food_data in CORE_FOODS:
            food_before = get_active_food(db, food_data["name_vi"])
            ensure_food(db, food_data)
            if food_before is None:
                created_foods += 1

        db.flush()

        cleaned_legacy_foods = soft_delete_legacy_dish_foods(db)

        for recipe_data in CORE_RECIPES:
            recipe_before = get_active_recipe(db, recipe_data["name_vi"])
            ensure_recipe(db, recipe_data)
            if recipe_before is None:
                created_recipes += 1

        if dry_run:
            logger.info("🔄 Dry run complete, rolling back changes")
            db.rollback()
        else:
            db.commit()
            logger.info("💾 Changes committed")

        logger.info("✅ Vietnamese core dataset ready")
        logger.info("   Foods created: %s", created_foods)
        logger.info("   Recipes created: %s", created_recipes)
        logger.info("   Legacy dish-food rows soft-deleted: %s", cleaned_legacy_foods)
        logger.info("   Managed dish names: %s", ", ".join(recipe["name_vi"] for recipe in CORE_RECIPES))
    except Exception:
        db.rollback()
        logger.exception("❌ Failed to seed Vietnamese core dataset")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_vietnamese_core_dataset(dry_run="--dry-run" in sys.argv)
