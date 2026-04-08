# CHƯƠNG 3. PHÂN TÍCH, THIẾT KẾ VÀ XÂY DỰNG HỆ THỐNG NUTRIAI

Chương này trình bày phần phân tích và thiết kế cốt lõi của hệ thống NutriAI. Trọng tâm của chương là mô tả các tác nhân sử dụng, các use case chính, và luồng nghiệp vụ tổng quan của hệ thống trước khi đi vào các phần kỹ thuật chi tiết như kiến trúc, cơ sở dữ liệu, API và giao diện người dùng. Cách trình bày này giúp làm rõ hệ thống vận hành như thế nào, từ đó tạo nền tảng cho các chương triển khai phía sau.

## 3.1. Use case và luồng nghiệp vụ tổng quan

NutriAI là hệ thống quản lý dinh dưỡng thông minh được xây dựng để hỗ trợ người dùng theo dõi chế độ ăn uống, ghi nhận bữa ăn, kiểm soát cân nặng, xem dashboard dinh dưỡng và sử dụng các tính năng AI như chatbot tư vấn hoặc nhận diện món ăn từ ảnh. Ở góc nhìn thiết kế, phần này nhằm xác định rõ ai tương tác với hệ thống, hệ thống phục vụ những nghiệp vụ nào, và các luồng xử lý chính được tổ chức ra sao.

Về mặt nghiệp vụ, hệ thống chỉ có hai actor chính là người dùng thường và quản trị viên. AI services không được xem là actor trong use case diagram, mà là thành phần nội bộ của hệ thống, phục vụ cho các chức năng như chatbot, Vision AI và phân tích thông minh.

### 3.1.1. Tác nhân hệ thống

| Tác nhân | Vai trò | Nhóm chức năng chính |
|---|---|---|
| Người dùng thường | Sử dụng các chức năng dinh dưỡng cá nhân | Đăng ký / đăng nhập, quản lý hồ sơ, ghi nhận bữa ăn, theo dõi cân nặng, xem dashboard, lập meal plan, chatbot dinh dưỡng, nhận diện món ăn |
| Quản trị viên | Vận hành và kiểm soát lớp quản trị | Quản lý người dùng, xem thống kê quản trị |

### 3.1.2. Use case tổng quan toàn hệ thống

Hình 3.1. Biểu đồ use case tổng quan của hệ thống NutriAI (User + Admin)

```mermaid
flowchart LR
	U[Người dùng thường]
	A[Quản trị viên]

	UC1((Đăng ký / Đăng nhập))
	UC2((Quản lý hồ sơ))
	UC3((Ghi nhận bữa ăn))
	UC4((Theo dõi cân nặng))
	UC5((Xem dashboard dinh dưỡng))
	UC6((Lập meal plan))
	UC7((Chatbot dinh dưỡng))
	UC8((Nhận diện món ăn))
	UC9((Quản lý người dùng))
	UC10((Xem thống kê quản trị))

	U --> UC1
	U --> UC2
	U --> UC3
	U --> UC4
	U --> UC5
	U --> UC6
	U --> UC7
	U --> UC8

	A --> UC9
	A --> UC10
```

Các use case của người dùng thường được nhóm theo chuỗi thao tác thực tế như sau:

| Use case | Đầu vào | Xử lý chính | Đầu ra |
|---|---|---|---|
| Đăng ký / đăng nhập | Email, mật khẩu | Xác thực thông tin, tạo phiên đăng nhập | Phiên làm việc hợp lệ |
| Quản lý hồ sơ | Thông tin cá nhân, mục tiêu sức khỏe | Lưu và cập nhật dữ liệu người dùng | Hồ sơ cá nhân hoàn chỉnh |
| Ghi nhận bữa ăn | Món ăn, khẩu phần, số lượng | Tính toán calories và macro | Nhật ký dinh dưỡng |
| Theo dõi cân nặng | Giá trị cân nặng theo ngày | Lưu lịch sử cân nặng và xu hướng | Biểu đồ theo dõi cân nặng |
| Xem dashboard | Dữ liệu nhật ký và mục tiêu | Tổng hợp và hiển thị chỉ số | Dashboard dinh dưỡng |
| Lập meal plan | Mục tiêu dinh dưỡng | Phân bố bữa ăn theo năng lượng | Kế hoạch ăn uống |
| Chatbot dinh dưỡng | Câu hỏi người dùng | Truy xuất tri thức và sinh phản hồi | Câu trả lời tư vấn |
| Nhận diện món ăn | Ảnh món ăn | Vision AI phân tích nội dung ảnh | Món ăn / thông tin dinh dưỡng gợi ý |

## 3.2. Thiết kế kiến trúc hệ thống

Mục này trình bày kiến trúc hệ thống NutriAI theo đúng mô hình triển khai hiện tại: frontend React (web_app), backend FastAPI, AI services FastAPI, PostgreSQL, Redis, Qdrant và các dịch vụ hỗ trợ quản trị trong Docker Compose. Trọng tâm là làm rõ ranh giới trách nhiệm giữa các lớp, cách các thành phần kết nối với nhau, và các quyết định thiết kế quan trọng.

### 3.2.1. Tổng quan mô hình hệ thống

NutriAI được thiết kế theo mô hình tách lớp theo năng lực nghiệp vụ:

1. Lớp trình bày: web app giao tiếp qua HTTP API.
2. Lớp nghiệp vụ lõi: backend xử lý xác thực, dữ liệu người dùng, nhật ký dinh dưỡng, meal plan, analytics nền tảng.
3. Lớp AI chuyên biệt: AI services xử lý vision, chatbot RAG, AI insights.
4. Lớp dữ liệu: PostgreSQL lưu dữ liệu giao dịch, Redis lưu cache/session, Qdrant lưu vector cho truy xuất ngữ nghĩa.

Mô hình này giúp tách rõ chức năng truyền thống và chức năng AI, giảm mức độ phụ thuộc chéo, thuận tiện mở rộng từng phần theo tải thực tế.

Hình 3.2. Sơ đồ kiến trúc tổng thể hệ thống NutriAI

