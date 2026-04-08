# NutriAI Web App Build Guide

Ngay cap nhat: 2026-04-04
Pham vi: web_app (u tien web truoc, admin chi co tren web)

## 1. Muc tieu tai lieu
Tai lieu nay dung de tra loi nhanh cac cau hoi:
- User co the lam gi tren web-app?
- Moi man hinh can chuc nang gi?
- Moi man hinh goi API nao?
- Xay FE theo thu tu nao de tiet kiem thoi gian?
- Phan nao dung chung cho web va mobile, phan nao chi co tren web?

Muc tieu: chi can mo file nay ra la co the bat tay build web-app ngay, khong can doc lai toan bo backend + AI.

## 2. Tong quan san pham
NutriAI la he thong dinh duong thong minh gom:
- Backend: source of truth cho user, goal, food log, meal plan, recipe, analytics.
- AI services: vision, chat, AI insights, RAG, function calling.
- Web app: giao dien chinh cho user + admin.
- Mobile app: giao dien user nhu web, nhung khong co admin.

Nguyen tac thiet ke:
- Server la source of truth cho identity.
- FE khong tu suy dien user_id.
- FE chi render state + call API + xu ly ui/ux.
- Business logic nam o backend/ai services, khong nam o FE.

## 3. Nhom nguoi dung
### 3.1 User thuong
User thuong la nguoi dung cuoi, co cac nhom nhu:
- Nguoi muon theo doi calories/macros.
- Nguoi muon log bua an hang ngay.
- Nguoi muon dung anh de nhan dien mon an.
- Nguoi muon lap meal plan.
- Nguoi muon hoi chatbot ve dinh duong.
- Nguoi muon xem tien trinh can nang va goal.

### 3.2 Admin
Admin chi co tren web:
- Quan ly user.
- Kich hoat/vo hieu hoa user.
- Cap quyen admin.
- Xoa user.
- Theo doi thong ke he thong.

## 4. User journey tong quat
### 4.1 Luong user moi
1. Register.
2. Login.
3. Onboarding.
4. Nhap profile co ban.
5. Tao goal dinh duong.
6. Vao dashboard.

### 4.2 Luong user hang ngay
1. Mo dashboard.
2. Xem calo/macros hom nay.
3. Log bua an.
4. Xem log da an.
5. Cap nhat can nang neu can.
6. Xem gợi y bua tiep theo.
7. Hoi chat AI neu muon.

### 4.3 Luong user lap ke hoach an uong
1. Vao meal plan.
2. Generate meal plan.
3. Xem shopping list.
4. Xem analysis meal plan.
5. Regenerate 1 ngay neu muon doi mon.

### 4.4 Luong user dung AI vision
1. Upload anh mon an.
2. AI nhan dien mon.
3. Chon portion.
4. Tinh nutrition.
5. Log meal vao backend.

### 4.5 Luong admin
1. Dang nhap bang tai khoan admin.
2. Vao admin users.
3. Xem danh sach user va stats.
4. Search/filter user.
5. Bat/tat active.
6. Cap/thu hoi admin.
7. Xoa user neu can.

## 5. Sitemap web-app
```mermaid
flowchart TD
  A[Login / Register] --> B[Onboarding]
  B --> C[Dashboard]

  C --> D[Food Log]
  C --> E[Meal Plans]
  C --> F[Recipes]
  C --> G[Analytics]
  C --> H[Profile]
  C --> I[Chat AI]
  C --> J[Vision AI]
  C --> K[Admin Users]
```

## 6. Trang can co tren web
### 6.1 Public / Auth
- Login
- Register
- Onboarding

### 6.2 User protected
- Dashboard
- Food Log
- Recipes
- Recipe Detail
- Meal Plans
- Analytics
- Profile
- AI Chat widget hoac page
- Vision flow UI

### 6.3 Admin only
- Admin Users
- Admin stats panel

