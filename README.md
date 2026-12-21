# 🥗 NutriAI — Nền tảng dinh dưỡng & lập kế hoạch ăn uống cho người Việt

> Ứng dụng web full-stack theo dõi dinh dưỡng cho món ăn Việt: nhật ký ăn uống, nhận diện món từ ảnh (Gemini Vision), trợ lý dinh dưỡng RAG (Qdrant + Gemini), thực đơn 7 ngày và danh sách đi chợ tự tổng hợp. Đồ án tốt nghiệp.

[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React 19](https://img.shields.io/badge/React-19-61DAFB?style=flat&logo=react&logoColor=black)](https://react.dev)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-336791?style=flat&logo=postgresql&logoColor=white)](https://www.postgresql.org)
[![Redis](https://img.shields.io/badge/Redis-7-DC382D?style=flat&logo=redis&logoColor=white)](https://redis.io)
[![Qdrant](https://img.shields.io/badge/Qdrant-Vector_DB-E84393?style=flat)](https://qdrant.tech)
[![Gemini](https://img.shields.io/badge/Google-Gemini-4285F4?style=flat&logo=google&logoColor=white)](https://ai.google.dev)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=flat&logo=docker&logoColor=white)](https://www.docker.com)
[![CI](https://github.com/CongThang213/NutriAI/actions/workflows/ci.yml/badge.svg)](https://github.com/CongThang213/NutriAI/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## Mục lục

- [Giới thiệu](#giới-thiệu)
- [Tính năng](#tính-năng)
- [Ảnh chụp màn hình](#ảnh-chụp-màn-hình)
- [Kiến trúc](#kiến-trúc)
- [Công nghệ](#công-nghệ)
- [Cấu trúc thư mục](#cấu-trúc-thư-mục)
- [Chạy thử](#chạy-thử)
- [Kiểm thử](#kiểm-thử)
- [Bảo mật](#bảo-mật)
- [Mô tả cho CV](#mô-tả-cho-cv)
- [Hạn chế đã biết](#hạn-chế-đã-biết)
- [Giấy phép](#giấy-phép)

---

## Giới thiệu

Các ứng dụng theo dõi dinh dưỡng phổ biến được thiết kế cho khẩu phần phương Tây, nên gặp ba vấn đề với món Việt:

1. **Món nhiều thành phần** (phở bò, bún chả, cơm tấm, canh chua) không có khẩu phần chuẩn.
2. **Từ ngữ vùng miền** (*thịt lợn* / *thịt heo*, *ngô* / *bắp*, *dứa* / *thơm*) làm tìm kiếm thất bại.
3. **Mục tiêu, thực đơn và đi chợ bị tách rời** nhau.

NutriAI giải quyết bằng cơ sở dữ liệu **695 thực phẩm và 315 công thức món Việt**, kết hợp nhận diện món từ ảnh, trợ lý hỏi đáp dinh dưỡng và quy trình thực đơn → danh sách đi chợ.

---

## Tính năng

**Nhật ký & mục tiêu**
- Tra cứu 695 thực phẩm, 315 công thức; tìm kiếm chịu được dấu, từ đồng nghĩa vùng miền.
- Nhật ký 4 bữa (sáng, trưa, tối, phụ) và theo dõi nước uống; Dashboard có vòng calo, thanh macro, hiệu ứng khen khi đạt mục tiêu.
- Mục tiêu (giảm cân, tăng cơ, duy trì): tự tính BMR, TDEE, calo và macro mục tiêu từ hồ sơ. Ghi cân nặng mới sẽ cập nhật mục tiêu đang hoạt động; log cân nặng ngày cũ chỉ lưu lịch sử.

**AI**
- **Vision:** gửi ảnh món ăn, Gemini nhận diện món, thành phần và độ tin cậy; hệ thống đối chiếu với công thức/thực phẩm trong database để lấy dinh dưỡng và các mức khẩu phần. Kết quả được cache trong Redis 24 giờ.
- **Chatbot RAG:** câu hỏi được nhúng bằng mô hình cục bộ (all-MiniLM-L6-v2), tìm tài liệu trong Qdrant, rồi Gemini trả lời kèm ngữ cảnh cá nhân (mục tiêu, calo còn lại hôm nay, lượng nước) và trích nguồn. Khi Gemini lỗi hoặc hết quota, chat trả lời dự phòng bằng nội dung tài liệu đã truy xuất.

**Kế hoạch & đi chợ**
- Lập thực đơn 7 ngày (thủ công hoặc tự sinh), so sánh calo/macro với mục tiêu.
- Danh sách đi chợ gộp nguyên liệu trùng giữa nhiều công thức, quy đổi đơn vị, chia 8 nhóm quầy chợ; trạng thái đã mua lưu trong `localStorage`.

**Thống kê & quản trị**
- Biểu đồ xu hướng calo, tỷ lệ macro, cân nặng theo ngày/tuần/tháng (Recharts).
- Trang `/admin`: thống kê, quản lý người dùng (khóa, xóa, cấp/thu hồi admin), thực phẩm (thêm/sửa/xóa mềm), công thức (thêm/sửa/xóa). Mọi API admin được kiểm tra quyền ở backend.

---

## Ảnh chụp màn hình

Chụp từ bản chạy thật với tài khoản demo (`scripts/seed_demo_user.py`: hồ sơ, mục tiêu giảm cân, 15 ngày nhật ký, kế hoạch ăn 7 ngày). Ảnh AI Vision và Chatbot là kết quả thật từ Gemini.

| | |
|---|---|
| **Dashboard**<br>![Dashboard](docs/screenshots/02-dashboard.png) | **Nhật ký dinh dưỡng**<br>![Food log](docs/screenshots/03-food-log.png) |
| **Thống kê**<br>![Stats](docs/screenshots/04-stats.png) | **Kế hoạch ăn 7 ngày**<br>![Meal plan](docs/screenshots/05-meal-plan.png) |
| **Danh sách đi chợ**<br>![Shopping list](docs/screenshots/06-shopping-list.png) | **Mục tiêu**<br>![Goals](docs/screenshots/07-goals.png) |
| **Tra cứu thực phẩm**<br>![Foods](docs/screenshots/08-foods.png) | **Công thức**<br>![Recipes](docs/screenshots/09-recipes.png) |
| **AI Vision**<br>![AI Vision](docs/screenshots/15-ai-vision.png) | **Chatbot RAG**<br>![AI Chat](docs/screenshots/16-ai-chat.png) |
| **Quản trị — người dùng**<br>![Admin users](docs/screenshots/12-admin-users.png) | **Quản trị — thực phẩm**<br>![Admin foods](docs/screenshots/13-admin-foods.png) |

---

## Kiến trúc

```mermaid
flowchart LR
    FE["Frontend<br/>React 19 + Vite"]
    BE["Backend API<br/>FastAPI :8000"]
    AI["AI Service<br/>FastAPI :8001"]
    PG[("PostgreSQL")]
    RD[("Redis")]
    QD[("Qdrant")]
    GM["Google Gemini"]

    FE -- "/api/v1/*" --> BE
    FE -- "Vision, tra cứu" --> AI
    BE -- "chat (chuyển tiếp JWT)" --> AI
    AI -- "xác thực, dữ liệu người dùng" --> BE
    BE --> PG
    BE --> RD
    AI --> RD
    AI --> QD
    AI --> GM
```

- Backend là nguồn dữ liệu duy nhất (PostgreSQL); AI service không giữ dữ liệu người dùng và xác thực bằng cách gọi lại `GET /api/v1/auth/me` của backend với JWT được chuyển tiếp.
- Frontend gọi trực tiếp AI service cho Vision; chatbot đi qua backend để lưu lịch sử.
- Chi tiết các luồng (token, RAG, Vision, mô hình dữ liệu, triển khai): [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

---

## Công nghệ

| Lớp | Công nghệ |
|---|---|
| Frontend | React 19, Vite 7, React Router 7, Tailwind CSS 3, Recharts, Axios (interceptor tự làm mới token), Vitest |
| Backend | FastAPI, SQLAlchemy 2, Alembic, Pydantic v2, JWT (python-jose), bcrypt, SlowAPI, HTTPX, pytest |
| AI | Google Gemini (`google-generativeai`), Qdrant, sentence-transformers (all-MiniLM-L6-v2, 384 chiều) |
| Hạ tầng | PostgreSQL 15, Redis 7, Docker Compose, Nginx, GitHub Actions |

Model Gemini cấu hình qua `GEMINI_MODEL` / `GEMINI_VISION_MODEL` (mặc định `gemini-3.5-flash-lite`).

---

## Cấu trúc thư mục

```
NutriAI/
├── backend/            # REST API: models, routes, schemas, services, alembic, tests
├── ai_services/        # Vision + chatbot RAG, kịch bản nạp tri thức vào Qdrant
├── web_app/            # React SPA (pages, components, api, Dockerfile + nginx.conf)
├── deploy/nginx/       # Cấu hình Nginx cho triển khai production
├── docs/               # ARCHITECTURE.md, báo cáo, ảnh chụp màn hình
├── postman/            # Postman collection
├── docker-compose.yml  # Môi trường phát triển
├── docker-compose.prod.yml
└── plan.md             # Danh sách công việc và trạng thái
```

---

## Chạy thử

### Yêu cầu
- Docker Desktop đang chạy
- Node.js 20+ và npm
- Google Gemini API key ([Google AI Studio](https://aistudio.google.com/apikey)); không có key vẫn chạy được, riêng Vision không dùng được và chatbot trả lời dự phòng.

### Các bước

```bash
# 1. Clone
git clone https://github.com/CongThang213/NutriAI.git
cd NutriAI

# 2. Tạo file môi trường rồi điền GOOGLE_API_KEY
cp .env.example .env            # Windows PowerShell: Copy-Item .env.example .env

# 3. Khởi động backend, AI service, PostgreSQL, Redis, Qdrant
docker compose up -d --build

# 4. Khởi động giao diện
cd web_app
npm install
npm run dev
```

Mở **http://localhost:5173**. Lần đầu khởi động, database trống nên được migrate và nạp dữ liệu mẫu tự động (695 thực phẩm, 315 công thức; chỉ ở môi trường dev, `AUTO_SEED=true`).

> Sau khi sửa `.env`, chạy `docker compose up -d --force-recreate ai_service` (hoặc `backend`). `docker restart` không nạp lại `.env`.

### Tài khoản (chỉ dùng cho dev/demo)

| Vai trò | Email | Mật khẩu |
|---|---|---|
| Admin | `admin@nutriai.com` | `Admin123!` |
| Người dùng demo (có dữ liệu mẫu) | `demo@nutriai.com` | `Demo123!` |

Tạo tài khoản demo với dữ liệu 15 ngày (backend phải đang chạy):

```bash
docker exec -e PYTHONPATH=/app nutriai_backend python -m scripts.seed_demo_user
```

### Địa chỉ hữu ích

| Dịch vụ | Địa chỉ |
|---|---|
| Web app | http://localhost:5173 |
| Backend Swagger | http://127.0.0.1:8000/docs |
| AI service Swagger | http://127.0.0.1:8001/docs |
| PgAdmin, Redis Commander (tùy chọn) | `docker compose --profile tools up -d`, cổng 5050 và 8081 |

> Windows: nếu `localhost` bị treo, dùng `127.0.0.1` (một số máy phân giải `localhost` sang IPv6). PostgreSQL trên máy host dùng cổng **5433**.

### Dữ liệu mẫu thủ công
```bash
docker exec -e PYTHONPATH=/app nutriai_backend python -m scripts.seed_all   # an toàn, chạy lại được
```
Ở production, `AUTO_SEED`/`SEED_ADMIN` bị chặn; tạo admin đầu tiên thủ công với mật khẩu riêng (xem `.env.production.example`). Triển khai production dùng `docker-compose.prod.yml` và `deploy/nginx/`.

### Dừng hệ thống
```bash
docker compose down
```

---

## Kiểm thử

| Phần | Số test | Lệnh |
|---|---|---|
| Backend (pytest) | 173 | xem bên dưới |
| AI service (pytest, chạy offline không cần key) | 23 | `cd ai_services && python -m pytest -q` |
| Frontend (Vitest) | 36 | `cd web_app && npm test` |

Test backend dùng PostgreSQL thật và cần dữ liệu đã seed, nên chạy trên **database riêng**, không dùng DB dev:

```bash
docker exec nutriai_postgres sh -c 'psql -U "$POSTGRES_USER" -d postgres -c "CREATE DATABASE nutriai_testdb"'
docker exec -u root nutriai_backend pip install -r requirements-dev.txt
U=postgresql://nutriai_user:nutriai_pass_dev@postgres:5432/nutriai_testdb
docker exec -e DATABASE_URL=$U -e TEST_DATABASE_URL=$U -e PYTHONPATH=/app nutriai_backend \
  sh -c 'alembic upgrade head && python -m scripts.seed_all && python -m pytest -q'
docker exec nutriai_postgres sh -c 'psql -U "$POSTGRES_USER" -d postgres -c "DROP DATABASE nutriai_testdb"'
```

Các nhóm test chính: xác thực và xoay vòng token, cô lập dữ liệu giữa người dùng (IDOR), quản trị, kế hoạch ăn và danh sách đi chợ, thống kê, đồng bộ mục tiêu - cân nặng, upload, chat. Có test hồi quy cho hai lỗi tìm thấy khi dùng dữ liệu demo: thống kê đếm cả bản ghi đã xóa mềm và nước uống không được lưu.

**CI** (`.github/workflows/ci.yml`) chạy trên mỗi push/PR: backend (migrate, seed, ruff, pytest), AI service (ruff, pytest), frontend (lint, test, build).

---

## Bảo mật

- **Xác thực:** JWT (access 15 phút, refresh 7 ngày), mỗi token có `jti` riêng. Refresh token được **xoay vòng**: token đã dùng bị đưa vào blacklist Redis nên không phát lại được. Đăng xuất đưa access token vào blacklist đến khi hết hạn.
- **Phân quyền:** quyền admin kiểm tra ở backend; giao diện chỉ ẩn/hiện thêm.
- **Cô lập dữ liệu:** dữ liệu cá nhân luôn lọc theo `user_id` lấy từ JWT, không nhận từ client; AI service cũng không tin `user_id` do client gửi. Có test chống truy cập chéo.
- **Giới hạn tần suất** (SlowAPI): đăng ký, đăng nhập, làm mới token.
- **Cấu hình production:** từ chối khởi động nếu `CORS_ORIGINS` chứa `*`; chặn seed tài khoản mặc định.
- **Upload:** kiểm tra kiểu và kích thước tệp, chỉ admin được upload ảnh thực phẩm.
- Tệp `.env` nằm trong `.gitignore`.

---

## Mô tả cho CV

### Tiếng Việt

**NutriAI — Nền tảng dinh dưỡng & lập kế hoạch ăn uống cho người Việt (Đồ án tốt nghiệp)**
*Full-Stack Developer* | React 19, FastAPI, PostgreSQL, Redis, Qdrant, Docker, Google Gemini

- Xây dựng web app theo dõi dinh dưỡng với cơ sở dữ liệu 695 thực phẩm và 315 công thức món Việt, gồm nhật ký ăn uống, mục tiêu (BMR/TDEE), thống kê, thực đơn 7 ngày và danh sách đi chợ tự gộp nguyên liệu.
- Tích hợp trợ lý dinh dưỡng **RAG** (Qdrant, embedding cục bộ, Gemini) có ngữ cảnh cá nhân hóa và cơ chế trả lời dự phòng khi hết quota; nhận diện món từ ảnh bằng Gemini Vision, đối chiếu với database và cache bằng Redis.
- Thiết kế xác thực JWT với `jti`, xoay vòng refresh token và blacklist Redis; kiểm soát truy cập theo người dùng và có test chống IDOR.
- Viết 173 test backend, 23 test AI service, 36 test frontend; thiết lập CI GitHub Actions (ruff, pytest, lint, build).
- Đóng gói bằng Docker Compose (frontend, backend, AI service, PostgreSQL, Redis, Qdrant), cấu hình Nginx cho production.

### English

**NutriAI — Vietnamese Nutrition & Meal Planning Platform (Capstone Project)**
*Full-Stack Developer* | React 19, FastAPI, PostgreSQL, Redis, Qdrant, Docker, Google Gemini

- Built a nutrition-tracking web app on a database of 695 Vietnamese foods and 315 recipes: food log, BMR/TDEE-based goals, analytics, 7-day meal planner, and a grocery list that merges duplicate ingredients across recipes.
- Integrated a **RAG** nutrition assistant (Qdrant, local embeddings, Gemini) with per-user context and a fallback answer path when the LLM quota is exhausted; added photo-based dish recognition with Gemini Vision, database matching, and Redis caching.
- Designed JWT authentication with `jti` claims, refresh-token rotation and a Redis blacklist; enforced per-user data isolation, covered by cross-tenant (IDOR) tests.
- Wrote 173 backend, 23 AI-service and 36 frontend tests; set up GitHub Actions CI (ruff, pytest, lint, build).
- Containerized all services with Docker Compose and provided Nginx configuration for production.

---

## Hạn chế đã biết

- Chưa có quên mật khẩu hoặc xác thực email (backend chưa gửi được email nên các trang này đã được gỡ).
- Token lưu trong `localStorage`: thuận tiện cho đồ án nhưng có rủi ro XSS; production nên chuyển refresh token sang cookie `HttpOnly`.
- Tính năng AI cần `GOOGLE_API_KEY` hợp lệ và còn quota. **Độ chính xác nhận diện của Vision chưa được đo** và phụ thuộc model Gemini đang dùng.
- Dự án dùng SDK `google-generativeai`, Google đã ngừng phát triển SDK này (vẫn chạy được); chưa chuyển sang `google-genai`.
- Một API key Gemini từng bị lộ trong lịch sử git ở giai đoạn đầu; key đã được thu hồi. Nếu fork repo, hãy dùng key riêng và không commit `.env`.
- Nước uống tính theo ngày UTC, chưa theo múi giờ người dùng.
- Thông tin dinh dưỡng chỉ mang tính tham khảo, không thay thế tư vấn y khoa.

---

## Giấy phép

Phát hành theo giấy phép **MIT**, xem tệp [LICENSE](LICENSE).
