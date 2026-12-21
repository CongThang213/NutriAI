# NutriAI — Kế hoạch hoàn thiện

Mục tiêu: đưa project đồ án thành sản phẩm đủ tốt để đưa vào CV. README phải khớp với thực tế.
Cách dùng: làm theo thứ tự ưu tiên P0, P1, P2, P3. Mỗi task có mục "Xong khi" để tự kiểm tra.

Chú thích: `[x]` đã xong và đã kiểm chứng, `[ ]` chưa làm.

---

## 0. Trạng thái hiện tại

| Hạng mục | Trạng thái |
|---|---|
| Backend pytest | 173 test pass (139 cũ và 32 test mới: upload, admin, cấu hình, IDOR), cần DB đã seed và `pytest-asyncio` |
| Frontend lint và build | Lint sạch, build qua |
| Seed DB trống | `python -m scripts.seed_all` cho 695 thực phẩm và 315 công thức |
| Admin UI | Nối API thật (Dashboard, Users, Foods, Recipes) |
| CI | Đã có workflow, **chưa chạy thật trên GitHub** |
| Chưa commit | Toàn bộ thay đổi của đợt vừa rồi vẫn nằm trong working tree |

Môi trường dev:
- Tài khoản admin: `admin@nutriai.com` / `Admin123!`
- Trên Windows dùng `127.0.0.1` thay cho `localhost` khi mở Swagger (`localhost` bị phân giải sang IPv6 và treo).
  - Backend: http://127.0.0.1:8000/docs
  - AI service: http://127.0.0.1:8001/docs

---

## 1. Đã hoàn thành

- [x] Guard admin ở frontend (`RequireAdmin`), thêm `isAdmin` vào AuthProvider, link "Quản trị" trên Navbar
- [x] Gỡ 4 trang giả: quên mật khẩu, OTP, reset password, success
- [x] Admin Dashboard, Users, Foods, Recipes dùng API thật (`web_app/src/api/adminApi.js`)
- [x] Gỡ trang admin không có backend: AI Models, Knowledge, Settings, form tạo recipe nhiều bước
- [x] Mount `/static/uploads`; upload và xóa ảnh chỉ admin dùng được; kiểm tra magic bytes, dung lượng, path traversal
- [x] `backend/scripts/seed_all.py` và `AUTO_SEED` trong `entrypoint.sh` (chỉ bật ở compose dev)
- [x] Sửa `seed_admin_user.py` lỗi `DetachedInstanceError` khi chạy lần hai
- [x] ESLint từ 11 vấn đề xuống 0
- [x] `DEBUG` mặc định `False`; `print` đổi sang `logging` trong `local_embedding_service.py`
- [x] CI: `.github/workflows/ci.yml`, `backend/requirements-dev.txt`
- [x] 8 test mới: `backend/tests/test_uploads_security.py`

---

## 2. Việc còn lại

### P0 — Phải làm trước khi đưa lên CV

- [x] **T0. THU HỒI Google API key bị lộ trong git (KHẨN)**
  - `ai_services/.env.example` từng chứa một Google API key dạng thật (bắt đầu `AIzaSyAMAT…`). Key này có trong lịch sử commit (554aa8f, 49ea448, f0fa54a, 34bed7a) và đang nằm trên `origin/main`, `origin/develop` và các nhánh feature.
  - Việc cần làm (chỉ chủ tài khoản làm được): vào https://aistudio.google.com/apikey, xóa hoặc tạo lại key đó; kiểm tra Google Cloud Console xem có lượt dùng lạ không; kiểm tra repo GitHub là public hay private.
  - Sau khi thu hồi, key trong lịch sử trở nên vô hại. Viết lại lịch sử (git filter-repo/BFG + force-push) là tùy chọn, rủi ro cao, chỉ làm nếu muốn lịch sử sạch.
  - Xong khi: key cũ không còn hoạt động; `.env` thật dùng key mới và không bị theo dõi bởi git.

- [~] **T1. Commit và push (đã commit 7 nhóm; chờ push để CI chạy) các thay đổi, chia nhóm**
  - Nhóm gợi ý: `feat(admin)`, `security(uploads)`, `feat(seed)`, `ci`, `chore(lint)`.
  - Xong khi: `git status` sạch; CI trên GitHub chạy xanh cả 2 job. Nếu CI đỏ thì sửa workflow (biến môi trường, Redis, thứ tự seed).

