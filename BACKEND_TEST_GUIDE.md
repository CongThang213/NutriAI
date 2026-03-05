# 🧪 NutriAI Backend - Hướng Dẫn Test Thủ Công

## 📋 Mục Lục
- [Chuẩn Bị](#chuẩn-bị)
- [Module 1: Authentication](#module-1-authentication)
- [Module 2: User Profile & Goals](#module-2-user-profile--goals)
- [Module 3: Food Database](#module-3-food-database)
- [Module 4: Food Logging](#module-4-food-logging)
- [Module 5: Recipes & Ingredient Matching](#module-5-recipes--ingredient-matching)
- [Module 6: Meal Planning](#module-6-meal-planning)
- [Module 7: Analytics](#module-7-analytics)
- [Troubleshooting](#troubleshooting)

---

## Chuẩn Bị

### 1. Khởi động Backend
```bash
cd /home/light/nutriai-project
docker compose up -d
```

### 2. Kiểm tra services đang chạy
```bash
docker ps
# Nên thấy: postgres, redis, backend, ai_services, qdrant
```

### 3. Truy cập Swagger UI
- **URL**: http://localhost:8000/docs
- **Swagger UI** cung cấp giao diện test tất cả API endpoints

### 4. Công cụ test
**Option 1: Swagger UI** (Khuyến nghị cho người mới)
- Mở trình duyệt → http://localhost:8000/docs
- Click endpoint → "Try it out" → Nhập data → "Execute"

**Option 2: curl** (Command line)
```bash
# Ví dụ
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"Test1234","full_name":"Test User"}'
```

**Option 3: Postman / Insomnia**
- Import từ Swagger: http://localhost:8000/openapi.json

---

## Module 1: Authentication

### 1.1 Đăng ký người dùng mới

**Endpoint**: `POST /auth/register`

**Swagger UI**:
1. Mở http://localhost:8000/docs#/Authentication/register_auth_register_post
2. Click "Try it out"
3. Nhập:
```json
{
  "email": "test001@nutriai.com",
  "password": "TestPass1234",
  "full_name": "Nguyễn Văn A"
}
```
4. Click "Execute"

**Kết quả mong đợi**: 
- Status: `201 Created`
- Response chứa `user_id`, `email`, `full_name`

**Lưu ý**:
- Password phải ≥ 8 ký tự, có chữ hoa và số
- Email phải unique

---

### 1.2 Đăng nhập

**Endpoint**: `POST /auth/login`

**Request**:
```json
{
  "email": "test001@nutriai.com",
  "password": "TestPass1234"
}
```

**Kết quả mong đợi**:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 900
}
```

**⚠️ QUAN TRỌNG**: 
- **Lưu lại `access_token`** để dùng cho các request tiếp theo
- Token hết hiệu lực sau 15 phút

---

### 1.3 Authorize trong Swagger UI

Sau khi có token:
1. Click nút **"Authorize"** (🔓) ở góc phải trên
2. Nhập: `Bearer <your_token_here>`
   - Ví dụ: `Bearer eyJhbGciOiJIUzI1NiIs...`
3. Click "Authorize" → "Close"

**Giờ tất cả endpoint có khóa 🔒 đều có thể test!**

---

### 1.4 Refresh Token

**Endpoint**: `POST /auth/refresh`

**Request**:
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIs..."
}
```

**Kết quả**: Token mới khi access token hết hạn

---

## Module 2: User Profile & Goals

### 2.1 Cập nhật Profile

**Endpoint**: `PATCH /users/me/profile`

**Request**:
```json
{
  "date_of_birth": "1995-03-15",
  "gender": "male",
  "height_cm": 175,
  "activity_level": "moderately_active"
}
```

**Activity Levels**:
- `sedentary` - Ít vận động
- `lightly_active` - Vận động nhẹ
- `moderately_active` - Vận động vừa
- `very_active` - Vận động nhiều
- `extra_active` - Vận động cực nhiều

---

### 2.2 Xem Profile (với Age & BMI tự động)

**Endpoint**: `GET /users/me/profile`

**Kết quả mong đợi**:
```json
{
  "profile_id": "...",
  "user_id": "...",
  "date_of_birth": "1995-03-15",
  "gender": "male",
  "height_cm": 175,
  "activity_level": "moderately_active",
  "age": 30,
  "bmi": 22.9,
  "bmi_category": "normal"
}
```

**Lưu ý**: BMI chỉ hiện khi có cân nặng (xem 4.3)

---

### 2.3 Tạo Goal (tự động tính calorie)

**Endpoint**: `POST /users/me/goals`

**Request**:
```json
{
  "goal_type": "weight_loss",
  "current_weight_kg": 70,
  "target_weight_kg": 65,
  "target_date": "2026-06-01"
}
```

**Goal Types**:
- `weight_loss` - Giảm cân
- `weight_gain` - Tăng cân
- `maintain` - Duy trì
- `healthy_lifestyle` - Sống khỏe

**Kết quả mong đợi**:
```json
{
  "goal_id": "...",
  "goal_type": "weight_loss",
  "daily_calorie_target": 1800,
  "protein_target_g": 90,
  "carbs_target_g": 202,
  "fat_target_g": 60
}
```

**Backend tự động tính toán** dựa trên:
- Chiều cao, cân nặng, tuổi
- Mức độ vận động
- Loại mục tiêu

---

## Module 3: Food Database

### 3.1 Tìm kiếm món ăn (Tiếng Việt)

**Endpoint**: `GET /foods/search`

**Swagger UI**:
- Query Parameters:
  - `q`: `cơm` (từ khóa tìm kiếm)
  - `limit`: `10`

**Kết quả mong đợi**:
```json
{
  "foods": [
    {
      "food_id": "...",
      "name_vi": "Cơm trắng",
      "name_en": "White rice",
      "category": "grains",
      "calories_per_100g": 130,
      "protein_per_100g": 2.7,
      "carbs_per_100g": 28.2,
      "fat_per_100g": 0.3
    }
  ],
  "total": 15
}
```

**Thử với các từ khóa**:
- `gà` → Tìm các món gà
- `rau` → Rau củ
- `trứng` → Món trứng
- `phở` → Phở các loại

---

### 3.2 Xem chi tiết món ăn + servings

**Endpoint**: `GET /foods/{food_id}`

**Kết quả**:
```json
{
  "food_id": "...",
  "name_vi": "Cơm trắng",
  "servings": [
    {
      "serving_id": "...",
      "serving_name": "100g",
      "serving_size_g": 100
    },
    {
      "serving_id": "...",
      "serving_name": "1 bát (200g)",
      "serving_size_g": 200
    }
  ]
}
```

---

### 3.3 Lấy danh mục món ăn

**Endpoint**: `GET /foods/categories`

**Kết quả**: Danh sách 31 categories (grains, vegetables, meat, seafood...)

---

### 3.4 Tra barcode

**Endpoint**: `GET /foods/barcode/{barcode}`

**Ví dụ**: `/foods/barcode/8935174413380`

---

## Module 4: Food Logging

### 4.1 Log món ăn (3 cách)

**Endpoint**: `POST /food-logs`

**Cách 1: Với serving_id**
```json
{
  "food_id": "39faa9ec-7845-4b29-be88-2ddcad5a4cbb",
  "serving_id": "12345678-1234-1234-1234-123456789012",
  "meal_type": "breakfast",
  "meal_date": "2026-02-28",
  "quantity": 1.5,
  "notes": "Bữa sáng ngon"
}
```

**Cách 2: Với serving_size_g (linh hoạt hơn)**
```json
{
  "food_id": "39faa9ec-7845-4b29-be88-2ddcad5a4cbb",
  "serving_size_g": 150,
  "meal_type": "lunch",
  "meal_date": "2026-02-28",
  "quantity": 1.0
}
```

**Cách 3: Chỉ food_id (dùng serving mặc định)**
```json
{
  "food_id": "39faa9ec-7845-4b29-be88-2ddcad5a4cbb",
  "meal_type": "dinner",
  "meal_date": "2026-02-28",
  "quantity": 2.0
}
```

**Meal Types**:
- `breakfast` - Bữa sáng
- `lunch` - Bữa trưa
- `dinner` - Bữa tối
- `snack` - Bữa phụ

**Kết quả**:
```json
{
  "log_id": "...",
  "food_name": "Cơm trắng",
  "calories": 390,
  "protein_g": 8.1,
  "carbs_g": 84.6,
  "fat_g": 0.9,
  "meal_type": "breakfast",
  "meal_date": "2026-02-28"
}
```

---

### 4.2 Xem tổng hợp dinh dưỡng theo ngày

**Endpoint**: `GET /food-logs/summary`

**Query**: `?date=2026-02-28`

**Kết quả**:
```json
{
  "date": "2026-02-28",
  "total_calories": 1850,
  "total_protein": 75.5,
  "total_carbs": 220.8,
  "total_fat": 55.2,
  "meal_count": 8,
  "meals_by_type": {
    "breakfast": 2,
    "lunch": 3,
    "dinner": 2,
    "snack": 1
  }
}
```

---

### 4.3 Log cân nặng

**Endpoint**: `POST /food-logs/weight`

**Request**:
```json
{
  "weight_kg": 70.5,
  "measured_date": "2026-02-28",
  "notes": "Sáng, sau ăn sáng"
}
```

---

### 4.4 Lịch sử cân nặng

**Endpoint**: `GET /food-logs/weight/history`

**Query**: `?days=30` (30 ngày gần nhất)

---

## Module 5: Recipes & Ingredient Matching

### 5.1 Lấy danh sách công thức

**Endpoint**: `GET /api/recipes`

**Query Parameters**:
- `limit`: `10`
- `category`: `main_dish`, `soup`, `salad`, `dessert`, `beverage`

---

### 5.2 Xem chi tiết công thức

**Endpoint**: `GET /api/recipes/{recipe_id}`

**Kết quả**:
```json
{
  "recipe_id": "...",
  "name_vi": "Canh chua cá",
  "description": "...",
  "prep_time_minutes": 15,
  "cook_time_minutes": 20,
  "servings": 4,
  "ingredients": [
    {
      "food_id": "...",
      "food_name": "Cá lóc",
      "quantity_grams": 300
    }
  ],
  "instructions_steps": [
    {
      "step_number": 1,
      "instruction": "Sơ chế cá..."
    }
  ],
  "nutrition_per_serving": {
    "calories": 150,
    "protein_g": 18.5,
    "carbs_g": 8.2,
    "fat_g": 5.1
  }
}
```

---

### 5.3 🔥 Ingredient Matching (USP - Tính năng độc quyền)

**Endpoint**: `POST /api/recipes/match-by-ingredients`

**Mục đích**: Đưa nguyên liệu bạn có → Gợi ý món nấu được

**Workflow Test**:

1. **Lấy một món từ recipe**:
```bash
GET /api/recipes?limit=1
```

2. **Copy các `food_id` từ ingredients**

3. **Gọi Match API**:
```json
{
  "ingredient_ids": [
    "39faa9ec-7845-4b29-be88-2ddcad5a4cbb",
    "48b12345-1234-1234-1234-123456789abc"
  ],
  "min_match_score": 0.3,
  "limit": 10
}
```

**Kết quả**:
```json
{
  "query_ingredient_count": 2,
  "matches": [
    {
      "recipe_id": "...",
      "name_vi": "Canh chua cá lóc",
      "match_score": 0.85,
      "matched_ingredient_count": 7,
      "total_ingredient_count": 8,
      "missing_ingredients": ["Rau ngổ"]
    }
  ]
}
```

**Match Score Giải Thích**:
- `1.0` = Có đủ 100% nguyên liệu
- `0.8` = Có 80% nguyên liệu, thiếu 20%
- `0.3` = Có 30% nguyên liệu (ngưỡng tối thiểu)

---

## Module 6: Meal Planning

### 6.1 🔥 Tạo Meal Plan (USP - AI-powered)

**Endpoint**: `POST /api/v1/meal-plans/generate`

**Query Parameters**:
- `plan_name`: `Kế hoạch tuần 1`
- `days`: `7` (1-30 ngày)

**Request Body** (optional):
```json
{
  "preferences": {
    "avoid_foods": ["Tôm", "Cua"],
    "prefer_categories": ["vegetables", "lean_meat"]
  }
}
```

**Kết quả**:
```json
{
  "plan_id": "...",
  "plan_name": "Kế hoạch tuần 1",
  "start_date": "2026-02-28",
  "end_date": "2026-03-06",
  "total_days": 7,
  "items": [
    {
      "day_number": 1,
      "meal_type": "breakfast",
      "recipe_id": "...",
      "recipe_name": "Phở gà",
      "calories": 350
    }
    // ... 21 meals (7 ngày × 3 bữa)
  ]
}
```

**Backend tự động**:
- Cân bằng calories theo goal
- Đa dạng món ăn
- Phân bổ macro (protein/carbs/fat)

---

### 6.2 Xem Meal Plan đã tạo

**Endpoint**: `GET /api/v1/meal-plans/{plan_id}`

---

### 6.3 Shopping List (Danh sách đi chợ)

**Endpoint**: `GET /api/v1/meal-plans/{plan_id}/shopping-list`

**Kết quả**:
```json
{
  "plan_id": "...",
  "shopping_list": {
    "ingredients": [
      {
        "food_id": "...",
        "food_name": "Thịt gà",
        "total_quantity_grams": 1500,
        "used_in_meals": 5
      }
    ]
  }
}
```

---

### 6.4 Phân tích Meal Plan

**Endpoint**: `GET /api/v1/meal-plans/{plan_id}/analysis`

**Kết quả**: Thống kê calories/macros cho toàn kế hoạch

---

## Module 7: Analytics

### 7.1 Xu hướng dinh dưỡng

**Endpoint**: `GET /api/v1/analytics/nutrition-trends`

**Query**:
```
?start_date=2026-02-01&end_date=2026-02-28&group_by=day
```

**Group By Options**:
- `day` - Theo ngày
- `week` - Theo tuần
- `month` - Theo tháng

---

### 7.2 Biến động cân nặng

**Endpoint**: `GET /api/v1/analytics/weight-progress`

**Query**: `?days=30`

---

### 7.3 Phân bổ Macro

**Endpoint**: `GET /api/v1/analytics/macro-distribution`

**Query**:
```
?start_date=2026-02-01&end_date=2026-02-28
```

**Kết quả**:
```json
{
  "period": "2026-02-01 to 2026-02-28",
  "total_calories": 48500,
  "protein_percentage": 25.5,
  "carbs_percentage": 52.3,
  "fat_percentage": 22.2
}
```

---

### 7.4 So sánh Calorie với Goal

**Endpoint**: `GET /api/v1/analytics/calorie-comparison`

---

### 7.5 Thói quen ăn uống

**Endpoint**: `GET /api/v1/analytics/meal-patterns`

**Query**: `?days=7`

---

### 7.6 Tiến độ đạt mục tiêu

**Endpoint**: `GET /api/v1/analytics/goal-progress`

---

### 7.7 Món ăn thường xuyên

**Endpoint**: `GET /api/v1/analytics/food-frequency`

**Query**: `?days=30&limit=10`

---

### 7.8 Tổng kết tuần

**Endpoint**: `GET /api/v1/analytics/weekly-summary`

---

## Troubleshooting

### ❌ 401 Unauthorized
**Nguyên nhân**: Token chưa được authorize hoặc hết hạn

**Giải pháp**:
1. Login lại lấy token mới
2. Click "Authorize" trong Swagger UI
3. Nhập: `Bearer <token>`

---

### ❌ 422 Validation Error
**Nguyên nhân**: Dữ liệu gửi lên không đúng format

**Kiểm tra**:
- Password có đủ 8+ ký tự, chữ hoa, số?
- Date format đúng `YYYY-MM-DD`?
- Enum values đúng không? (meal_type, goal_type...)

---

### ❌ 404 Not Found
**Nguyên nhân**: ID không tồn tại

**Giải pháp**:
- Copy đúng UUID từ response trước
- Kiểm tra data có tồn tại không

---

### ❌ 500 Internal Server Error
**Nguyên nhân**: Lỗi backend

**Debug**:
```bash
# Xem logs
docker logs nutriai-backend -f

# Hoặc
docker compose logs backend -f
```

---

### 🔄 Reset Database (nếu cần)

```bash
cd /home/light/nutriai-project/backend
docker compose down -v  # Xóa volumes
docker compose up -d     # Tạo lại
```

---

## 🎯 Test Checklist

Đánh dấu các module đã test:

- [ ] Authentication (Register, Login, Refresh)
- [ ] Profile (Update, Get với Age/BMI)
- [ ] Goals (Create với auto-calculation)
- [ ] Food Search (Tiếng Việt)
- [ ] Food Logging (3 cách: serving_id, serving_size_g, default)
- [ ] Weight Logging
- [ ] Daily Summary
- [ ] Recipes List & Detail
- [ ] Ingredient Matching (USP)
- [ ] Meal Plan Generation (USP)
- [ ] Shopping List
- [ ] Analytics (8 endpoints)

---

## 📞 Support

**Swagger UI**: http://localhost:8000/docs
**Backend Logs**: `docker logs nutriai-backend -f`
**Database**: PostgreSQL port 5432

---

**Happy Testing! 🚀**
