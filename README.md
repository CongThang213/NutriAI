# 🥗 NutriAI — Intelligent Vietnamese Nutrition & Meal Planning Platform

> **Full-Stack AI-Powered Nutrition Management System tailored for Vietnamese Culinary Habits.**  
> Features **Computer Vision Food Recognition**, **RAG-based AI Nutritionist**, **Smart Meal Planner**, **Automated Grocery List Aggregator**, and **Multi-Tenant Security Architecture**.

[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-009688?style=flat&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React 19](https://img.shields.io/badge/React-19.2+-61DAFB?style=flat&logo=react&logoColor=black)](https://react.dev)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15+-336791?style=flat&logo=postgresql&logoColor=white)](https://www.postgresql.org)
[![Redis](https://img.shields.io/badge/Redis-7.0+-DC382D?style=flat&logo=redis&logoColor=white)](https://redis.io)
[![Qdrant](https://img.shields.io/badge/Qdrant-Vector_DB-E84393?style=flat&logo=qdrant&logoColor=white)](https://qdrant.tech)
[![Gemini AI](https://img.shields.io/badge/Google_Gemini-2.0_Flash-4285F4?style=flat&logo=google&logoColor=white)](https://ai.google.dev)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=flat&logo=docker&logoColor=white)](https://www.docker.com)
[![Tests Passing](https://img.shields.io/badge/Pytest-173%20Passed-success?style=flat&logo=pytest&logoColor=white)](https://docs.pytest.org)
[![CI](https://github.com/CongThang213/NutriAI/actions/workflows/ci.yml/badge.svg)](https://github.com/CongThang213/NutriAI/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## 📌 Table of Contents

- [Overview & Problem Statement](#-overview--problem-statement)
- [Key Features](#-key-features)
- [Screenshots](#️-screenshots)
- [System Architecture](#-system-architecture)
- [Engineering Highlights](#-engineering-highlights)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Quick Start Guide](#-quick-start-guide)
- [Testing & Quality Assurance](#-testing--quality-assurance)
- [Security & Production Readiness](#-security--production-readiness)
- [CV / Resume Project Descriptions](#-cv--resume-project-descriptions)
- [License & Acknowledgements](#-license--acknowledgements)

---

## 🌟 Overview & Problem Statement

Most existing nutrition and fitness tracking applications (MyFitnessPal, Lose It) are tailored for Western diets and struggle with:
1. **Vietnamese Culinary Complexity:** Traditional multi-ingredient composite dishes (Phở bò, Bún chả, Cơm tấm, Canh chua) without standardized portion metrics.
2. **Dialect & Regional Synonyms:** Regional variations in ingredient names (e.g., *thịt lợn* vs *thịt heo*, *quả dứa* vs *trái thơm*, *ngô* vs *bắp*) causing high search failure rates.
3. **Manual Planning Overhead:** Disconnect between daily macro goals, weekly meal planning, and fragmented grocery shopping lists.

**NutriAI** solves these challenges by combining a curated **database of 695 Vietnamese foods and 315 recipes** with modern AI technologies:
* **Gemini Vision**: Rapid food identification and portion estimation from dining photos.
* **Qdrant Vector RAG**: Grounded AI Nutritionist chatbot that personalizes advice based on current user goals, TDEE, and daily caloric deficit/surplus.
* **Automated Meal & Grocery Workflow**: Generates balanced 7-day meal plans and automatically aggregates, deduplicates, and converts ingredients into an organized grocery checklist.

---

## ✨ Key Features

### 1. 🍽️ Vietnamese Nutrition Database & Food Logger
* **Verified Database:** 695 Vietnamese foods & 315 recipes with comprehensive macro breakdowns (Calories, Protein, Carbs, Fat, Sodium, Fiber).
* **Fuzzy NLP Matcher:** Handles regional Vietnamese synonyms, diacritics removal, and preparation styles.
* **Daily Journal:** Tracks breakfast, lunch, dinner, snack, and water intake with live macro progress bars against active goals.

### 2. 📸 AI Vision Food Analysis
* Upload food photos to identify dishes, detect constituent ingredients, and estimate portion sizes.
* Powered by Google Gemini Vision with structured JSON validation (retries once at temperature 0 on malformed output) and a Redis result cache.

### 3. 💬 RAG-Powered AI Nutritionist Chatbot
* **Semantic Search:** Qdrant vector database indexing Vietnamese clinical nutrition literature and food composition tables.
* **User Context Injection:** Dynamically passes user TDEE, active goal type, calories consumed today, and hydration metrics into the AI prompt.
* **Offline Fallback Engine:** Synthesizes verified nutrition facts directly from retrieved vector documents if cloud LLM rate limits are exceeded.

### 4. 🗓️ Interactive Meal Planner (M10)
* **Visual 7-Day Scheduler:** Plan daily meals across breakfast, lunch, dinner, and snacks.
* **Target Balancing:** Real-time calorie and macronutrient comparison against user fitness targets (Cut/Bulk/Maintenance).
* **AI One-Click Plan Generation:** Automatically synthesizes balanced weekly plans based on dietary restrictions and prep times.

### 5. 🛒 Smart Shopping List Aggregator (M11)
* **Intelligent Aggregation:** Extracts ingredients from all planned recipes and direct food items across the meal plan.
* **Unit Normalization & Deduplication:** Combines duplicate ingredients across multiple recipes (e.g., merging $150\text{g}$ and $200\text{g}$ beef into $350\text{g}$), converts units ($kg \rightarrow g$), and normalizes dialect terms.
* **Market-Aisle Categorization:** Groups items into 8 traditional Vietnamese grocery sections (*Rau củ, Thịt & Trứng, Thủy hải sản, Gia vị, etc.*).
* **Offline Persistence:** Check/uncheck purchased status with `localStorage` persistence and one-click clipboard export.

### 6. 📊 Advanced Analytics & Progress Tracking (M12)
* **Interactive Visualizations:** Built with Recharts (Calorie balance trends, Macro distribution pie charts, Weight progression curves).
* **Multi-Period Filters:** Day, 7-Day Week, and 30-Day Month aggregation.
* **Consistency Metrics:** Meal logging frequency, compliance rates, and calorie target adherence.

### 7. ⚖️ Bi-Directional Goal ↔ Weight Synchronization (M14)
* **Automatic Goal Update:** Logging a new weight automatically updates active user goals and re-calculates WHO BMI categories.
* **Historical Protection:** Backdated logs are recorded historically without overwriting active goal targets.

---

## 🖼️ Screenshots

Ảnh chụp từ bản chạy thật với tài khoản demo (`python -m scripts.seed_demo_user`: hồ sơ, mục tiêu giảm cân, 15 ngày nhật ký, kế hoạch ăn 7 ngày).

| | |
|---|---|
| **Dashboard** — vòng calo, macro, nước uống, bữa ăn<br>![Dashboard](docs/screenshots/02-dashboard.png) | **Nhật ký dinh dưỡng**<br>![Food log](docs/screenshots/03-food-log.png) |
| **Thống kê** — xu hướng calo, tỷ lệ macro<br>![Stats](docs/screenshots/04-stats.png) | **Kế hoạch ăn 7 ngày**<br>![Meal plan](docs/screenshots/05-meal-plan.png) |
| **Danh sách đi chợ** tự tổng hợp từ kế hoạch<br>![Shopping list](docs/screenshots/06-shopping-list.png) | **Mục tiêu** (calo/macro tự tính theo BMR/TDEE)<br>![Goals](docs/screenshots/07-goals.png) |
| **Tra cứu thực phẩm** (695 món)<br>![Foods](docs/screenshots/08-foods.png) | **Công thức** (315 công thức)<br>![Recipes](docs/screenshots/09-recipes.png) |
| **AI Vision** — nhận diện món từ ảnh, chọn khẩu phần<br>![AI Vision](docs/screenshots/15-ai-vision.png) | **Chatbot RAG** — trả lời theo mục tiêu và nhật ký hôm nay<br>![AI Chat](docs/screenshots/16-ai-chat.png) |
| **Quản trị — người dùng**<br>![Admin users](docs/screenshots/12-admin-users.png) | **Quản trị — thực phẩm**<br>![Admin foods](docs/screenshots/13-admin-foods.png) |

> Ảnh AI Vision và Chatbot RAG là kết quả thật từ Gemini (model `gemini-3.5-flash-lite`), chụp bằng tài khoản demo.

---

## 🏗️ System Architecture

```
                                  ┌───────────────────────────────┐
                                  │      Client Web Browser       │
                                  │  (React 19 + Tailwind CSS)    │
                                  └───────────────┬───────────────┘
                                                  │ HTTPS / JSON
                                                  ▼
                                  ┌───────────────────────────────┐
                                  │   Reverse Proxy / Web Server  │
                                  │      Nginx (Port 80/443)      │
                                  └───────┬───────────────┬───────┘
                                          │               │
        api.<domain> /api/v1/* (REST) │               │ ai.<domain> (Vision, tra cứu)
                                          ▼               ▼
                      ┌──────────────────────┐  HTTP   ┌──────────────────────┐
                      │     Backend API      ├────────►│     AI Service       │
                      │  FastAPI (Port 8000) │◄────────┤  FastAPI (Port 8001) │
                      └──────────┬───────────┘         └──────────┬───────────┘
                                 │                                │
            ┌────────────────────┼────────────────────┐           │
            │                    │                    │           │
            ▼                    ▼                    ▼           ▼
   ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐ ┌─────────────────┐
   │   PostgreSQL    │  │   Redis 7.0     │  │  Qdrant Vector  │ │  Google Gemini  │
   │  (Relational)   │  │ (Cache & Tokens)│  │ (RAG Embeddings)│ │  (Vision & LLM) │
   │   Port: 5432    │  │   Port: 6379    │  │   Port: 6333    │ │   Cloud API     │
   └─────────────────┘  └─────────────────┘  └─────────────────┘ └─────────────────┘
```

> Frontend gọi trực tiếp cả Backend lẫn AI Service (Vision); Backend cũng gọi AI Service cho chatbot. Chi tiết các luồng: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

---

## 🔬 Engineering Highlights

| Component | Technical Implementation | Impact / Outcome |
| :--- | :--- | :--- |
| **RAG Pipeline** | Qdrant vector database + Local embedding service + Context injection | Provides clinical-grade nutrition answers with zero generic hallucinations. |
| **Vietnamese NLP Matcher** | Custom regex cleaning, diacritic stripping, and regional synonym canonicalization | Enables instant ingredient search tolerant of regional dialects (*thịt lợn* $\leftrightarrow$ *thịt heo*). |
| **Ingredient Aggregator** | Hash-key based aggregation algorithm with unit conversion ($kg \leftrightarrow g$) | Consolidates complex multi-recipe grocery requirements into an organized shopping list. |
| **Auth & Token Security** | JWT with unique UUID `jti`, Redis token blacklist on logout, refresh token rotation | Prevents replay attacks, invalidates compromised tokens immediately upon logout or password change. |
| **Concurrency & Isolation** | Alembic migrations, database soft-deletes, multi-tenant IDOR ownership verification | Strict tenant isolation tested against malicious cross-user resource access. |
| **Automated Testing** | 173 Pytest unit & integration tests, ESLint + Vite build, GitHub Actions CI | All 173 tests pass; CI runs backend tests and frontend lint/build on every push and PR. |

---

## 🛠️ Tech Stack

### Frontend Application
* **Framework:** React 19, Vite 7
* **Routing & State:** React Router DOM v7, React Hook Form
* **Styling & Icons:** Tailwind CSS v3, Lucide React
* **Data Visualization:** Recharts v3
* **HTTP Client:** Axios (Custom interceptors with token auto-refresh & central error handler)

### Backend API & Services
* **Framework:** FastAPI (Python 3.11), Uvicorn (Multi-worker)
* **ORM & Migrations:** SQLAlchemy 2.0, Alembic
* **Security & Auth:** Python-Jose (JWT), Passlib (Bcrypt 12 rounds), SlowAPI (Rate Limiting)
* **Validation:** Pydantic v2
* **HTTP Async Client:** HTTPX

### AI & Vector Infrastructure
* **LLM & Vision:** Google Gemini 2.0 Flash / Gemini 2.5 Flash
* **Vector Database:** Qdrant (HNSW index, cosine distance)
* **Caching & Revocation:** Redis 7.0 Alpine

### DevOps & Containerization
* **Orchestration:** Docker, Docker Compose
* **Web Server:** Nginx Alpine (Custom SPA routing fallback & gzip compression)
* **Database Engine:** PostgreSQL 15 Alpine

---

## 📂 Project Structure

```
NutriAI/
├── ai_services/                 # Dedicated AI Microservice
│   ├── app/
│   │   ├── prompts/             # System prompts for vision & RAG
│   │   ├── routes/              # /chat, /vision endpoints
│   │   └── services/            # Embedding, retrieval & LLM pipeline
│   ├── Dockerfile               # Container definition for AI service
│   └── requirements.txt
├── backend/                     # Core Business Logic & REST API
│   ├── alembic/                 # Database migrations
│   ├── app/
│   │   ├── models/              # SQLAlchemy models (User, Food, MealPlan, etc.)
│   │   ├── routes/              # API routers (auth, food, meal_plan, analytics)
│   │   ├── schemas/             # Pydantic v2 schemas
│   │   ├── services/            # Business services (generator, token blacklist)
│   │   └── utils/               # Security, dependencies, rate limiters
│   ├── tests/                   # 173 Automated Unit & Integration Tests
│   ├── Dockerfile               # Multi-stage production Dockerfile (non-root appuser)
│   └── entrypoint.sh            # Auto-migration & server startup
├── web_app/                     # Modern React 19 Frontend SPA
│   ├── src/
│   │   ├── api/                 # Axios clients for all backend modules
│   │   ├── components/          # Reusable UI & modal components
│   │   ├── pages/               # Dashboard, PlanPage, StatsPage, ShoppingListPage
│   │   └── utils/               # Date & formatting helpers
│   ├── Dockerfile               # Multi-stage Node build -> Nginx serve
│   ├── nginx.conf               # SPA routing & caching configuration
│   └── package.json
├── docker-compose.yml           # Local development multi-container orchestration
├── docker-compose.prod.yml      # Production orchestration with isolated network
├── .env.production.example      # Production environment configuration template
└── README.md
```

---

## 🚀 Step-by-Step Setup Guide (Clone & Run Demo)

Hướng dẫn chi tiết dành cho nhà tuyển dụng, thầy cô hoặc lập trình viên muốn clone mã nguồn từ GitHub về máy để chạy thử nghiệm và kiểm tra đồ án:

### 📋 Điều kiện tiên quyết (Prerequisites)
* **Docker Desktop** đã cài đặt và đang chạy ([Tải Docker](https://docs.docker.com/get-docker/))
* **Node.js 20+** & **npm** (để chạy giao diện Frontend)
* **Google Gemini API Key** (Miễn phí tại [Google AI Studio](https://aistudio.google.com/))

---

### 💻 Hướng dẫn chạy thử nghiệm chi tiết (5 bước)

#### Bước 1: Clone mã nguồn về máy
```bash
git clone https://github.com/CongThang213/NutriAI.git
cd NutriAI
```

#### Bước 2: Thiết lập biến môi trường
Tạo file `.env` từ file mẫu có sẵn:
```bash
# Trên Linux/macOS:
cp .env.example .env

# Trên Windows PowerShell:
Copy-Item .env.example .env
```
> **Lưu ý:** Mở file `.env` vừa tạo và điền khóa `GOOGLE_API_KEY=AIzaSy...` của bạn để kích hoạt tính năng nhận diện ảnh đĩa ăn (Vision) và Chatbot dinh dưỡng (RAG).

#### Bước 3: Khởi động toàn bộ hạ tầng Backend & Database (Docker Compose)
Chạy lệnh duy nhất để khởi động các dịch vụ chính (5 container; PgAdmin và Redis Commander là tùy chọn qua `--profile tools`):
```bash
docker compose up -d --build
```
Hệ thống sẽ tự động khởi động:
* **PostgreSQL (5433 trên máy host, 5432 trong mạng Docker):** Tự động migrate schema (`alembic upgrade head`) và **tự động nạp dữ liệu mẫu (695 thực phẩm, 315 công thức) nếu database còn trống** (`AUTO_SEED=true`, chỉ dành cho môi trường dev).
* **Redis (6379):** Cache phiên làm việc và Token Blacklist.
* **Qdrant (6333):** Vector database phục vụ tìm kiếm ngữ nghĩa RAG.
* **NutriAI Backend (8000):** FastAPI REST API.
* **NutriAI AI Service (8001):** Microservice nhận diện ảnh & sinh gợi ý thực đơn.

Kiểm tra trạng thái các container:
```bash
docker ps
```

#### Bước 4: Khởi động giao diện Web (Frontend)
Mở một cửa sổ Terminal mới và chạy:
```bash
cd web_app
npm install
npm run dev
```
Mở trình duyệt truy cập: **[http://localhost:5173](http://localhost:5173)**.

#### Bước 5: Trải nghiệm tính năng (Demo Flow)
1. **Đăng ký tài khoản mới** tại trang `/register` hoặc sử dụng tài khoản admin mẫu:
   * **Email:** `admin@nutriai.com` | **Mật khẩu:** `Admin123!` (tài khoản admin do script seed tạo, **chỉ dùng cho dev/demo**)
2. **Thiết lập mục tiêu (Goals):** Chọn mục tiêu (Giảm mỡ/Tăng cơ/Duy trì), nhập chiều cao, cân nặng để hệ thống tự tính chỉ số TDEE, BMR và BMI chuẩn WHO.
3. **Tra cứu thực phẩm & Công thức:** Duyệt kho 695 thực phẩm Việt, tìm kiếm theo nguyên liệu vùng miền (*thịt lợn* $\leftrightarrow$ *thịt heo*).
4. **Nhật ký ăn uống (Food Log):** Thêm món ăn vào bữa sáng, trưa, tối và theo dõi thanh calo/macro trực quan.
5. **Kế hoạch ăn uống (Meal Plan):** Tự lên thực đơn 7 ngày hoặc bấm nút **"AI Sinh thực đơn thông minh"**.
6. **Danh sách mua sắm (Shopping List):** Bấm "Đi chợ", hệ thống tự động gộp nguyên liệu trùng lặp và chia thành các quầy chợ Việt Nam.
7. **Hỏi đáp chuyên gia dinh dưỡng (AI Chatbot):** Hỏi các câu hỏi như *"Bữa trưa nay tôi nên ăn gì để đạt đủ 50g protein?"* để kiểm chứng RAG.

---

### 🌐 Các đường dẫn quản trị hữu ích

| Dịch vụ | Địa chỉ truy cập | Ghi chú |
| :--- | :--- | :--- |
| **Giao diện Web App** | [http://localhost:5173](http://localhost:5173) | Frontend React 19 SPA |
| **Backend Swagger API** | [http://localhost:8000/docs](http://127.0.0.1:8000/docs) | Tài liệu kiểm thử REST API |
| **AI Microservice API** | [http://127.0.0.1:8001/docs](http://127.0.0.1:8001/docs) | OpenAPI của AI Vision & RAG |
| **PgAdmin (Quản lý DB)** | [http://127.0.0.1:5050](http://127.0.0.1:5050) | Chỉ chạy với `docker compose --profile tools up -d`; tài khoản `PGADMIN_EMAIL`/`PGADMIN_PASSWORD` trong `.env` |
| **Redis Commander** | [http://127.0.0.1:8081](http://127.0.0.1:8081) | Cùng profile `tools`; xem Token Blacklist |

---

> **Lưu ý (Windows):** nếu `localhost:8000/docs` không mở được, hãy dùng `127.0.0.1` như bảng trên. Một số máy phân giải `localhost` sang IPv6 (`::1`) nên kết nối bị treo.

### 🌱 Nạp dữ liệu mẫu thủ công
Docker dev tự seed khi DB trống. Để chạy lại (an toàn, idempotent) hoặc seed trên DB khác:
```bash
docker exec -e PYTHONPATH=/app nutriai_backend python -m scripts.seed_all
# Thêm cờ: --no-admin (bỏ tài khoản admin) | --with-test-users
```
Tắt tự seed bằng `AUTO_SEED=false` trong `.env`. Ở production `AUTO_SEED`/`SEED_ADMIN` bị chặn; tạo admin đầu tiên thủ công với mật khẩu riêng (xem `.env.production.example`). Trong compose dev, mọi cổng chỉ mở trên `127.0.0.1`.

### 🛡️ Trang quản trị
Đăng nhập bằng tài khoản admin rồi mở `/admin` (hoặc mục **Quản trị** trên thanh điều hướng): thống kê người dùng, quản lý người dùng (khóa/mở khóa, xóa), danh mục thực phẩm (xem, tìm, thêm — form có hướng dẫn và ví dụ mẫu), công thức (thêm với dinh dưỡng tự tính từ nguyên liệu, duyệt, xóa). Người dùng thường bị chuyển về dashboard; mọi API admin còn được kiểm tra quyền ở backend.

---

### 🛑 Dừng hệ thống khi kết thúc
```bash
docker compose down
```

---

## 🧪 Testing & Quality Assurance

The codebase includes an extensive suite of automated unit, integration, and end-to-end regression tests.

### 1. Run Backend Automated Test Suite (173 Tests)
Các test dùng PostgreSQL thật và cần dữ liệu đã seed. Hãy chạy trên **một database riêng**, không dùng DB dev:
```bash
docker exec nutriai_postgres sh -c 'psql -U "$POSTGRES_USER" -d postgres -c "CREATE DATABASE nutriai_testdb"'
docker exec -u root nutriai_backend pip install -r requirements-dev.txt
U=postgresql://nutriai_user:nutriai_pass_dev@postgres:5432/nutriai_testdb
docker exec -e DATABASE_URL=$U -e TEST_DATABASE_URL=$U -e PYTHONPATH=/app nutriai_backend \
  sh -c 'alembic upgrade head && python -m scripts.seed_all && python -m pytest -q'
```
*Result: **173 passed in ~30s** (Auth, IDOR isolation, Meal Planning, Shopping List, Analytics, RAG Chat, Weight Sync, Upload security).*

### 2. Continuous Integration
`.github/workflows/ci.yml` chạy trên mỗi push/PR: migrate + seed + pytest backend (Postgres, Redis), pytest AI service (offline, không cần Gemini key) và `npm run lint` + `npm test` + `npm run build` cho frontend.

### 3. Frontend tests (Vitest + Testing Library)
```bash
cd web_app
npm test
```
*36 tests: token storage, tự động refresh token (axios interceptor), route guard `RequireAuth`/`RequireAdmin`, trang quản lý người dùng admin, form thêm/sửa thực phẩm.*

### 4. Verify Frontend Production Build
```bash
cd web_app
npm run build
```
*Validates static asset compilation and module bundling via Vite.*

---

## 🔒 Security & Production Readiness

* **Zero Leaked Secrets:** Environment files (`.env`, `.env.production`) are excluded via `.gitignore`.
* **Token Blacklisting & Rotation:** Revoked access tokens and used refresh tokens are invalidated in Redis with exact TTL expiration.
* **UUID JTI Claims:** Every issued token possesses an RFC-4122 unique identifier to prevent hash collision.
* **Multi-Tenant Protection (IDOR Defense):** All database read/write queries verify user ID ownership against the authenticated JWT context.
* **Rate Limiting:** SlowAPI protects sensitive endpoints (registration, login, token refresh) against brute-force attacks.
* **Automated Migrations:** Database schema updates run automatically at container startup via `alembic upgrade head`.

---

## 📄 CV / Resume Project Descriptions

You can directly copy and paste the following descriptions into your CV, Resume, or LinkedIn profile:

### 🇻🇳 Tiếng Việt (Dành cho CV tiếng Việt)

**NutriAI — Nền tảng Dinh dưỡng & Lập Kế hoạch Ăn uống Thông minh (Đồ án Tốt nghiệp)**  
*Full-Stack Developer & AI Engineer* | *Công nghệ: React 19, FastAPI, PostgreSQL, Redis, Qdrant, Docker, Google Gemini*

* Thiết kế và phát triển hệ thống web theo kiến trúc microservices hỗ trợ theo dõi dinh dưỡng và lập thực đơn khoa học cho người Việt với cơ sở dữ liệu gồm 695 thực phẩm và 315 công thức nấu ăn.
* Xây dựng trợ lý ảo dinh dưỡng áp dụng kỹ thuật **RAG (Retrieval-Augmented Generation)** với cơ sở dữ liệu vector **Qdrant**, tích hợp ngữ cảnh cá nhân hóa (TDEE, calo đã nạp, mục tiêu cân nặng) và cơ chế trích xuất dự phòng khi quá tải quota.
* Phát triển thuật toán tổng hợp danh sách đi chợ thông minh: tự động gộp nguyên liệu trùng lặp từ nhiều công thức, chuẩn hóa đơn vị đo lường ($kg \rightarrow g$) và xử lý từ đồng nghĩa vùng miền tiếng Việt (*thịt lợn* $\leftrightarrow$ *thịt heo*).
* Thiết lập hệ thống bảo mật xác thực chuyên sâu với **JWT (JTI claims)**, cơ chế xoay vòng Refresh Token (**Token Rotation**), ngăn chặn Replay Attack và thu hồi phiên đăng xuất tức thì thông qua **Redis Blacklist**.
* Viết và duy trì bộ kiểm thử tự động toàn diện đạt **173 Pytest passed** (có test cô lập dữ liệu đa người dùng chống IDOR) cùng pipeline CI GitHub Actions.
* Đóng gói hệ thống (frontend, backend, AI service, PostgreSQL, Redis, Qdrant) bằng **Docker Compose**, cấu hình Nginx reverse proxy với tính năng SPA routing fallback và nén Gzip.

---

### 🇬🇧 English (For International / English CV)

**NutriAI — Intelligent Vietnamese Nutrition & Meal Planning Platform (Capstone Project)**  
*Full-Stack & AI Engineer* | *Tech Stack: React 19, FastAPI, PostgreSQL, Redis, Qdrant Vector DB, Docker, Gemini AI*

* Architected and implemented a full-stack nutrition platform tailored for Vietnamese culinary dishes, featuring a database of 695 foods and 315 recipes.
* Developed an AI Nutritionist using **RAG (Retrieval-Augmented Generation)** over **Qdrant Vector DB** and Google Gemini, dynamically enriching prompts with real-time user metrics (TDEE, daily consumed calories, hydration).
* Engineered a smart grocery list aggregator that deduplicates cross-recipe ingredients, standardizes metric units, and resolves Vietnamese regional synonyms using NLP heuristics.
* Hardened authentication security by implementing **JWT with unique `jti` claims**, **Refresh Token Rotation**, anti-replay attack protection, and distributed token blacklisting on logout using **Redis**.
* Implemented a comprehensive automated test suite of **173 Pytest unit & integration tests** (including cross-tenant IDOR checks) with a GitHub Actions CI pipeline.
* Containerized the multi-service architecture using **Docker & Docker Compose**, optimizing production images via multi-stage builds and deploying Nginx with SPA routing fallback.

---

## ⚠️ Known Limitations

* **Chưa có quên mật khẩu / xác thực email qua OTP:** backend chưa tích hợp gửi email nên các trang này đã được gỡ khỏi giao diện.
* **Token lưu trong `localStorage`:** thuận tiện cho đồ án nhưng có rủi ro XSS; production nên chuyển refresh token sang cookie `HttpOnly`.
* **Admin quản lý thực phẩm (thêm/sửa/xóa mềm), công thức (thêm/sửa/xóa) và phân quyền admin.**
* Tính năng AI (Vision, Chat RAG) cần `GOOGLE_API_KEY` hợp lệ; khi hết quota, chat dùng cơ chế trả lời dự phòng.
* Thông tin dinh dưỡng chỉ mang tính tham khảo, không thay thế tư vấn y khoa.

---

## 📜 License & Acknowledgements

Distributed under the **MIT License**. See `LICENSE` for more information.  
Built with passion for healthy living and modern software engineering excellence.