- [ ] **T2. Kiểm tra giao diện admin trên trình duyệt**
  - Đăng nhập admin, đi qua Dashboard, Users (tìm kiếm, khóa, xóa, xem chi tiết), Foods (thêm mới), Recipes (duyệt, xóa).
  - Đăng nhập user thường, vào `/admin` phải bị chuyển về `/dashboard`.
  - Xong khi: không có lỗi console; layout không vỡ; mọi thao tác phản hồi đúng.

- [x] **T3. Sửa README cho khớp thực tế (làm sau cùng của P0)**
  - Số liệu: 695 thực phẩm và 315 công thức (đang ghi 664 và 207). Số test: 150 (đang ghi 139).
  - Tài khoản demo: `admin@nutriai.com` / `Admin123!`.
  - Bỏ lệnh E2E `node scratch/test_m15_full_e2e_live.js` (thư mục `scratch/` không tồn tại) hoặc bổ sung script thay thế.
  - Sửa "5 dịch vụ" và "6 services" thành đúng số container (compose dev có 7).
  - Thêm hướng dẫn `seed_all`, `AUTO_SEED`, lệnh chạy test (cần seed và pytest-asyncio), badge CI.
  - Dùng `127.0.0.1` trong link Swagger, kèm ghi chú về `localhost` trên Windows.
  - Bỏ phần mô tả quên mật khẩu, OTP và admin AI/Knowledge nếu có.
  - Xong khi: người lạ clone repo, làm đúng README, chạy được hệ thống mà không cần hỏi.

- [x] **T4. Thêm file `LICENSE` (MIT)**
  - README đang ghi MIT nhưng thiếu file.

- [x] **T5. Thử clone sạch và chạy từ đầu** — đã clone từ GitHub, `docker compose up --build`, admin đăng nhập, đăng ký người dùng mới, seed 695 thực phẩm / 315 công thức, frontend `npm ci` + lint + 36 test + build đều chạy. Phát hiện và sửa 2 lỗi: `entrypoint.sh` bị CRLF khi clone trên Windows (thêm `.gitattributes`), 1 thực phẩm seed chưa được duyệt (694/695 hiển thị).
  - `git clone` vào thư mục mới, `cp .env.example .env`, điền `GOOGLE_API_KEY`, `docker compose up -d --build`.
  - Xong khi: DB tự seed, đăng nhập admin được, chat và vision gọi được AI service.

### P1 — Nên làm (chất lượng và độ tin cậy)

- [x] **T6. Tách cấu hình dev và prod an toàn hơn**
  - `docker-compose.yml`: PgAdmin đang dùng mật khẩu `admin`; đưa vào biến môi trường hoặc chỉ bật qua profile `tools`.
  - Chặn `AUTO_SEED` và `SEED_ADMIN` trong `docker-compose.prod.yml`. Admin hardcode chỉ dành cho dev.
  - `CORS`: thay `allow_methods=["*"]` và `allow_headers=["*"]` bằng danh sách cần thiết (backend và AI service).
  - Xong khi: compose prod không bật được tài khoản admin mặc định. (Đã làm: profile `tools` cho PgAdmin/Redis Commander, cổng dev chỉ mở 127.0.0.1, Postgres host port 5433, chặn seed ở production, CORS siết lại, 154 test pass.)

- [x] **T7. Dọn `.env.example`**
  - File có nhiều khóa không dùng: OpenAI, MongoDB, AWS/S3, Celery, Sentry, Google OAuth. Chỉ giữ khóa mà code thật sự đọc.
  - Gỡ các trường tương ứng trong `backend/app/config.py` nếu không dùng (Celery, MongoDB, OpenAI).
  - Xong khi: mỗi khóa trong `.env.example` đều có chỗ dùng trong code.

- [ ] **T8. Bảo mật token ở frontend**
  - Hiện access và refresh token nằm trong `localStorage` (rủi ro XSS).
  - Tối thiểu: ghi rõ trong README mục "Hạn chế đã biết". Tốt hơn: refresh token dùng cookie `HttpOnly` và `SameSite`; access token giữ trong bộ nhớ.
  - Xong khi: có quyết định rõ ràng và đã ghi tài liệu hoặc đã cài đặt.

