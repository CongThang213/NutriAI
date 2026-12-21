# NutriAI - Bao cao tong hop Backend + AI Services

Ngay cap nhat: 2026-04-04
Pham vi: backend + ai_services

## 1. Tong quan du an
NutriAI la he thong theo doi dinh duong thong minh cho nguoi dung Viet Nam, gom 2 dich vu backend chinh:
- Backend API: quan ly du lieu, nghiep vu, bao mat, analytics.
- AI Services API: vision nhan dien mon an, RAG chatbot, AI insights.

Muc tieu kien truc:
- Tach biet nghiep vu du lieu va xu ly AI.
- Backend la source of truth cho identity va business data.
- AI services dong vai tro orchestration + suy luan AI.

## 2. Kien truc he thong
Thanh phan runtime:
- backend (FastAPI, PostgreSQL)
- ai_services (FastAPI, Gemini + Qdrant + local embeddings)
- postgres (du lieu quan he)
- redis (cache)
- qdrant (vector store cho RAG)

Luong giao tiep tong quat:
1. FE goi backend de auth, CRUD, meal log, meal plan, analytics.
2. FE goi ai_services cho vision/chat/insights.
3. ai_services goi nguoc backend khi can du lieu nghiep vu (nutrition, analytics, auth me).
4. backend luu tru va kiem soat toan bo du lieu chinh.

## 3. Backend (FastAPI + PostgreSQL)
### 3.1 Vai tro
Backend xu ly:
- Authentication/Authorization (JWT, role admin)
- User profile + goals
- Food/Recipe catalog
- Food log + weight log
- Meal plan generation/management
- Recommendation rule-based
- Analytics tong hop
- Upload API

### 3.2 Cau truc module
- app/routes: dinh nghia endpoint HTTP.
- app/services: business logic chinh.
- app/models: SQLAlchemy models.
- app/schemas: request/response schemas.
- app/utils: auth/security/dependencies/helpers.

### 3.3 Cac nhom endpoint chinh
- Auth: register/login/refresh/me/logout.
- User/Profile: xem va cap nhat profile.
- Goals: tao/cap nhat/vo hieu hoa goal.
- Foods/Nutrition: tim kiem va tinh dinh duong.
- Food Logs: log bua an + tong ket theo ngay.
- Weight Logs: log can nang + lich su.
- Recipes: CRUD, search, favorites, substitutions.
- Meal Plans: generate, analyze, regenerate-day, shopping-list.
- Recommendations: goi y bua tiep theo.
- Analytics: trends, progress, summary.
- Admin: user management va thong ke quan tri.

### 3.4 Logic nghiep vu noi bat
- Snapshot nutrition: food_logs luu calories/protein/carbs/fat tai thoi diem log de tranh lech lich su.
- Goal target recalculation: khi doi goal_type/can nang hien tai, target calories/macros duoc tinh lai.
- Meal plan generator: chia calories theo bua, chon recipe theo tolerance, giam lap lai mon.
- Soft delete strategy: truy van nghiep vu loc is_deleted = false de tranh doc du lieu da xoa mem.

### 3.5 Bao mat va tinh dung du lieu
- Identity server-side: khong tin user_id client, lay tu JWT.
- Ownership checks: route/service thao tac du lieu theo current_user.user_id.
- Role checks: route admin bat buoc require_admin.
- Global exception handlers: chuan hoa loi tra ve cho FE.

## 4. AI Services (FastAPI + Gemini + Qdrant)
### 4.1 Vai tro
AI services cung cap:
- Vision analysis cho anh mon an.
- Chatbot RAG cho hoi dap dinh duong.
- AI-generated analytics insights.

### 4.2 Cac module chinh
- routes/vision.py + services/vision_service.py
  - Nhan anh, goi Gemini Vision, chuan hoa ten mon, match backend, tra ve portion presets.
  - Ho tro flow tiep theo: calculate nutrition va log meal.

- routes/chat.py + services/chat_service.py
  - Nhan cau hoi, retrieve context tu Qdrant, goi Gemini tra loi.
  - Quan ly hoi thoai qua memory service.
  - Identity duoc resolve qua token/backend, khong tin user_id gui tu client.

- routes/analytics.py + services/analytics_insights_service.py
  - Lay du lieu analytics tu backend bang JWT.
  - Dung Gemini tao tong ket va goi y ca nhan hoa.

- services/retrieval_service.py + local_embedding_service.py
  - Tao embedding, truy van Qdrant, cap context cho chatbot RAG.

