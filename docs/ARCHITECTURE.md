# Kiến trúc NutriAI

Tài liệu ngắn mô tả các thành phần, luồng dữ liệu chính và các quyết định thiết kế. Mọi chi tiết dưới đây đối chiếu được với mã nguồn (đường dẫn ghi kèm).

## 1. Các thành phần

```mermaid
flowchart LR
    FE["Frontend<br/>React 19 + Vite<br/>(web_app)"]
    BE["Backend API<br/>FastAPI :8000<br/>(backend)"]
    AI["AI Service<br/>FastAPI :8001<br/>(ai_services)"]
    PG[("PostgreSQL 15")]
    RD[("Redis 7")]
    QD[("Qdrant")]
    GM["Google Gemini<br/>(cloud)"]

    FE -- "/api/v1/* (JWT)" --> BE
    FE -- "vision, tra cứu (JWT)" --> AI
    BE -- "/chat/ask (chuyển tiếp JWT)" --> AI
    AI -- "/api/v1/auth/me, dữ liệu người dùng" --> BE
    BE --> PG
    BE --> RD
    AI --> RD
    AI --> QD
    AI --> GM
```

| Thành phần | Vai trò | Mã nguồn |
|---|---|---|
| Frontend | SPA cho người dùng và trang quản trị `/admin` | `web_app/src` |
| Backend API | Xác thực, hồ sơ, mục tiêu, nhật ký, công thức, kế hoạch ăn, thống kê, quản trị. Nguồn dữ liệu duy nhất (PostgreSQL) | `backend/app` |
| AI Service | Nhận diện món ăn từ ảnh, chatbot RAG, function calling, thống kê có AI. Không có DB riêng cho người dùng | `ai_services/app` |
| PostgreSQL | Dữ liệu quan hệ | migrations: `backend/alembic` |
| Redis | Blacklist token (backend), cache kết quả vision 24 giờ (AI service) | |
| Qdrant | Vector database của kho tri thức dinh dưỡng, collection `nutriai_knowledge` | |

Tất cả API của backend nằm dưới tiền tố `/api/v1` (`backend/app/main.py`). Không còn route cũ không tiền tố.

## 2. Luồng xác thực và token

Cấu hình tại `backend/app/config.py`: JWT HS256, access token 15 phút, refresh token 7 ngày.

```mermaid
sequenceDiagram
    participant FE as Frontend
    participant BE as Backend
    participant RD as Redis

    FE->>BE: POST /auth/token (email, mật khẩu)
    BE-->>FE: access_token (15 phút) + refresh_token (7 ngày), mỗi token có jti riêng
    FE->>BE: Gọi API với Authorization: Bearer access_token
    BE-->>FE: 401 khi access token hết hạn
    FE->>BE: POST /auth/refresh (refresh_token)
    BE->>RD: Kiểm tra refresh token chưa bị thu hồi
    BE->>RD: Đưa refresh token vừa dùng vào blacklist (xoay vòng, chống phát lại)
    BE-->>FE: Cặp token mới
    FE->>BE: Thử lại request gốc với token mới
    FE->>BE: POST /auth/logout
    BE->>RD: Blacklist access token với TTL bằng thời hạn còn lại
```

- Phía frontend, `web_app/src/api/httpClient.js` dùng một interceptor axios: khi gặp 401 nó làm mới token **một lần** cho nhiều request song song rồi thử lại từng request. Hành vi này có test (`httpClient.test.js`).
- Đăng ký/đăng nhập có giới hạn tần suất bằng slowapi (`backend/app/routes/auth.py`).
- Quyền admin: cột `users.is_admin`; các route quản trị và upload dùng dependency `require_admin` (`backend/app/utils/dependencies.py`). Frontend chặn thêm bằng `RequireAdmin`, nhưng quyết định bảo mật luôn nằm ở backend.

## 3. Tách bạch người dùng (multi-tenant)

- Các route dữ liệu cá nhân dạng `/users/me/...`, `/food-logs`, `/meal-plans`... luôn lọc theo `user_id` lấy từ JWT, không nhận `user_id` do client gửi.
- Điểm duy nhất từng để lộ dữ liệu là công thức riêng tư đọc được theo ID; đã sửa bằng `_can_view_recipe` (công khai, hoặc của chính người tạo, hoặc admin) và có test trong `backend/tests/test_tenant_isolation.py`.
- AI service **không tin** `user_id` từ client: nó chuyển JWT sang `GET /api/v1/auth/me` của backend để biết danh tính (`ai_services/app/routes/chat.py`, hàm xác thực ở đầu file).

## 4. Chatbot RAG

```mermaid
sequenceDiagram
    participant FE as Frontend
    participant BE as Backend
    participant AI as AI Service
    participant QD as Qdrant
    participant GM as Gemini

    FE->>BE: POST /api/v1/chat/message
    BE->>BE: Dựng ngữ cảnh người dùng (mục tiêu, bữa ăn hôm nay)
    BE->>AI: POST /chat/ask (kèm JWT)
    AI->>BE: GET /api/v1/auth/me (xác thực danh tính)
    AI->>AI: Nhúng câu hỏi bằng all-MiniLM-L6-v2 (384 chiều, chạy cục bộ)
    AI->>QD: Tìm top_k tài liệu gần nhất (ngưỡng điểm)
    AI->>GM: Prompt = câu hỏi + tài liệu + ngữ cảnh người dùng
    GM-->>AI: Câu trả lời
    AI-->>BE: Câu trả lời + nguồn
    BE->>BE: Lưu lịch sử hội thoại (chat_histories)
    BE-->>FE: Kết quả
```