## 7. Khung giao dien de build
### 7.1 Layout
- AuthLayout: dung cho login/register/onboarding.
- AppLayout: dung cho user protected area.
- Sidebar: navigation chinh.
- AdminGuard: chan route admin neu khong phai admin.
- Chat widget: co the noi trong AppLayout.

### 7.2 Cac khu vuc UI
- Top summary cards.
- Main content cards.
- Tables cho log/meal plan/admin.
- Modal cho log weight, select portion, confirm delete.
- Tabs/filter chips cho search/filter.
- Charts cho analytics.

## 8. Luong API theo tung man hinh
### 8.1 Login / Register
Muc tieu:
- Dang nhap, dang ky, luu token, lay profile current user.

API:
- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `GET /api/v1/auth/me`
- `POST /api/v1/auth/logout`
- `POST /api/v1/auth/refresh`

FE phai lam:
- Validate email/password.
- Luu access token + refresh token.
- Auto attach Authorization header.
- Redirect sau dang nhap.

### 8.2 Onboarding
Muc tieu:
- Tao profile va goal ban dau.

API:
- `GET /api/v1/users/me/profile`
- `PATCH /api/v1/users/me/profile`
- `POST /api/v1/users/me/goals`
- `GET /api/v1/users/me/goals/active`

FE phai lam:
- Form nhap ho ten, sinh ngay, chieu cao, can nang, gioi tinh.
- Form chon goal type.
- Neu update xong thi di dashboard.

### 8.3 Dashboard
Muc tieu:
- Nhan biet ngay hom nay user da an gi, dang o muc nao, can lam gi tiep.

API:
- `GET /api/v1/food-logs/summary?meal_date=YYYY-MM-DD`
- `GET /api/v1/food-logs/?meal_date=YYYY-MM-DD`
- `GET /api/v1/food-logs/weight/latest`
- `GET /api/v1/food-logs/weight`
- `GET /api/v1/recommendations/next-meal?meal_type=...&date=...`
- `GET /api/v1/analytics/weekly-summary`
- `GET /api/v1/analytics/macro-distribution`

FE phai lam:
- Greeting + date.
- Macro cards.
- Donut chart macros.
- List bua da log hom nay.
- Card goi y bua tiep theo.
- Card can nang gan nhat + sparkline.
- Quick actions: log meal, meal plan, analytics, chat AI.

### 8.4 Food Log
Muc tieu:
- User log bua an thu cong hoac tu vision.

API:
- `GET /api/v1/foods/search?q=...`
- `GET /api/v1/foods/categories`
- `GET /api/v1/foods/{food_id}/portions`
- `GET /api/v1/recipes/search?q=...`
- `GET /api/v1/recipes/{recipe_id}/portions`
- `POST /api/v1/food-logs/`
- `GET /api/v1/food-logs/?meal_date=YYYY-MM-DD`
- `GET /api/v1/food-logs/summary?meal_date=YYYY-MM-DD`
- `DELETE /api/v1/food-logs/{log_id}`
- `POST /api/v1/food-logs/weight`
- `GET /api/v1/food-logs/weight`
- `GET /api/v1/food-logs/weight/latest`

FE phai lam:
- Tim food/recipe.
- Chon portion.
- Nhap so luong.
- Xac nhan log.
- Xoa log.
- Modal ghi can nang.
- Daily log panel.

### 8.5 Meal Plans
Muc tieu:
- Tao ke hoach an, xem moi ngay, xem shopping list.

API:
- `POST /api/v1/meal-plans/generate`
- `GET /api/v1/meal-plans`
- `GET /api/v1/meal-plans/{plan_id}`
- `GET /api/v1/meal-plans/{plan_id}/analysis`
- `GET /api/v1/meal-plans/{plan_id}/shopping-list`
- `POST /api/v1/meal-plans/{plan_id}/regenerate-day`
- `PATCH /api/v1/meal-plans/{plan_id}/complete`
- `DELETE /api/v1/meal-plans/{plan_id}`