## 5. Luong du lieu quan trong (E2E)
### 5.1 Food logging flow
1. User chon mon/recipe va portion.
2. Backend tinh nutrition snapshot va luu food_log.
3. Analytics va recommendations su dung du lieu snapshot nay.

### 5.2 Vision to log flow
1. User upload anh -> ai_services/vision analyze.
2. AI match item voi backend (food/recipe + portions).
3. User chon portion -> calculate nutrition.
4. ai_services goi backend de log meal.
5. Backend tra daily summary cap nhat.

### 5.3 Chat RAG flow
1. User hoi cau hoi dinh duong.
2. Chat service retrieve context tu Qdrant.
3. Gemini sinh cau tra loi dua tren context.
4. Luu memory theo session + user.

## 6. Doi chieu voi yeu cau do an
### 6.1 Chuc nang co ban bat buoc
- Da co cac nhom chuc nang cot loi: auth, user profile, goal, food log, weight log, recipe, meal plan, recommendations, analytics.
- Backend va AI services da phan tach ro: backend xu ly nghiep vu va du lieu; AI services xu ly vision, chatbot RAG va AI insights.

### 6.2 Loc du lieu va tim kiem du lieu
- Food catalog co list + search + filter theo category, verified status va phan trang.
- Recipe catalog co search theo tu khoa, filter theo category/difficulty, yeu thich va recommend.
- Admin user management co search theo email/ten, filter theo active status va role.

### 6.3 Bao cao, tong hop thong tin
- Trang analytics co bieu do xu huong calo, can nang, phan bo macro va tan suat mon an.
- Backend co cac API tong hop cho trends, goal progress, meal pattern va nutrition summary.
- Tinh nang xuat bao cao ra PDF chua thay co trong code hien tai, nen nen dua vao muc hoan thien tiep theo neu can dap ung day du tieu chi do an.

### 6.4 Quan ly user tu admin
- Da co danh sach user, tim kiem, loc, xem chi tiet, cap nhat trang thai active/inactive, cap/quay admin, va xoa user.
- Nen mo ta ro trong bao cao rang `is_active` la co che tam dung/vo hieu hoa user hien co.

### 6.5 Lien ket danh muc san pham
- Trang danh sach cong thuc co card hinh anh/emoji, thong tin tom tat (calo, thoi gian, do kho) va trang chi tiet rieng.
- UI co mo hinh tuong tu san pham/danh muc tren cac nen tang tham khao nhu Shopee/Booking o muc card summary + detail page.

### 6.6 Phan loai AI
- Chatbot RAG: hoi dap dinh duong dua tren knowledge base va Qdrant.
- AI ho tro nghiep vu: vision nhan dien mon an va AI insights cho analytics.
- AI Agent: chi nen goi nhu vay neu mo ta dung luong function-calling/orchestration co the tu goi tool/backend de thuc hien hanh dong nghiep vu; neu khong, nen ghi la AI-assisted workflow de tranh overclaim.

## 7. Cac cai tien da hoan tat gan day
- Hardening ownership checks cho meal plan operations.
- Goal recalculation khi update truong anh huong target.
- Clamp confidence score recommendation ve [0, 1].
- Chat identity enforcement: server-side token identity la source of truth.
- Recipe create duoc gioi han admin.
- Bo sung soft-delete filters o cac query quan trong.
- Chuyen print sang logging o cac service quan trong.
- Bo sung/regression tests cho cac luong nhay cam.

## 8. Rui ro con lai (muc do sinh vien - chap nhan duoc)
- Mot so phan nang cao (exception taxonomy day du, monitoring dashboard AI) co the de giai doan sau.
- Function-calling action tools co the mo rong them neu can demo thao tac tu dong sau nay.
- Neu can dap ung day du yeu cau trinh bay, can bo sung them module xuat bao cao PDF cho analytics/admin.

## 9. Huong dan su dung nhanh cho demo
- Backend docs: /docs (service backend)
- AI docs: /docs (service ai_services)
- Health checks: /health cua moi service
- Nguon route chinh theo prefix /api/v1 tren backend

## 10. Ket luan
Backend + AI hien tai da dat muc on dinh va du pham vi de frontend xay dung day du cac man hinh chinh.
Kien truc tach backend va ai_services la hop ly, de mo rong va de bao ve business data.
Voi muc tieu capstone, he thong da dat chat luong tot va co the demo end-to-end.