- [x] **T9. Kiểm tra IDOR và quyền cho các route chưa có test**
  - Rà `chat_history_search`, `chat_reminder`, `user_memory`, `chat_insight`, `food_log`, `meal_plan`, `recipe` (favorite): mọi truy vấn phải lọc theo `current_user.user_id`.
  - Xác thực AI service: nó gọi backend `/auth/me` để lấy user, nên kiểm tra các endpoint không có header `Authorization` có bị lộ dữ liệu hay không.
  - Xong khi: có test cho từng nhóm route rủi ro. (Đã làm: `tests/test_tenant_isolation.py`; sửa lỗ hổng đọc công thức private theo ID.)
  - AI service đã rà soát bằng đọc code: danh tính luôn lấy từ token (gọi backend `/auth/me`), bỏ qua `user_id` do client gửi; analytics và vision chuyển tiếp token cho backend nên vẫn được lọc theo user.

- [x] **T10. Test cho frontend**
  - Cài Vitest và Testing Library. Test tối thiểu: `RequireAuth`, `RequireAdmin`, `httpClient` (refresh token), một trang admin (mock axios).
  - Thêm bước `npm test` vào CI.
  - Xong khi: CI chạy test frontend. (Đã làm: Vitest 5 + Testing Library, 36 test; phát hiện và sửa lỗi refresh token do axios 1.13.3, nâng lên 1.22.0.)

- [x] **T11. Test cho AI service trong CI**
  - Thư mục `ai_services/tests/` có sẵn nhưng CI chưa chạy. Mock Gemini và Qdrant để test không cần khóa API.
  - Thêm job `ai-service` vào CI.
  - Xong khi: CI chạy `pytest` của AI service, không gọi mạng ngoài. (Đã làm: job `ai-service` trong CI; 21 test pass, 2 test gọi Gemini thật tự bỏ qua khi không có key.)

- [x] **T12. Giao diện admin: phần còn thiếu (đã xong: form thêm Food và Recipe có hướng dẫn; sửa/xóa Food; admin sửa/xóa mọi Recipe ở API; cấp/thu hồi quyền admin cho user; còn: nút Sửa Recipe trên giao diện)** — xong (nút Sửa recipe trên giao diện để sau nếu cần) — đã có nút Sửa recipe (sửa cả nguyên liệu)
  - Backend chưa có `PATCH` và `DELETE` cho foods. Bổ sung endpoint (kèm `require_admin` và test), rồi thêm nút sửa, xóa, xác minh vào trang Foods.
  - Recipes: thêm chức năng sửa công thức (tạo mới đã xong).
  - Users: đổi quyền admin và đặt `email_verified` qua `PATCH /admin/users/{id}/status` (API đã hỗ trợ).
  - Xong khi: admin quản lý được vòng đời thực phẩm và công thức từ UI.

- [-] **T13. Quên mật khẩu thật (tùy chọn, chỉ làm nếu muốn tính năng này)** — bỏ: chỉ làm demo
  - Cần: bảng hoặc Redis lưu token reset có hạn, endpoint `POST /auth/forgot-password` và `POST /auth/reset-password`, gửi email qua SMTP (hoặc Mailpit khi dev), rate limit, và vô hiệu hóa mọi token cũ sau khi đổi mật khẩu.
  - Làm lại 3 trang frontend đã xóa, nối với API thật.
  - Xong khi: reset mật khẩu qua email chạy được, có test.

### P2 — Cải thiện kỹ thuật

- [-] **T14. Tách các file quá lớn** — bỏ: giữ nguyên cấu trúc file, chỉ dọn code cho sạch
  - `ai_services/app/services/vision_service.py` (~1400 dòng), `function_calling_tools.py` (~1170), `backend/app/services/meal_plan_generator.py` (~940), `web_app/src/pages/AiPage.jsx` (~1190), `GoalsPage.jsx` (~870).
  - Tách theo trách nhiệm; giữ nguyên hành vi, chạy lại toàn bộ test sau mỗi lần tách.