FE phai lam:
- Form generate: plan name, days, preferences.
- Detail page theo ngay.
- Shopping list page hoac drawer.
- Analysis section.
- Regenerate day action.
- Complete/delete action.

### 8.6 Recipes
Muc tieu:
- Tra cuu recipe, xem chi tiet, luu favorite, thay the nguyen lieu, tao shopping list.

API:
- `GET /api/v1/recipes`
- `GET /api/v1/recipes/search?q=...`
- `GET /api/v1/recipes/categories`
- `GET /api/v1/recipes/popular`
- `GET /api/v1/recipes/recommendations`
- `GET /api/v1/recipes/{id}`
- `GET /api/v1/recipes/{id}/portions`
- `GET /api/v1/recipes/{id}/substitutions`
- `GET /api/v1/recipes/favorites/my`
- `POST /api/v1/recipes/{id}/favorite`
- `DELETE /api/v1/recipes/{id}/favorite`
- `POST /api/v1/recipes/match-ingredients`
- `POST /api/v1/recipes/shopping-list`

Admin-only API:
- `POST /api/v1/recipes`
- `PATCH /api/v1/recipes/{id}`
- `DELETE /api/v1/recipes/{id}`
- `PATCH /api/v1/recipes/{id}/verify`

FE phai lam:
- Search bar + filter category.
- Recipe card grid.
- Detail page voi macro, ingredients, steps, portions.
- Favorite toggle.
- Match ingredients panel.
- Shopping list generator.

### 8.7 Analytics
Muc tieu:
- Cho user thay ro tien do va hanh vi an uong.

API:
- `GET /api/v1/analytics/nutrition-trends?start_date=...&end_date=...&group_by=day|week|month`
- `GET /api/v1/analytics/weight-progress?days=...`
- `GET /api/v1/analytics/macro-distribution?start_date=...&end_date=...`
- `GET /api/v1/analytics/calorie-comparison?start_date=...&end_date=...`
- `GET /api/v1/analytics/meal-patterns?days=...`
- `GET /api/v1/analytics/goal-progress`
- `GET /api/v1/analytics/food-frequency?start_date=...&end_date=...`
- `GET /api/v1/analytics/weekly-summary`

FE phai lam:
- Date range selector.
- Line chart calories/weight.
- Bar chart meal pattern.
- Goal progress card.
- Weekly summary text.

### 8.8 AI Vision
Muc tieu:
- User upload anh, AI nhan dien, chon portion, tinh nutrition, log meal.

API:
- `POST /vision/analyze`
- `POST /vision/calculate-nutrition`
- `POST /vision/log-meal`
- `GET /vision/health`

FE phai lam:
- File picker / camera upload.
- Preview image.
- Show analyzed food.
- Show portion presets.
- Select portion.
- Log meal action.
- Error state neu AI can retry.

### 8.9 AI Chat
Muc tieu:
- User hoi dinh duong, moi day, meal plan, giai thich mon an, hoi theo anh.

API:
- `POST /chat/ask`
- `POST /chat/rag`
- `POST /chat/function-calling`
- `POST /chat/with-vision`
- `GET /chat/health`
- `GET /chat/collection/info`

FE phai lam:
- Chat widget co history.
- Support session.
- Support user_context.
- Support question theo anh.
- Show sources neu co.

### 8.10 Admin users
Muc tieu:
- Quan ly user tren web.

API:
- `GET /api/v1/admin/stats`
- `GET /api/v1/admin/users`
- `GET /api/v1/admin/users/{user_id}`
- `PATCH /api/v1/admin/users/{user_id}/status`
- `DELETE /api/v1/admin/users/{user_id}`

FE phai lam:
- Stats cards.
- Search/filter user.
- Table list user.
- Update active/admin status.
- Delete confirmation.
- Route guard admin.

## 9. Cac component nen co
### 9.1 Layout
- `AuthLayout`
- `AppLayout`
- `Sidebar`
- `AdminGuard`
- `TopBar`
- `PageSection`