```mermaid
flowchart TB
	U[User/Admin trên trình duyệt]
	FE[Web App - React Vite]

	BE[Backend API - FastAPI :8000]
	AI[AI Services - FastAPI :8001]

	PG[(PostgreSQL :5432)]
	RD[(Redis :6379)]
	QD[(Qdrant :6333)]

	U --> FE
	FE --> BE
	FE --> AI

	BE --> PG
	BE --> RD
	BE --> AI

	AI --> RD
	AI --> QD
	AI --> BE
```

### 3.2.2. Phân tách frontend, backend, AI services

Về luồng kết nối thực tế trong mã nguồn, frontend sử dụng hai API client riêng:

1. Client backend: gọi các endpoint nghiệp vụ chuẩn (auth, profile, food logs, meal plans, admin).
2. Client AI: gọi các endpoint AI (vision/analyze, chat/ask, analytics insights).

Backend và AI services đều triển khai bằng FastAPI nhưng đóng vai trò khác nhau:

1. Backend là nguồn dữ liệu chuẩn (source of truth) cho thông tin tài khoản, mục tiêu, nhật ký bữa ăn, cân nặng.
2. AI services xử lý tác vụ AI và trong nhiều luồng sẽ gọi ngược backend để xác thực token hoặc lấy/ghi dữ liệu nghiệp vụ.

Hình 3.3. Sơ đồ kết nối giữa frontend - backend - AI services - database

```mermaid
flowchart LR
	FE[Frontend Web App]
	BAPI[Backend API]
	AIS[AI Services]

	AUTH[(JWT Auth)]
	DATA[(PostgreSQL)]
	CACHE[(Redis)]
	VDB[(Qdrant)]

	FE -->|REST: /auth, /food-logs, /meal-plans, /admin| BAPI
	FE -->|REST: /vision, /chat, /analytics insights| AIS

	BAPI --> AUTH
	BAPI --> DATA
	BAPI --> CACHE

	AIS -->|validate user, log meal, read analytics| BAPI
	AIS --> CACHE
	AIS --> VDB
```

### 3.2.3. Vai trò của từng thành phần

Bảng 3.1. Mô tả vai trò các service trong kiến trúc NutriAI

| Thành phần | Công nghệ | Vai trò chính | Dữ liệu/chức năng chính |
|---|---|---|---|
| Frontend (web_app) | React + Vite | Giao diện người dùng và quản trị | Gọi API backend/AI, hiển thị dashboard, form nhập liệu, trang admin |
| Backend API | FastAPI + SQLAlchemy | Nghiệp vụ lõi và quản trị dữ liệu | JWT auth, user/profile/goal, food log, weight log, meal plan, analytics nền |
| AI Services | FastAPI + Gemini | Xử lý AI chuyên biệt | Vision nhận diện món ăn, chatbot RAG, AI insights theo tuần/mục tiêu/xu hướng |
| PostgreSQL | PostgreSQL 15 | Lưu trữ giao dịch chính | User, goal, food logs, meal plans, recipes, dữ liệu nghiệp vụ |
| Redis | Redis 7 | Cache và dữ liệu tạm | Cache AI, session hội thoại/chat memory, tối ưu truy xuất |
| Qdrant | Qdrant | Vector database cho RAG | Lưu embedding, tìm kiếm ngữ nghĩa cho chatbot |
| PgAdmin | dpage/pgadmin4 | Công cụ quản trị DB (dev/ops) | Giám sát và thao tác PostgreSQL |
| Redis Commander | redis-commander | Công cụ quản trị Redis (dev/ops) | Quan sát keyspace, kiểm tra cache/session |

### 3.2.4. Design decisions

Các quyết định thiết kế trong NutriAI ưu tiên tính tách biệt trách nhiệm, dễ mở rộng và phù hợp với triển khai container hóa hiện tại.

Bảng 3.2. Design decisions chính của hệ thống

| Quyết định | Lý do chọn | Tác động |
|---|---|---|
| Tách AI services khỏi backend | Giảm coupling giữa nghiệp vụ chuẩn và xử lý AI; dễ nâng cấp model, timeout, tài nguyên riêng | Dễ scale độc lập service AI, giảm rủi ro lan lỗi sang backend lõi |
| Dùng REST API giữa các thành phần | Đơn giản, nhất quán với FastAPI, dễ debug bằng Postman/Swagger | Tích hợp frontend nhanh, dễ chuẩn hóa API contract |
| Dùng Qdrant cho vector search | Hỗ trợ truy xuất ngữ nghĩa cho chatbot RAG tốt hơn truy vấn keyword thuần | Nâng chất lượng trả lời chatbot theo ngữ cảnh tri thức |
| Dùng Redis cho cache/session | Tăng tốc phản hồi và lưu hội thoại ngắn hạn cho chatbot | Giảm tải xử lý lặp, cải thiện trải nghiệm người dùng |
| Triển khai bằng Docker Compose | Đồng nhất môi trường dev/test, khởi chạy đa service nhanh | Vận hành local thuận tiện, dễ mở rộng sang môi trường triển khai khác |

Hình 3.4. Sơ đồ deployment theo Docker Compose

```mermaid
flowchart TB
	subgraph HOST[Docker Host]
		subgraph NET[nutriai_network]
			BE[backend container :8000]
			AI[ai_service container :8001]
			PG[postgres container :5432]
			RD[redis container :6379]
			QD[qdrant container :6333]
			PGA[pgadmin container :5050]
			RC[redis_commander container :8081]
		end

		V1[(postgres_data)]
		V2[(redis_data)]
		V3[(qdrant_data)]
		V4[(uploads)]
		V5[(ai_temp_uploads)]
	end

	BE --> PG
	BE --> RD
	BE --> AI
	AI --> QD
	AI --> RD
	AI --> BE

	PG --> V1
	RD --> V2
	QD --> V3
	BE --> V4
	AI --> V5
```

## 3.3. Thiết kế luồng nghiệp vụ và tương tác API