- Embedding chạy **cục bộ** bằng sentence-transformers (`local_embedding_service.py`), nên truy xuất không tốn quota Gemini; chỉ bước sinh câu trả lời gọi Gemini.
- `embedding_service.py` (embedding bằng Gemini) còn trong mã nhưng không nằm trên đường chạy chính.
- Function calling (`function_calling_tools.py`) cho phép mô hình gọi ngược API backend (tra mục tiêu, ghi nhật ký, tổng hợp bữa ăn...) bằng JWT của chính người dùng, nên mọi thao tác vẫn đi qua kiểm tra quyền của backend.
- Nạp kho tri thức: `ai_services/scripts/ingest_knowledge.py`, `seed_qdrant.py`.

## 5. Nhận diện món ăn từ ảnh (Vision)

1. Frontend gửi ảnh trực tiếp tới AI service `POST /vision/analyze` kèm JWT.
2. Khóa cache gồm hash nội dung ảnh và gợi ý tên món (nếu có). Nếu có trong Redis (TTL 24 giờ) thì trả ngay.
3. Chưa có cache: gọi Gemini Vision, yêu cầu trả JSON; nếu JSON hỏng thì thử lại một lần với temperature 0 (`vision_service.py`).
4. Kết quả được đối chiếu với `foods`/`recipes` của backend (`/api/v1/recipes/search`, `/api/v1/nutrition/search`) để gán món trong CSDL và khẩu phần (kèm `portion_presets`).
5. Kết quả được phân mức theo độ tin cậy (>= 0.85, >= 0.65, thấp hơn) và có cờ `needs_retry` để giao diện yêu cầu chụp lại thay vì đoán.

Kiểm thử offline (mock Gemini) nằm ở `ai_services/tests`. Độ chính xác nhận diện **chưa được đo**: key Gemini miễn phí hết quota và kết quả phụ thuộc vào model.

## 6. Mô hình dữ liệu (rút gọn)

15 bảng, định nghĩa ở `backend/app/models`:

- Người dùng: `users`, `user_profiles` (ngày sinh, giới tính, chiều cao, mức vận động), `user_goals` (loại mục tiêu, cân nặng, calo/macro mục tiêu), `user_memory` (tri thức dạng JSON: theo dõi nước, cài đặt nhắc).
- Thực phẩm: `foods` (dinh dưỡng trên 100 g), `food_servings`, `portion_presets`.
- Công thức: `recipes`, `recipe_ingredients` (liên kết `foods` để tự tính dinh dưỡng), `recipe_favorites`.
- Nhật ký: `food_logs` (lưu snapshot dinh dưỡng tại thời điểm ghi, xóa mềm), `weight_logs`.
- Kế hoạch: `meal_plans`, `meal_plan_items` (danh sách đi chợ được tổng hợp từ các mục này).
- Trò chuyện: `chat_histories`.

Một số quyết định đáng nói:

- **Xóa mềm** (`SoftDeleteMixin`) cho `foods`, `recipes`, `food_logs`... Hệ quả: mọi truy vấn tổng hợp phải lọc `is_deleted = false`. Đã từng sót ở module thống kê và đã sửa kèm test hồi quy (`backend/tests/test_data_integrity.py`).
- **Snapshot dinh dưỡng** trong `food_logs`: sửa dữ liệu món ăn về sau không làm đổi lịch sử.
- **Dinh dưỡng công thức tự tính** từ nguyên liệu liên kết (`recipe_service.calculate_recipe_nutrition`); nguyên liệu không liên kết vẫn lưu nhưng không được tính calo.
- Tính BMR/TDEE và calo/macro mục tiêu ở `backend/app/services/goal_service.py`; cân nặng mới ghi vào nhật ký được đồng bộ với mục tiêu đang hoạt động.

## 7. Triển khai

| Môi trường | Tệp | Ghi chú |
|---|---|---|
| Phát triển | `docker-compose.yml` | Mount mã nguồn, `--reload`; mọi cổng gắn `127.0.0.1`; tự seed dữ liệu và tài khoản admin khi DB trống (`AUTO_SEED`) |
| Sản xuất | `docker-compose.prod.yml` + `deploy/nginx` | Tắt auto-seed; bắt buộc đặt `ADMIN_PASSWORD`; không cho `CORS_ORIGINS=*` (kiểm tra trong `config.py`) |
| CI | `.github/workflows/ci.yml` | 3 job: backend (migrate, seed, ruff, pytest), AI service (ruff, pytest offline), frontend (lint, test, build) |

Nạp dữ liệu: `python -m scripts.seed_all` (695 thực phẩm, 315 công thức, idempotent); dữ liệu demo: `python -m scripts.seed_demo_user`.

## 8. Giới hạn đã biết

- Token lưu trong `localStorage` (dễ bị đánh cắp nếu có lỗ hổng XSS); chưa chuyển sang cookie httpOnly.
- Chức năng AI phụ thuộc Gemini; SDK `google.generativeai` đã bị Google ngừng hỗ trợ nhưng vẫn chạy.
- Nước uống lưu trong JSON của `user_memory`, tính theo ngày UTC, chưa theo múi giờ người dùng.
- Một số trang frontend lớn (Plan, Foods, AI) chưa được tách nhỏ.