### 9.2 Common UI
- `StatCard`
- `InfoCard`
- `LoadingState`
- `ErrorState`
- `EmptyState`
- `ConfirmDialog`
- `FilterBar`
- `DateRangePicker`
- `TagChip`
- `ActionButton`
- `DataTable`
- `Modal`

### 9.3 Feature UI
- `MacroCard`
- `MacroRing`
- `WeightSparkline`
- `DailyLogPanel`
- `FoodImageAnalyzer`
- `PortionModal`
- `NutritionChatWidget`
- `AIInsightsPanel`
- `RecipeCard`
- `MatchIngredientsPanel`

## 10. Cac store / hook can chot
### 10.1 Auth state
- access token
- refresh token
- current user
- logout

### 10.2 Query state
- react-query cho fetch data.
- cache theo key ro rang.

### 10.3 UI state
- selected date.
- selected meal type.
- selected portion.
- search input.
- filter input.
- modal open/close.
- admin filter states.

## 11. Thu tu xay dung web truoc
### Phase 1: Nen tang
1. Auth + store.
2. AppLayout + Sidebar + route guard.
3. API client dong bo contract.
4. Loading/error/empty states.

### Phase 2: Core user flow
1. Dashboard.
2. Food Log.
3. Profile + Goal.
4. Weight log.

### Phase 3: Content flow
1. Recipes.
2. Meal Plans.
3. Analytics.

### Phase 4: AI flow
1. Vision upload.
2. AI chat.
3. AI insights.

### Phase 5: Admin web-only
1. Admin users page.
2. Admin stats.
3. Admin guard.

## 12. Luu y khi code FE
- FE chi goi API, khong tinh business logic thay backend.
- Khong gui `user_id` de quyet dinh ownership.
- Luon gui Authorization Bearer cho endpoint auth.
- Dung canonical `/api/v1/*` voi backend.
- AI chat/vision co contract rieng, can map dung field `question`, `query`, `meal_date`.
- Neu API nao return 401, frontend can refresh token tu dong qua axios interceptor.

## 13. Mau flow de team FE ban theo
### 13.1 User flow
```mermaid
sequenceDiagram
  participant U as User
  participant FE as Web App
  participant BE as Backend
  participant AI as AI Service

  U->>FE: Login
  FE->>BE: /auth/login
  BE-->>FE: tokens + user
  U->>FE: Onboarding
  FE->>BE: /users/me/profile + /users/me/goals
  U->>FE: Dashboard
  FE->>BE: summary, logs, weight, recommendation
  U->>FE: Log meal
  FE->>BE: /food-logs/
  U->>FE: Ask AI
  FE->>AI: /chat/ask
```

### 13.2 Vision flow
```mermaid
sequenceDiagram
  participant U as User
  participant FE as Web App
  participant AI as AI Service
  participant BE as Backend

  U->>FE: Upload image
  FE->>AI: /vision/analyze
  AI-->>FE: recognized food + portion presets
  U->>FE: Select portion
  FE->>AI: /vision/calculate-nutrition
  FE->>BE: /food-logs/
  BE-->>FE: logged meal
```

### 13.3 Admin flow
```mermaid
sequenceDiagram
  participant A as Admin
  participant FE as Web App
  participant BE as Backend

  A->>FE: Open admin page
  FE->>BE: /admin/stats
  FE->>BE: /admin/users
  A->>FE: Change user status
  FE->>BE: PATCH /admin/users/{id}/status
```

## 14. Checklist API san sang cho tung man FE
Huong dan dung nhanh:
- Danh dau [x] khi team FE da test thanh cong endpoint tren moi man.
- Neu endpoint nao fail, uu tien fix o BE/AI truoc khi tiep tuc UI phu thuoc.
- Tat ca endpoint protected deu can header `Authorization: Bearer <access_token>`.