Sau khi xác định kiến trúc tổng thể, phần này mô tả cách các thành phần thực sự tương tác trong những luồng nghiệp vụ cốt lõi của NutriAI. Mục tiêu là cho thấy dữ liệu đi từ giao diện đến backend/AI services và quay về giao diện như thế nào, đồng thời làm rõ các API chính được dùng trong từng nhóm chức năng.

### 3.3.1. Luồng xác thực và cá nhân hóa người dùng

Luồng đầu tiên của hệ thống là xác thực người dùng. Frontend gọi backend để đăng ký, đăng nhập và lấy thông tin phiên hiện tại. Backend dùng JWT làm cơ chế xác thực chính, sau đó frontend giữ access token và refresh token để duy trì phiên làm việc.

Hình 3.5. Luồng xác thực và lấy hồ sơ người dùng

```mermaid
flowchart LR
	U[Người dùng]
	FE[Frontend]
	BE[Backend API]
	DB[(PostgreSQL)]

	U --> FE
	FE -->|POST /auth/register, /auth/login| BE
	FE -->|GET /auth/me| BE
	BE --> DB
	BE -->|JWT + profile + goal| FE
```

Luồng này phục vụ các chức năng như đăng nhập, hiển thị tên người dùng, lấy mục tiêu hiện tại và cá nhân hóa các trang dashboard, meal plan và analytics.

### 3.3.2. Luồng ghi nhận bữa ăn, cân nặng và meal plan

Đây là nhóm luồng nghiệp vụ chính của backend. Người dùng có thể nhập bữa ăn thủ công, ghi nhận cân nặng hoặc tạo meal plan. Backend xử lý dữ liệu theo mô hình request/response và lưu các kết quả xuống PostgreSQL.

Hình 3.6. Luồng ghi nhận dữ liệu dinh dưỡng và meal plan

```mermaid
flowchart TB
	U[Người dùng]
	FE[Frontend]
	BE[Backend API]
	DB[(PostgreSQL)]

	U --> FE
	FE -->|POST /food-logs/| BE
	FE -->|POST /food-logs/weight| BE
	FE -->|POST /api/v1/meal-plans/generate| BE
	FE -->|GET /analytics/*| BE

	BE --> DB
	DB --> BE
	BE --> FE
```

Các nhóm API tiêu biểu trong luồng này gồm:

| Nhóm chức năng | API chính | Ý nghĩa |
|---|---|---|
| Ghi nhận bữa ăn | `POST /food-logs/` | Tạo nhật ký bữa ăn mới từ món ăn/recipe/vision |
| Xem nhật ký theo ngày | `GET /food-logs/?meal_date=...` | Lấy danh sách log của một ngày cụ thể |
| Tổng hợp dinh dưỡng ngày | `GET /food-logs/summary?meal_date=...` | Trả về calories và macro trong ngày |
| Ghi nhận cân nặng | `POST /food-logs/weight` | Lưu hoặc cập nhật cân nặng theo ngày |
| Lịch sử cân nặng | `GET /food-logs/weight` | Lấy danh sách cân nặng có phân trang |
| Tạo meal plan | `POST /api/v1/meal-plans/generate` | Sinh kế hoạch ăn uống theo mục tiêu |
| Phân tích meal plan | `GET /api/v1/meal-plans/{plan_id}/analysis` | Đánh giá kế hoạch đã tạo |
| Thống kê dinh dưỡng | `GET /analytics/nutrition-trends`, `GET /analytics/weight-progress`, `GET /analytics/macro-distribution` | Hiển thị biểu đồ và xu hướng |

### 3.3.3. Luồng AI hỗ trợ: Vision, chatbot và insights

AI services là lớp tạo khác biệt chính của NutriAI. Backend đảm nhiệm dữ liệu giao dịch chuẩn, còn AI services chuyển dữ liệu đó thành trải nghiệm có ngữ cảnh như nhận diện món ăn và tư vấn hội thoại.

Về triển khai, `ai_services` là FastAPI service độc lập, gồm router vision, chat, nutrition proxy và analytics insights; dùng Gemini cho suy luận, Qdrant cho RAG, Redis cho cache vision, và gọi ngược backend khi cần xác thực hoặc ghi dữ liệu nghiệp vụ.

Trong phạm vi triển khai hiện tại của nhóm, phần trọng tâm của AI tập trung vào hai luồng cốt lõi:

1. Vision AI nhận ảnh món ăn, chuẩn hóa tên món, đối chiếu catalog backend và trả về danh sách khẩu phần.
2. Chatbot RAG trả lời câu hỏi dinh dưỡng dựa trên tài liệu trong Qdrant, lịch sử hội thoại và user context.

Function calling và AI insights đã có nền tảng ở tầng AI service, nhưng trong chương này chỉ trình bày ở mức giới thiệu vì frontend chưa ưu tiên triển khai sâu hai luồng đó.

Hình 3.7. Luồng tổng quan AI (bao gồm endpoint và thành phần chính)

```mermaid
flowchart LR
	U[Người dùng]
	FE[Frontend]
	AIS[AI Services]
	BE[Backend API]
	QD[(Qdrant)]
	RD[(Redis)]
	DB[(PostgreSQL)]

	U --> FE
	FE -->|POST /vision/analyze| AIS
	FE -->|POST /vision/calculate-nutrition| AIS
	FE -->|POST /vision/log-meal| AIS
	FE -->|POST /chat/ask| AIS
	FE -->|POST /chat/function-calling| AIS
	FE -->|POST /chat/with-vision| AIS
	FE -->|POST /analytics/weekly-insights\nPOST /analytics/goal-insights\nPOST /analytics/nutrition-trend-insights| AIS

	AIS --> RD
	AIS --> QD
	AIS --> BE
	AIS --> DB
	AIS --> FE
```

### 3.3.3.1. Vision AI: nhận diện món ăn và chuẩn hóa khẩu phần

Vision AI hỗ trợ nhập bữa ăn bằng ảnh. Endpoint chính `POST /vision/analyze` nhận ảnh `multipart/form-data` và `user_hint` tùy chọn; ảnh được validate, nén rồi gửi Gemini Vision để nhận diện món ăn.