- [x] **T15. Logging thống nhất** — backend cấu hình logging theo LOG_LEVEL; các print còn lại chỉ nằm trong khối chạy thử `__main__`
  - Còn `print` trong khối `__main__` của `backend/app/database.py` và `local_embedding_service.py`; chuyển sang `logging` hoặc xóa.
  - Bật `LOG_LEVEL` từ cấu hình; log JSON ở prod nếu cần.

- [x] **T16. Dọn route cũ trong `backend/app/main.py`** — xóa route cũ; frontend dùng /api/v1 hết; AI service đã dùng /api/v1 sẵn
  - Các route "legacy" không prefix (`include_in_schema=False`) trùng với `/api/v1`. Thống nhất client dùng `/api/v1`, rồi xóa route cũ.
  - Frontend hiện trộn hai kiểu (`/foods` và `/api/v1/recipes`); đổi hết sang `/api/v1`.

- [x] **T17. Thay `@app.on_event` bằng `lifespan`** (FastAPI đã deprecate; `main.py` cảnh báo ở các dòng `startup`/`shutdown`). — backend và AI service dùng lifespan

- [x] **T18. Giảm kích thước bundle frontend** — main bundle 1223kB -> 358kB nhờ lazy-load trang
  - Vite cảnh báo chunk lớn. Dùng `React.lazy` cho trang admin và các trang nặng (Recharts), cấu hình `manualChunks`.

- [x] **T19. Cấu hình pytest**
  - Thêm `pytest.ini` hoặc `pyproject.toml` với `asyncio_mode` và đăng ký marker, để hết cảnh báo `Unknown pytest.mark.asyncio`.
  - Test DB riêng: sửa `conftest.py` để mặc định dùng DB test, không dùng DB dev (hiện `create_all` chạy trên DB dev nếu không đặt `TEST_DATABASE_URL`).

- [x] **T20. Chuẩn hóa chất lượng code Python** — ruff (F,E9) cho backend và AI service, có trong CI; bỏ mypy
  - Thêm `ruff` (lint và format) cho backend và AI service; thêm bước vào CI.
  - Thêm type check nhẹ (`mypy` hoặc `pyright`) cho `app/services` nếu thời gian cho phép.

- [-] **T21. Healthcheck và quan sát** — bỏ: DB đã ổn
  - Endpoint `/health` kiểm tra thật DB, Redis, Qdrant (không chỉ trả `ok`).
  - Request ID và log có cấu trúc để truy vết lỗi.

### P3 — Hoàn thiện hồ sơ (để dùng cho CV)

- [x] **T22. Ảnh chụp màn hình và GIF demo vào README** (đăng nhập, nhật ký, vision, chat RAG, thực đơn, đi chợ, admin). — đã có 14 ảnh trong `docs/screenshots/` và mục Screenshots trong README (từ tài khoản demo). đã có ảnh AI Vision và Chatbot RAG (kết quả Gemini thật, `15-ai-vision.png`, `16-ai-chat.png`). Chưa có GIF.
- [x] **T23. Tài liệu kiến trúc ngắn** (`docs/ARCHITECTURE.md`): luồng backend ⇄ AI service, RAG, luồng token. Cập nhật `docs/BAO_CAO.MD` và `docs/WEB_APP_BUILD_GUIDE.md` cho khớp hiện trạng. — đã viết `docs/ARCHITECTURE.md`; README đã trỏ tới. `docs/BAO_CAO.MD` và `WEB_APP_BUILD_GUIDE.md` chưa cập nhật.
- [ ] **T24. Cập nhật Postman collection** theo API hiện tại (thêm các endpoint admin và uploads).
- [ ] **T25. Triển khai demo công khai** (VPS hoặc dịch vụ miễn phí) dùng `docker-compose.prod.yml` và Nginx trong `deploy/`; ghi URL demo vào README. Dùng mật khẩu admin riêng, không dùng mật khẩu mặc định. — hoãn đến khi hoàn thiện xong project
- [-] **T26. Đánh giá chất lượng AI** (số liệu để nói trong CV): chạy `scripts/evaluate_vision_sample_set.py`, ghi độ chính xác nhận diện, và vài ví dụ câu hỏi RAG kèm kết quả. Chỉ ghi số liệu đã đo thật. — script đã sửa lỗi mã hóa trên Windows và chạy được, nhưng Gemini trả 429 (hết credit/quota) nên chưa có số liệu hợp lệ; chạy lại khi key còn quota. Không ghi số đo lỗi vào CV.
  - Bỏ: kết quả phụ thuộc model/quota Gemini miễn phí.