### 14.1 Auth + Onboarding
- [ ] `POST /api/v1/auth/register` (public)
- [ ] `POST /api/v1/auth/login` (public)
- [ ] `POST /api/v1/auth/refresh` (public)
- [ ] `GET /api/v1/auth/me` (protected)
- [ ] `POST /api/v1/auth/logout` (protected)
- [ ] `GET /api/v1/users/me/profile` (protected)
- [ ] `PATCH /api/v1/users/me/profile` (protected)
- [ ] `POST /api/v1/users/me/goals` (protected)
- [ ] `GET /api/v1/users/me/goals/active` (protected)

### 14.2 Dashboard + Food log
- [ ] `GET /api/v1/food-logs/summary?meal_date=YYYY-MM-DD` (protected)
- [ ] `GET /api/v1/food-logs/?meal_date=YYYY-MM-DD` (protected)
- [ ] `POST /api/v1/food-logs/` (protected)
- [ ] `DELETE /api/v1/food-logs/{log_id}` (protected)
- [ ] `POST /api/v1/food-logs/weight` (protected)
- [ ] `GET /api/v1/food-logs/weight` (protected)
- [ ] `GET /api/v1/food-logs/weight/latest` (protected)
- [ ] `GET /api/v1/recommendations/next-meal?meal_type=...&date=...` (protected)

### 14.3 Recipe + Meal plan + Analytics
- [ ] `GET /api/v1/recipes`
- [ ] `GET /api/v1/recipes/search?q=...`
- [ ] `GET /api/v1/recipes/{id}`
- [ ] `GET /api/v1/recipes/{id}/portions`
- [ ] `POST /api/v1/meal-plans/generate`
- [ ] `GET /api/v1/meal-plans`
- [ ] `GET /api/v1/meal-plans/{plan_id}`
- [ ] `POST /api/v1/meal-plans/{plan_id}/regenerate-day`
- [ ] `GET /api/v1/analytics/nutrition-trends?start_date=...&end_date=...&group_by=day|week|month`
- [ ] `GET /api/v1/analytics/goal-progress`
- [ ] `GET /api/v1/analytics/weekly-summary`

### 14.4 AI Vision + AI Chat
- [ ] `POST /vision/analyze` (multipart file)
- [ ] `POST /vision/calculate-nutrition`
- [ ] `POST /vision/log-meal` (can Bearer token)
- [ ] `GET /vision/health`
- [ ] `POST /chat/ask`
- [ ] `POST /chat/function-calling`
- [ ] `POST /chat/with-vision`
- [ ] `GET /chat/health`

### 14.5 Admin web-only
- [ ] `GET /api/v1/admin/stats`
- [ ] `GET /api/v1/admin/users`
- [ ] `GET /api/v1/admin/users/{user_id}`
- [ ] `PATCH /api/v1/admin/users/{user_id}/status`
- [ ] `DELETE /api/v1/admin/users/{user_id}`

## 15. Mock request/response cho FE dev
Muc tieu: team FE co payload mau de tao service layer + state + error handling ngay ca khi chua co backend local day du.

### 15.1 Auth login
Request:
```json
{
  "email": "demo.user@nutriai.app",
  "password": "P@ssw0rd123"
}
```

Response 200:
```json
{
  "access_token": "<jwt_access_token>",
  "refresh_token": "<jwt_refresh_token>",
  "token_type": "bearer",
  "user": {
    "user_id": "b6f41d0e-2f7d-4f64-89d9-2c2a6c7ef221",
    "email": "demo.user@nutriai.app",
    "full_name": "Demo User",
    "is_admin": false,
    "is_active": true
  }
}
```

Response 401:
```json
{
  "detail": "Incorrect email or password",
  "error": {
    "code": "HTTP_401",
    "message": "Incorrect email or password",
    "path": "/api/v1/auth/login"
  }
}
```

### 15.2 Dashboard summary
Request: `GET /api/v1/food-logs/summary?meal_date=2026-04-08`