Sau khi nhận diện, AI service đối chiếu với catalog dinh dưỡng nội bộ. Response `vision/analyze` gồm:

1. `is_food`: xác nhận ảnh có phải món ăn hay không.
2. `food_name`: tên món đã chuẩn hóa.
3. `food_type`: phân loại `recipe` hoặc `ingredient`.
4. `database_match`: bản ghi khớp nhất từ backend, gồm `item_id`, `item_type`, dinh dưỡng và điểm khớp.
5. `alternatives` và `portion_presets`: phương án thay thế và khẩu phần gợi ý.
6. `needs_retry`, `retry_suggestions`, `from_cache`: trạng thái chất lượng và cache.

Từ `vision_context`, frontend gọi `POST /vision/calculate-nutrition` để tính calories/macro, hoặc `POST /vision/log-meal` để ghi bữa ăn. Ở bước log meal, AI service yêu cầu Bearer token và gọi backend `/api/v1/food-logs/` cùng `/api/v1/food-logs/summary`.

Vision AI được tối ưu cho món Việt bằng alias và quy tắc chuẩn hóa tên; khi Gemini trả JSON lỗi định dạng, service có retry và phục hồi mềm.

Hình 3.7b. Luồng xử lý Vision AI từ ảnh đến log bữa ăn

```mermaid
flowchart LR
	U[Người dùng]
	FE[Frontend]
	VRT[POST /vision/analyze]
	VS[VisionService]
	GM[Gemini Vision]
	RD[(Redis Cache)]
	BE[Backend /api/v1/nutrition]
	DB[(PostgreSQL)]

	U --> FE
	FE --> VRT
	VRT --> VS
	VS --> GM
	VS --> RD
	VS --> BE
	BE --> DB
	VS --> FE
```

### 3.3.3.2. Chatbot RAG: hỏi đáp theo ngữ cảnh và truy xuất tri thức

Chatbot là luồng hội thoại chính của NutriAI. Endpoint `POST /chat/ask` xử lý hỏi đáp RAG; `POST /chat/with-vision` dùng khi đã có `vision_context` từ Vision AI.

Luồng `POST /chat/ask` gồm các bước chính:

1. Nhận câu hỏi và kiểm tra đầu vào rỗng.
2. Chuẩn hóa câu hỏi bằng `preprocess_query()` để tăng chất lượng semantic search.
3. Truy xuất tài liệu liên quan từ Qdrant qua `RetrievalService.search()`.
4. Xây prompt bằng `chatbot_prompt.py`, gồm lịch sử hội thoại, user context và tài liệu truy xuất.
5. Sinh câu trả lời bằng Gemini 2.5 Flash và trả về `answer`, `sources`, `session_id`, `processing_time_ms`, `retrieved_docs`.

Điểm mạnh của chatbot là giữ ngữ cảnh qua `memory_service`: mỗi phiên gắn `session_id`, lưu lịch sử user/assistant turn và tái sử dụng cho câu hỏi nối tiếp.

Với `POST /chat/with-vision`, chatbot tận dụng `vision_context` từ ảnh món ăn; nếu context đã có dinh dưỡng có cấu trúc, hệ thống có thể bỏ truy xuất bổ sung để giảm độ trễ.

Hình 3.7c. Luồng xử lý chatbot RAG

```mermaid
flowchart TB
	U[Người dùng]
	FE[Frontend]
	AR[POST /chat/ask]
	AV[POST /chat/with-vision]
	MS[MemoryService]
	RS[RetrievalService]
	CP[Prompt builder]
	GM[Gemini 2.5 Flash]
	QD[(Qdrant)]

	U --> FE
	FE --> AR
	FE --> AV

	AR --> MS
	AR --> RS
	RS --> QD
	AR --> CP
	CP --> GM
	GM --> AR

	AV --> RS
	AV --> CP
	AV --> GM
```

### 3.3.3.3. Function calling và AI insights (giới thiệu)

Ngoài hai luồng chính ở trên, AI service hiện đã có sẵn hai hướng mở rộng:

1. Function calling: chatbot có thể gọi tool để thực hiện một số hành động nghiệp vụ như tìm món, log bữa ăn, đổi goal hoặc tạo meal plan.
2. AI insights: tổng hợp dữ liệu analytics từ backend và sinh nhận xét ngắn gọn (tuần, mục tiêu, xu hướng).

Trong phạm vi hiện tại, hai luồng này được xem là hướng mở rộng: backend và AI service đã sẵn sàng ở mức API/service, còn giao diện người dùng sẽ được phát triển ở giai đoạn sau.

### 3.3.3.4. Dịch vụ nền hỗ trợ AI

Để các luồng trên hoạt động ổn định, AI service còn có một số lớp trợ lực quan trọng:

1. `RetrievalService`: kết nối Qdrant, vector hóa câu hỏi và tìm tài liệu liên quan theo semantic similarity.
2. `MemoryService`: lưu session và lịch sử hội thoại cho chatbot.
3. `VisionService`: xử lý ảnh, nén ảnh, gọi Gemini Vision, retry khi JSON lỗi và cache kết quả vào Redis.
4. `FunctionCallingTools`: cầu nối giữa model và backend nghiệp vụ.
5. `error_response`: chuẩn hóa lỗi JSON giữa các route để frontend xử lý thống nhất.

Các lớp này giúp AI services vận hành ổn định theo mô hình nhiều tầng: nhận diện, truy xuất tri thức, sinh phản hồi và điều phối nghiệp vụ.

### 3.3.3.5. Giá trị thiết kế

Thiết kế tách AI services thành service riêng mang lại các lợi ích rõ ràng:

1. Có thể thay model, prompt hoặc chiến lược retry mà không ảnh hưởng backend lõi.
2. Dễ tối ưu cache, timeout, fallback và giới hạn độ dài đầu vào cho từng luồng AI.
3. Dễ test từng module riêng biệt: vision, chat RAG, function calling, analytics insights.
4. Dễ mở rộng tính năng AI mà vẫn giữ API contract rõ ràng cho frontend.