- [x] **T27. Rà soát CV/README: mọi con số và tính năng phải kiểm chứng được** (test, số món, số công thức, "chống IDOR", "token rotation").

---

## 3. Lệnh hữu ích

```bash
# Dựng hệ thống (dev, tự seed khi DB trống)
docker compose up -d --build

# Seed thủ công (idempotent)
docker exec -e PYTHONPATH=/app nutriai_backend python -m scripts.seed_all

# Chạy test backend trên DB tạm (không đụng DB dev)
docker exec nutriai_postgres sh -c 'psql -U "$POSTGRES_USER" -d postgres -c "CREATE DATABASE nutriai_testdb"'
U=postgresql://nutriai_user:nutriai_pass_dev@postgres:5432/nutriai_testdb
docker exec -e DATABASE_URL=$U -e TEST_DATABASE_URL=$U -e PYTHONPATH=/app nutriai_backend \
  sh -c 'alembic upgrade head && python -m scripts.seed_all && python -m pytest -q'
docker exec nutriai_postgres sh -c 'psql -U "$POSTGRES_USER" -d postgres -c "DROP DATABASE nutriai_testdb"'

# Frontend
cd web_app && npm run lint && npm run build
```

Lưu ý khi chạy trong container: image backend chưa cài `pytest`. Cài tạm bằng `docker exec -u root nutriai_backend pip install pytest pytest-asyncio` (CI đã dùng `requirements-dev.txt`).

---

## 4. Thứ tự đề xuất

1. T1 (commit, CI xanh), T2 (kiểm tra UI admin)
2. T6, T7, T9 (bảo mật và cấu hình)
3. T10, T11, T19 (test)
4. T12 (admin đầy đủ), tùy chọn T13
5. T14–T21 (chất lượng kỹ thuật)
6. T3, T4, T22–T27 (README, tài liệu, demo; README làm sau cùng)
7. T5 (clone sạch kiểm tra lần cuối trước khi đưa lên CV)


## Việc ngoài plan đã xử lý
- `npm audit`: 24 → 0 lỗ hổng (`npm audit fix`, không breaking).
- AI service: host Redis lấy từ `REDIS_URL` thay vì hardcode.
- Còn lại: chuyển `google.generativeai` (đã ngừng hỗ trợ) sang `google.genai`; ảnh hưởng 4 file trong AI service.

## T28. Làm mới giao diện (theo yêu cầu: nền kem, xanh lá chủ đạo, cam/mật ong nhấn)
- [x] Giai đoạn 1: đổi toàn bộ app người dùng từ nền tối sang nền kem `#FDFBF7`; font Be Vietnam Pro; token màu (`cream`, `honey`, `warm`, `macro.*`) trong `tailwind.config.js`; bỏ các biến thể `dark:`; thanh điều hướng còn 4 mục chính + menu "Khám phá".
- [x] Giai đoạn 2 (đã làm, 4 test mới): dựng lại Dashboard theo bố cục: vòng/thanh mục tiêu calo ở trên, macro (Đạm/Tinh bột/Béo, màu cố định) và nước ở giữa, bữa ăn kèm nút "+" ở dưới; calo vượt mục tiêu dùng cam/vàng thay vì đỏ.
- [x] Giai đoạn 3 (đã làm: ảnh món bằng emoji + nền pastel theo tên món `FoodThumb`, màu macro cố định toàn app, nút + ở Dashboard mở sẵn form đúng bữa, sửa lỗi modal lệch 32px và chữ nhạt trên nền sáng): ảnh món (ảnh mẫu theo nhóm thực phẩm), hiệu ứng khen khi đạt mục tiêu, rà soát từng trang còn lại (Goals, Profile, Settings, Recipes...).
- Quét mã vạch: bỏ (tính năng nâng cao, ít dùng).