Response 200:
```json
{
  "meal_date": "2026-04-08",
  "totals": {
    "calories": 1485.2,
    "protein_g": 89.4,
    "carbs_g": 165.2,
    "fat_g": 52.1
  },
  "goals": {
    "daily_calorie_target": 2000,
    "protein_target_g": 120,
    "carbs_target_g": 220,
    "fat_target_g": 67
  },
  "remaining": {
    "calories": 514.8,
    "protein_g": 30.6,
    "carbs_g": 54.8,
    "fat_g": 14.9
  }
}
```

### 15.3 Nutrition search (AI proxy)
Request:
```json
{
  "query": "pho bo",
  "return_top_k": false,
  "item_types": ["food", "recipe"]
}
```

Response 200:
```json
{
  "matched": true,
  "query": "pho bo",
  "item_type": "recipe",
  "item_id": "3537b056-5e70-4c87-b04c-f006bddd6615",
  "item_name": "Phở bò",
  "similarity_score": 100.0,
  "matched_name": "Phở bò",
  "search_time_ms": 142
}
```

### 15.4 Vision calculate nutrition (happy path)
Request:
```json
{
  "vision_context": {
    "is_food": true,
    "food_name": "Cơm tấm",
    "database_match": {
      "item_type": "recipe",
      "item_id": "d43ae54e-e59b-4fb7-b8e1-eb5d408f5b11",
      "name_vi": "Cơm tấm"
    },
    "portion_presets": [
      {
        "preset_id": "preset-medium",
        "display_name_vi": "Dĩa vừa",
        "grams": 400,
        "is_default": true,
        "item_type": "recipe"
      }
    ]
  },
  "preset_id": "preset-medium",
  "quantity": 1
}
```

Response 200:
```json
{
  "item_type": "recipe",
  "item_id": "d43ae54e-e59b-4fb7-b8e1-eb5d408f5b11",
  "item_name": "Cơm tấm",
  "quantity": 1,
  "selected_portion_grams": 400,
  "total_portion_grams": 400,
  "selected_portion_label": "Dĩa vừa",
  "selected_preset_id": "preset-medium",
  "nutrition": {
    "calories": 931.1,
    "protein_g": 50.71,
    "carbs_g": 73.48,
    "fat_g": 46.88
  }
}
```

### 15.5 Vision calculate nutrition (validation error)
Request:
```json
{
  "vision_context": {
    "is_food": false
  },
  "quantity": 1
}
```

Response 400:
```json
{
  "detail": "vision_context does not describe a food item",
  "error": {
    "code": "HTTP_400",
    "message": "vision_context does not describe a food item",
    "path": "/vision/calculate-nutrition"
  }
}
```

### 15.6 Chat ask
Request:
```json
{
  "question": "Phở bò có bao nhiêu calo?",
  "session_id": null,
  "top_k": 3,
  "score_threshold": 0.35
}
```

Response 200:
```json
{
  "answer": "Một tô phở bò khoảng 450-550 kcal tùy khẩu phần.",
  "session_id": "a07e8c57-3c30-4fe7-a8cf-42e8b4d9f7ea",
  "sources": [
    {
      "title": "Phở Bò Thông Tin Dinh Dưỡng",
      "relevance_score": 0.92
    }
  ],
  "processing_time_ms": 845,
  "retrieved_docs": 3
}
```

Response 400 (empty question):
```json
{
  "detail": "Question cannot be empty",
  "error": {
    "code": "HTTP_400",
    "message": "Question cannot be empty",
    "path": "/chat/ask"
  }
}
```

## 16. Ket luan
Voi backend + AI hien tai, web-app co the xay duoc ngay theo huong:
- User app chung cho web va mobile.
- Admin chi co tren web.
- FE tap trung vao UI, flow, state, va call API.
- Business logic va identity de backend/AI xu ly.

Tai lieu nay nen duoc xem nhu checklist chinh khi team bat dau lam web-app.