Tổng thể, đây là lớp tạo giá trị khác biệt của NutriAI: backend đảm bảo tính đúng đắn của dữ liệu, còn AI services nâng dữ liệu đó thành trải nghiệm thông minh và có ngữ cảnh.

### 3.3.4. Quy ước tương tác API

Để các luồng trên hoạt động nhất quán, hệ thống áp dụng một số quy ước API cơ bản:

1. Backend nghiệp vụ dùng REST và trả JSON chuẩn cho frontend.
2. Xác thực người dùng dựa trên Bearer JWT ở các endpoint cần quyền truy cập.
3. AI services gọi ngược backend khi cần kiểm tra danh tính người dùng hoặc đồng bộ dữ liệu nghiệp vụ.
4. Các endpoint AI chuyên biệt được tách ra để có timeout dài hơn và cho phép xử lý riêng theo tài nguyên của model.
5. Redis và Qdrant được dùng như lớp hỗ trợ, không thay thế PostgreSQL trong vai trò lưu trữ giao dịch.

Hình 3.8. Sơ đồ tổng hợp trao đổi API giữa các lớp hệ thống

```mermaid
sequenceDiagram
	actor User as Người dùng
	participant FE as Frontend
	participant BE as Backend API
	participant AIS as AI Services
	participant DB as PostgreSQL
	participant RD as Redis
	participant QD as Qdrant

	User->>FE: Thực hiện thao tác
	FE->>BE: Gọi API nghiệp vụ
	BE->>DB: Đọc/ghi dữ liệu
	BE-->>FE: Trả JSON kết quả

	FE->>AIS: Gọi API AI
	AIS->>RD: Đọc/ghi cache hoặc memory
	AIS->>QD: Truy xuất vector RAG
	AIS->>BE: Lấy/ghi dữ liệu nghiệp vụ khi cần
	AIS-->>FE: Trả kết quả AI
```

## 3.4. Thiết kế cơ sở dữ liệu

Mục này mô tả thiết kế cơ sở dữ liệu giao dịch của NutriAI trong PostgreSQL. Thiết kế bám theo các model SQLAlchemy hiện có của backend, tập trung vào nhóm bảng người dùng, dinh dưỡng, nhật ký theo dõi, công thức và meal plan.

### 3.4.1. Tổng quan mô hình dữ liệu

Cơ sở dữ liệu được tổ chức thành các cụm nghiệp vụ chính:

1. Cụm người dùng: `users`, `user_profiles`, `user_goals`.
2. Cụm danh mục dinh dưỡng: `foods`, `food_servings`, `portion_presets`, `recipes`, `recipe_ingredients`.
3. Cụm ghi nhận theo dõi: `food_logs`, `weight_logs`.
4. Cụm kế hoạch ăn uống: `meal_plans`, `meal_plan_items`.
5. Cụm tương tác người dùng với công thức: `recipe_favorites`.

Hình 3.9. ERD tổng quan cơ sở dữ liệu NutriAI

```mermaid
erDiagram
	USERS ||--o| USER_PROFILES : has
	USERS ||--o{ USER_GOALS : sets
	USERS ||--o{ FOOD_LOGS : logs
	USERS ||--o{ WEIGHT_LOGS : tracks
	USERS ||--o{ MEAL_PLANS : owns
	USERS ||--o{ RECIPE_FAVORITES : favorites

	FOODS ||--o{ FOOD_SERVINGS : has
	FOODS ||--o{ PORTION_PRESETS : has
	RECIPES ||--o{ PORTION_PRESETS : has
	RECIPES ||--o{ RECIPE_INGREDIENTS : contains
	FOODS ||--o{ RECIPE_INGREDIENTS : referenced_by

	MEAL_PLANS ||--o{ MEAL_PLAN_ITEMS : contains
	FOODS ||--o{ MEAL_PLAN_ITEMS : used_by

	FOODS o|--o{ FOOD_LOGS : referenced_if_available
	RECIPES ||--o{ RECIPE_FAVORITES : is_favorited
```

### 3.4.2. Thiết kế các bảng lõi

Bảng 3.3. Nhóm bảng và vai trò nghiệp vụ

| Nhóm bảng | Bảng | Mục đích |
|---|---|---|
| Tài khoản người dùng | `users`, `user_profiles`, `user_goals` | Quản lý đăng nhập, hồ sơ sức khỏe và mục tiêu dinh dưỡng |
| Danh mục thực phẩm/công thức | `foods`, `food_servings`, `recipes`, `recipe_ingredients`, `portion_presets` | Lưu dữ liệu dinh dưỡng chuẩn, khẩu phần và cấu trúc công thức |
| Theo dõi thực tế | `food_logs`, `weight_logs` | Lưu nhật ký bữa ăn và lịch sử cân nặng theo ngày |
| Lập kế hoạch ăn uống | `meal_plans`, `meal_plan_items` | Lưu kế hoạch nhiều ngày và từng món theo từng bữa |
| Tương tác người dùng | `recipe_favorites` | Lưu danh sách công thức yêu thích của từng người dùng |

Các khóa chính đều dùng UUID để thuận lợi mở rộng đa dịch vụ và giảm phụ thuộc vào khóa tự tăng. Hầu hết bảng có trường thời gian `created_at`, `updated_at` và cờ `is_deleted` (soft delete) thông qua mixin dùng chung.

### 3.4.3. Quan hệ dữ liệu và toàn vẹn tham chiếu

Quan hệ dữ liệu được thiết kế theo hướng:

1. Quan hệ 1-1 giữa `users` và `user_profiles`.
2. Quan hệ 1-n giữa `users` với `user_goals`, `food_logs`, `weight_logs`, `meal_plans`.
3. Quan hệ 1-n giữa `meal_plans` và `meal_plan_items`.
4. Quan hệ 1-n giữa `foods` và `food_servings`.
5. Quan hệ n-n gián tiếp giữa `users` và `recipes` qua `recipe_favorites`.

Một số quyết định tham chiếu đáng chú ý:

1. `food_logs.food_id` để `NULL` khi bản ghi thực phẩm bị xóa (`ON DELETE SET NULL`), trong khi vẫn giữ snapshot tên món và dinh dưỡng tại thời điểm log.
2. `portion_presets` cho phép gắn với `food` hoặc `recipe` bằng ràng buộc XOR (chỉ một trong hai khóa ngoại được phép tồn tại).
3. Các bảng con trọng yếu (`food_logs`, `weight_logs`, `meal_plans`, `meal_plan_items`) dùng `ON DELETE CASCADE` theo user hoặc plan để đảm bảo dọn dữ liệu nhất quán.

Hình 3.10. Sơ đồ quan hệ dữ liệu theo cụm nghiệp vụ

```mermaid
flowchart LR
	subgraph USER_DOMAIN[User Domain]
		U[users]
		UP[user_profiles]
		UG[user_goals]
		WL[weight_logs]
		FL[food_logs]
		MP[meal_plans]
		MPI[meal_plan_items]
	end

	subgraph NUTRITION_DOMAIN[Nutrition Domain]
		F[foods]
		FS[food_servings]
		R[recipes]
		RI[recipe_ingredients]
		PP[portion_presets]
		RF[recipe_favorites]
	end

	U --> UP
	U --> UG
	U --> WL
	U --> FL
	U --> MP
	MP --> MPI

	F --> FS
	F --> PP
	R --> PP
	R --> RI
	F --> RI
	U --> RF
	R --> RF
	F -. optional FK .-> FL
	F --> MPI
```

### 3.4.4. Ràng buộc, chỉ mục và các quyết định thiết kế dữ liệu

Thiết kế dữ liệu áp dụng nhiều ràng buộc miền giá trị (check constraints) để ngăn dữ liệu sai ngay tại tầng DB, ví dụ:

1. `meal_type` chỉ nhận một trong các giá trị: breakfast, lunch, dinner, snack.
2. Các trường khối lượng/năng lượng bắt buộc dương như `serving_size_g`, `calories`, `weight_kg`.
3. `user_goals.goal_type` giới hạn theo tập mục tiêu chuẩn.

Bảng 3.4. Chỉ mục và ràng buộc quan trọng

| Bảng | Thành phần | Mục tiêu |
|---|---|---|
| `users` | Unique `email`, index `is_active` | Đảm bảo định danh đăng nhập và lọc tài khoản nhanh |
| `user_goals` | Partial unique index cho `user_id` khi `is_active=true` và chưa soft-delete | Mỗi user chỉ có một mục tiêu active tại một thời điểm |
| `food_logs` | Index tổng hợp `user_id + meal_date`, `user_id + meal_type + meal_date` | Tối ưu truy vấn nhật ký theo ngày/bữa |
| `weight_logs` | Unique index `user_id + measured_date` | Mỗi user chỉ có một bản ghi cân nặng mỗi ngày |
| `recipes` | Index theo `category + is_verified` | Tăng tốc lọc công thức theo danh mục và trạng thái xác thực |
| `portion_presets` | Check XOR `food_id`/`recipe_id`, unique theo item-size | Tránh preset trùng và tránh gán đồng thời food + recipe |

Về quản trị thay đổi schema, hệ thống sử dụng Alembic để quản lý migration theo phiên bản. Cách làm này giúp các môi trường phát triển/kiểm thử/triển khai đồng bộ cấu trúc dữ liệu và giảm rủi ro lệch schema khi nâng cấp.

## 3.5. Thiết kế API contract

Mục này mô tả API contract theo đúng triển khai hiện tại của hệ thống NutriAI, bao gồm backend API, AI services API, cơ chế xác thực JWT, chuẩn lỗi và quy ước trao đổi nội bộ giữa các service.

### 3.5.1. Nguyên tắc thiết kế API

Các nguyên tắc đang được áp dụng trong project:

1. Tách miền API theo vai trò service:
	 - Backend API (nghiệp vụ lõi): ưu tiên prefix chuẩn `/api/v1`.
	 - AI Services API (vision/chat/insights): dùng route trực tiếp (`/vision/*`, `/chat/*`, `/analytics/*`).
2. Giao tiếp theo REST và JSON, dùng HTTP status code chuẩn.
3. Duy trì backward compatibility ở backend bằng các route legacy (ẩn khỏi schema OpenAPI) trong giai đoạn chuyển đổi.
4. Chuẩn hóa lỗi giữa backend và AI services theo cùng một format JSON để frontend xử lý nhất quán.

Bảng 3.5. Nhóm API theo chức năng

| Nhóm chức năng | Service | Endpoint tiêu biểu |
|---|---|---|
| Authentication | Backend | `POST /api/v1/auth/register`, `POST /api/v1/auth/login`, `POST /api/v1/auth/refresh`, `GET /api/v1/auth/me` |
| User & Goals | Backend | `GET /api/v1/users/me`, `POST /api/v1/users/me/goals`, `GET /api/v1/users/me/goals/active` |
| Food log & Weight | Backend | `POST /api/v1/food-logs/`, `GET /api/v1/food-logs/summary`, `POST /api/v1/food-logs/weight` |
| Meal plan | Backend | `POST /api/v1/meal-plans/generate`, `GET /api/v1/meal-plans/{plan_id}/analysis`, `POST /api/v1/meal-plans/{plan_id}/regenerate-day` |
| Admin | Backend | `GET /api/v1/admin/users`, `PATCH /api/v1/admin/users/{user_id}/status`, `GET /api/v1/admin/stats` |
| Vision AI | AI Services | `POST /vision/analyze`, `POST /vision/calculate-nutrition`, `POST /vision/log-meal` |
| Chatbot AI | AI Services | `POST /chat/ask`, `POST /chat/function-calling`, `POST /chat/with-vision` |
| AI Insights | AI Services | `POST /analytics/weekly-insights`, `POST /analytics/goal-insights`, `POST /analytics/nutrition-trend-insights` |

### 3.5.2. REST / JSON schema

API sử dụng JSON làm định dạng trao đổi chính. Một số endpoint đặc thù (như `vision/analyze`) dùng `multipart/form-data` để upload ảnh, nhưng response vẫn chuẩn JSON.

Hình 3.11. Sơ đồ request/response tổng quát

```mermaid
sequenceDiagram
		actor User as Người dùng
		participant FE as Frontend
		participant API as Backend hoặc AI API

		User->>FE: Thao tác nghiệp vụ
		FE->>API: HTTP request (JSON hoặc multipart)
		API-->>FE: HTTP response (JSON)
		FE-->>User: Cập nhật giao diện
```

Bảng 3.6. Request/response mẫu theo API contract (rút gọn)

| API | Method + Path | Request (field chính) | Response (field chính) |
|---|---|---|---|
| Đăng nhập | `POST /api/v1/auth/login` | `email`, `password` | `access_token`, `refresh_token`, `token_type`, `expires_in` |
| Ghi nhận bữa ăn | `POST /api/v1/food-logs/` | `item_id`, `item_type`, `meal_type`, `meal_date`, `quantity` | `log_id`, `food_name`, `calories`, `protein_g`, `carbs_g`, `fat_g` |
| Vision analyze | `POST /vision/analyze` | `multipart/form-data`: `image`, `user_hint` (optional) | `is_food`, `food_name`, `confidence`, `database_match`, `portion_presets`, `from_cache` |
| Chat ask | `POST /chat/ask` | `question`, `session_id` (optional), `user_context` (optional) | `answer`, `session_id`, `sources`, `processing_time_ms`, `retrieved_docs` |

### 3.5.3. JWT auth flow

Backend sử dụng JWT access token + refresh token:

1. Đăng nhập qua `POST /api/v1/auth/login` để nhận cặp token.
2. Frontend gắn `Authorization: Bearer <access_token>` cho request cần xác thực.
3. Khi access token hết hạn (401), frontend gọi `POST /auth/refresh` để lấy access token mới và retry request một lần.
4. Nếu refresh thất bại, frontend xóa phiên đăng nhập và chuyển về trang login.

Hình 3.12. Sơ đồ vòng đời xác thực JWT

```mermaid
sequenceDiagram
		actor U as User
		participant FE as Frontend
		participant BE as Backend Auth

		U->>FE: Đăng nhập
		FE->>BE: POST /api/v1/auth/login
		BE-->>FE: access_token + refresh_token

		FE->>BE: API nghiệp vụ + Bearer access_token
		BE-->>FE: 200 OK

		FE->>BE: API nghiệp vụ (token hết hạn)
		BE-->>FE: 401 Unauthorized
		FE->>BE: POST /auth/refresh (refresh_token)
		BE-->>FE: access_token mới
		FE->>BE: Retry request ban đầu (1 lần)
		BE-->>FE: Response mới
```

### 3.5.4. Quy ước vận hành tối thiểu của API contract

Để bảo đảm tính ổn định khi tích hợp frontend, backend và AI services, hệ thống áp dụng một tập quy ước vận hành tối thiểu ở mức API contract. Cách trình bày rút gọn này giữ đủ thông tin kỹ thuật cần thiết mà không làm phần thiết kế API trở nên quá tải.

Bảng 3.7. Quy ước vận hành tối thiểu

| Nhóm quy ước | Nội dung áp dụng trong hệ thống |
|---|---|
| Chuẩn lỗi phản hồi | Backend và AI services trả lỗi theo cấu trúc thống nhất: `detail` + `error.code` + `error.path` (+ `error.details` khi cần). |
| Status code cốt lõi | Dùng nhất quán các mã: 200, 201, 204, 400, 401, 403, 404, 409, 422, 429, 500, 503. |
| Retry phía client | Frontend chỉ retry một lần khi gặp 401 sau khi gọi refresh token thành công, tránh vòng lặp request. |
| Retry phía AI | Vision AI có cơ chế retry nội bộ khi kết quả model lỗi định dạng JSON và có fallback model khi cần. |
| Quy ước giữa service | AI services gọi backend qua HTTP nội bộ (`BACKEND_API_URL`), chuẩn hóa đường dẫn về `/api/v1` cho các lời gọi nghiệp vụ. |
| Nguyên tắc dữ liệu | Dữ liệu giao dịch chuẩn thuộc backend/PostgreSQL; AI services đảm nhiệm xử lý AI và điều phối theo ngữ cảnh. |

Với cách tổ chức này, phần API contract vẫn giữ được tính học thuật, đồng thời phản ánh đúng đặc điểm vận hành thực tế của NutriAI trong môi trường đa service.

## 3.6. Thiết kế giao diện web app (màn hình trọng tâm)

Do mục tiêu của chương là nhấn mạnh giá trị sản phẩm và khả năng vận hành thực tế, phần giao diện được trình bày theo nhóm màn hình cốt lõi thay vì liệt kê toàn bộ trang. Cách tiếp cận này giúp báo cáo tập trung vào các điểm nổi bật của NutriAI: theo dõi dinh dưỡng, hỗ trợ AI và quản trị hệ thống.

### 3.6.1. Dashboard tổng quan dinh dưỡng

Hình 3.13. Dashboard theo dõi calories, macro và cân nặng

Điểm nổi bật:

1. Tổng hợp nhanh chỉ số calories và macro theo ngày.
2. Hiển thị tiến trình cân nặng và xu hướng gần nhất.
3. Tạo điểm vào nhanh cho các nghiệp vụ chính (ghi bữa ăn, xem analytics).

### 3.6.2. Giao diện Vision AI nhận diện món ăn

Hình 3.14. Luồng upload ảnh và kết quả nhận diện món ăn

Điểm nổi bật:

1. Hỗ trợ nhập liệu bữa ăn bằng ảnh thay cho nhập tay hoàn toàn.
2. Trả về tên món, độ tin cậy và gợi ý khẩu phần.
3. Liên kết trực tiếp với luồng ghi nhận nhật ký bữa ăn.

### 3.6.3. Giao diện chatbot dinh dưỡng

Hình 3.15. Chatbot tư vấn dinh dưỡng theo ngữ cảnh người dùng

Điểm nổi bật:

1. Hỏi đáp tự nhiên theo mục tiêu cá nhân.
2. Tích hợp tri thức RAG để tăng chất lượng phản hồi.
3. Bổ trợ quyết định ăn uống hằng ngày theo ngữ cảnh thực tế.

### 3.6.4. Giao diện meal plan tự động

Hình 3.16. Tạo và theo dõi meal plan theo ngày

Điểm nổi bật:

1. Sinh kế hoạch ăn uống theo mục tiêu dinh dưỡng.
2. Theo dõi chi tiết từng bữa trong ngày.
3. Hỗ trợ phân tích nhanh mức độ phù hợp của kế hoạch.

### 3.6.5. Giao diện analytics và xu hướng

Hình 3.17. Biểu đồ xu hướng dinh dưỡng và tiến trình mục tiêu

Điểm nổi bật:

1. Trực quan hóa xu hướng calories, macro và cân nặng theo thời gian.
2. Giúp người dùng nhận biết mức độ bám mục tiêu.
3. Là cơ sở dữ liệu trực quan cho các insight AI.

### 3.6.6. Giao diện quản trị người dùng (Admin)

Hình 3.18. Trang quản trị tài khoản người dùng

Điểm nổi bật:

1. Quản lý trạng thái tài khoản và phân quyền admin.
2. Theo dõi thống kê người dùng phục vụ vận hành hệ thống.
3. Tách biệt rõ giao diện quản trị với giao diện người dùng thường.

### 3.6.7. Tổng kết giá trị giao diện

Tập màn hình trên thể hiện ba giá trị chính của NutriAI:

1. Theo dõi dinh dưỡng có hệ thống và dễ sử dụng.
2. Tăng trải nghiệm bằng các tính năng AI áp dụng trực tiếp vào tác vụ hằng ngày.
3. Bảo đảm khả năng vận hành thực tế thông qua lớp quản trị riêng.

## 3.7. Kết luận và hướng phát triển

### 3.7.1. Kết luận

Sau quá trình thực hiện thực tập tốt nghiệp, đề tài NutriAI đã hoàn thành phần lớn mục tiêu ban đầu là xây dựng một hệ thống quản lý dinh dưỡng thông minh cho phép người dùng theo dõi bữa ăn, cân nặng, meal plan và sử dụng các tính năng AI như chatbot tư vấn, Vision AI nhận diện món ăn. So với mục tiêu đề ra, sản phẩm hiện tại đã có đầy đủ các khối chức năng cốt lõi và có thể vận hành theo một luồng nghiệp vụ khá hoàn chỉnh.

So với các ứng dụng quản lý dinh dưỡng tương tự, điểm nổi bật của NutriAI là kết hợp dữ liệu dinh dưỡng truyền thống với lớp AI hỗ trợ ngữ cảnh. Hệ thống không chỉ ghi nhận và thống kê dữ liệu, mà còn hỗ trợ nhập liệu từ ảnh và tư vấn theo tri thức, qua đó giảm thao tác thủ công cho người dùng.

Trong quá trình thực hiện, nhóm đã hoàn thành các nội dung chính sau:

1. Phân tích phạm vi nghiệp vụ và xác định rõ nhóm chức năng chính.
2. Thiết kế kiến trúc đa service với frontend, backend, AI services và các lớp dữ liệu hỗ trợ.
3. Xây dựng các luồng cốt lõi như xác thực, ghi nhận bữa ăn, theo dõi cân nặng, meal plan và dashboard.
4. Triển khai các thành phần AI quan trọng gồm Vision AI và chatbot RAG.
5. Thiết kế API contract và cơ sở dữ liệu theo hướng có thể mở rộng.

Bên cạnh đó, vẫn còn một số nội dung chưa hoàn thiện. Một số tính năng AI nâng cao mới dừng ở mức nền tảng, mức độ cá nhân hóa còn có thể cải thiện thêm, và phần kiểm thử tự động, tối ưu hiệu năng, trải nghiệm đa nền tảng vẫn còn dư địa phát triển.

Từ quá trình triển khai, nhóm rút ra rằng việc tách rõ trách nhiệm giữa backend và AI services giúp hệ thống dễ kiểm soát hơn, còn thiết kế dữ liệu và API contract cần được xác định sớm để tránh sửa đổi dây chuyền. Đồng thời, các tính năng AI chỉ thực sự có giá trị khi gắn chặt với dữ liệu và nghiệp vụ thực tế.

### 3.7.2. Hướng phát triển

Trên cơ sở những nội dung chưa hoàn thiện và các điểm còn có thể tối ưu, NutriAI có thể tiếp tục phát triển theo hai hướng chính: hoàn thiện chức năng hiện có và mở rộng sang các năng lực mới.

Trước hết, để hoàn thiện các chức năng đã xây dựng, cần ưu tiên:

1. Hoàn thiện giao diện cho các tính năng AI nâng cao và các thao tác tự động hóa liên quan đến meal plan, nhật ký dinh dưỡng.
2. Tăng cường cá nhân hóa theo lịch sử sử dụng và mục tiêu sức khỏe của từng người dùng.
3. Bổ sung kiểm thử tự động cho backend, AI services và các luồng tích hợp.
4. Tối ưu trải nghiệm trên thiết bị di động.
5. Hoàn thiện tài liệu vận hành và hướng dẫn sử dụng.

Sau khi các chức năng nền ổn định, hệ thống có thể mở rộng theo các hướng sau:

1. Đề xuất dinh dưỡng cá nhân hóa sâu hơn dựa trên hành vi và dữ liệu thời gian thực.
2. Mở rộng phân tích ảnh món ăn cho các tình huống phức tạp hơn.
3. Phát triển dashboard và cảnh báo thông minh.
4. Nâng cấp chatbot thành trợ lý dinh dưỡng chủ động hơn.
5. Tích hợp thêm dữ liệu sức khỏe như vận động, giấc ngủ hoặc thiết bị đeo.

Nhìn chung, NutriAI đã đáp ứng được mục tiêu cốt lõi của đề tài và có nền tảng đủ rõ để tiếp tục hoàn thiện trong các giai đoạn sau.

