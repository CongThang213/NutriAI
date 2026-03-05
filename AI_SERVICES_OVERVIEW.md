# 🤖 NutriAI AI Services - Tổng Quan & Hướng Dẫn

## 📋 Mục Lục
1. [Tổng Quan](#tổng-quan)
2. [Kiến Trúc](#kiến-trúc)
3. [Modules & Endpoints](#modules--endpoints)
4. [Trạng Thái Hiện Tại](#trạng-thái-hiện-tại)
5. [Hướng Dẫn Test](#hướng-dẫn-test)
6. [Issues & Fixes](#issues--fixes)
7. [Troubleshooting](#troubleshooting)

---

## Tổng Quan

**NutriAI AI Services** là microservice chuyên biệt xử lý các tác vụ AI/ML:
- 🔍 **Vision AI**: Nhận diện món ăn từ hình ảnh (Gemini Vision)
- 💬 **RAG Chatbot**: Tư vấn dinh dưỡng thông minh (Qdrant + Gemini)
- 🔎 **Fuzzy Search**: Tìm kiếm thông minh với tiếng Việt
- 🧮 **Nutrition Calculator**: Tính toán dinh dưỡng real-time

**Địa chỉ**: http://localhost:8001
**Swagger UI**: http://localhost:8001/docs

---

## Kiến Trúc

```
┌────────────────────────────────────────────────────────┐
│           AI Services (Port 8001)                      │
│                                                        │
│  ┌─────────────────────────────────────────────────┐  │
│  │          FastAPI Application                    │  │
│  │                                                 │  │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────────┐ │  │
│  │  │ Vision   │  │ Chat     │  │  Nutrition   │ │  │
│  │  │ Module   │  │ Module   │  │  Module      │ │  │
│  │  └────┬─────┘  └────┬─────┘  └──────┬───────┘ │  │
│  └───────┼─────────────┼────────────────┼─────────┘  │
└──────────┼─────────────┼────────────────┼────────────┘
           │             │                │
           │             │                │
     ┌─────▼────┐  ┌────▼─────┐   ┌─────▼──────┐
     │ Gemini   │  │ Qdrant   │   │ PostgreSQL │
     │ Vision   │  │ Vector   │   │ (via       │
     │ API      │  │ Database │   │  Backend)  │
     └──────────┘  └──────────┘   └────────────┘
```

### Tech Stack

- **Framework**: FastAPI 0.104+
- **AI Provider**: Google Gemini API
- **Vector DB**: Qdrant (for RAG)
- **Language**: Python 3.11+
- **Container**: Docker

---

## Modules & Endpoints

### 📊 Summary

| Module | Endpoints | Status |
|--------|-----------|--------|
| Vision | 2 | ⚠️ Quota exceeded |
| Chat (RAG) | 3 | ⚠️ Collection empty |
| Nutrition | 4 | ⚠️ Schema issues |
| System | 2 | ✅ Working |
| **TOTAL** | **11** | **Partial** |

---

### 1. 🔍 Vision Module

**Mục đích**: Nhận diện món ăn từ hình ảnh

#### Endpoints:

**1.1 POST `/vision/analyze`**
```json
Request:
{
  "image": "base64_encoded_image_string",
  "language": "vi"
}

Response:
{
  "food_name": "Phở bò",
  "confidence": 0.95,
  "nutrition": {
    "calories": 350,
    "protein_g": 18.5,
    "carbs_g": 45.2,
    "fat_g": 8.3
  },
  "alternatives": ["Phở gà", "Bún bò Huế"]
}
```

**1.2 GET `/vision/health`**
```json
Response:
{
  "status": "healthy",
  "gemini_api": "configured"
}
```

**Trạng thái**: ⚠️ **Gemini API quota exceeded** (429 error)

---

### 2. 💬 Chat Module (RAG)

**Mục đích**: Chatbot tư vấn dinh dưỡng dựa trên knowledge base

#### Endpoints:

**2.1 POST `/chat/ask`**
```json
Request:
{
  "question": "Món ăn nào giàu protein và ít calo?",
  "max_results": 5
}

Response:
{
  "answer": "Các món ăn giàu protein và ít calo bao gồm: Ức gà luộc (165 kcal, 31g protein), Cá hồi nướng (206 kcal, 22g protein)...",
  "sources": [
    {
      "food_name": "Ức gà luộc",
      "calories": 165,
      "protein_g": 31
    }
  ],
  "confidence": 0.87
}
```

**2.2 GET `/chat/health`**
```json
Response:
{
  "status": "healthy",
  "qdrant": "connected"
}
```

**2.3 GET `/chat/collection/info`**
```json
Response:
{
  "collection_name": "nutrition_knowledge",
  "points_count": 0,
  "vectors_size": 768,
  "status": "empty"
}
```

**Trạng thái**: 
- ⚠️ **Gemini API quota exceeded** (can't generate answers)
- ⚠️ **Qdrant collection empty** (0 vectors - needs seeding)

---

### 3. 🧮 Nutrition Module

**Mục đích**: Tìm kiếm món ăn và tính toán dinh dưỡng

#### Endpoints:

**3.1 POST `/nutrition/search`**
```json
Request:
{
  "food_name": "cơm trắng",
  "limit": 5
}

Response:
{
  "results": [
    {
      "food_id": "...",
      "name_vi": "Cơm trắng",
      "name_en": "White rice",
      "calories_per_100g": 130,
      "similarity_score": 0.98
    }
  ],
  "total": 5
}
```

**Lưu ý**: Schema trong test bị sai - đã dùng `query` thay vì `food_name`

---

**3.2 POST `/nutrition/calculate-nutrition`**
```json
Request:
{
  "food_name": "Cơm trắng",
  "serving_size_g": 200,
  "quantity": 1.5
}

Response:
{
  "food_name": "Cơm trắng",
  "total_weight_g": 300,
  "calories": 390,
  "protein_g": 8.1,
  "carbs_g": 84.6,
  "fat_g": 0.9
}
```

---

**3.3 GET `/nutrition/health`**
```json
Response:
{
  "status": "healthy",
  "database": "connected"
}
```

---

**3.4 GET `/nutrition/stats`**
```json
Response:
{
  "total_foods": 641,
  "total_categories": 31,
  "status": "operational"
}
```

**Trạng thái**: ⚠️ **Schema validation issues** (needs correction)

---

### 4. 🏥 System Module

**4.1 GET `/`**
```json
Response:
{
  "service": "NutriAI AI Service",
  "version": "1.0.0",
  "status": "operational",
  "modules": ["vision", "nutrition", "chatbot"],
  "documentation": "/docs"
}
```

**4.2 GET `/health`**
```json
Response:
{
  "status": "healthy",
  "checks": {
    "gemini_api": "configured",
    "environment": "development"
  }
}
```

**Trạng thái**: ✅ **Fully operational**

---

## Trạng Thái Hiện Tại

### ✅ Working
- FastAPI server running on port 8001
- Swagger UI accessible
- Health checks responding
- Database connection (641 foods)
- Infrastructure (logging, CORS, middleware)

### ⚠️ Issues
1. **Gemini API Quota Exceeded** (Critical)
   - Vision AI không hoạt động
   - RAG Chatbot không generate được câu trả lời
   
2. **Qdrant Collection Empty** (Warning)
   - RAG chatbot thiếu knowledge base
   - Cần seed 641 foods vào vector database

3. **Schema Documentation** (Minor)
   - Một số endpoint thiếu ví dụ rõ ràng
   - Cần cập nhật docs

---

## Hướng Dẫn Test

### Cách 1: Swagger UI (Khuyến nghị)

1. **Mở Swagger UI**
```bash
# Trên trình duyệt
http://localhost:8001/docs
```

2. **Test từng endpoint**
   - Click endpoint → "Try it out"
   - Nhập JSON data
   - Click "Execute"
   - Xem response

---

### Cách 2: curl

**Test Vision Health**:
```bash
curl http://localhost:8001/vision/health
```

**Test Nutrition Search**:
```bash
curl -X POST http://localhost:8001/nutrition/search \
  -H "Content-Type: application/json" \
  -d '{"food_name": "cơm trắng", "limit": 5}'
```

**Test Nutrition Stats**:
```bash
curl http://localhost:8001/nutrition/stats
```

---

### Cách 3: Python Script

```python
import requests

BASE_URL = "http://localhost:8001"

# Test health
health = requests.get(f"{BASE_URL}/health")
print(f"Health: {health.json()}")

# Test nutrition search
search = requests.post(
    f"{BASE_URL}/nutrition/search",
    json={"food_name": "cơm trắng", "limit": 5}
)
print(f"Search results: {search.json()}")

# Test nutrition stats
stats = requests.get(f"{BASE_URL}/nutrition/stats")
print(f"Database stats: {stats.json()}")
```

---

## Issues & Fixes

### ❌ Issue 1: Gemini API Quota Exceeded

**Triệu chứng**:
```json
{
  "error": "429 You exceeded your current quota, please check your plan and billing details"
}
```

**Nguyên nhân**: API key hết quota hoặc không valid

**Cách fix**:

**Option 1: Lấy API key mới**
1. Truy cập: https://makersuite.google.com/app/apikey
2. Create new API key
3. Copy key

**Option 2: Cập nhật key vào project**
```bash
# Edit .env file
nano ai_services/.env

# Thêm/sửa dòng:
GEMINI_API_KEY=your-new-api-key-here

# Restart service
docker compose restart ai_services
```

**Option 3: Sử dụng key khác từ Google Cloud**
```bash
# If using Google Cloud project
gcloud auth application-default print-access-token
```

---

### ⚠️ Issue 2: Qdrant Collection Empty

**Triệu chứng**:
```json
{
  "collection_name": "nutrition_knowledge",
  "points_count": 0
}
```

**Nguyên nhân**: Chưa seed data vào vector database

**Cách fix**:

**Bước 1: Check Qdrant đang chạy**
```bash
docker ps | grep qdrant
curl http://localhost:6333/collections
```

**Bước 2: Seed data**

**Option A: Nếu có script sẵn**
```bash
# Check script
ls ai_services/scripts/seed_qdrant.py

# Run seed script
docker exec -it nutriai-ai-services python scripts/seed_qdrant.py
```

**Option B: Viết script seed thủ công**
```python
# seed_qdrant_manual.py
from qdrant_client import QdrantClient
import requests

# Connect to Qdrant
client = QdrantClient(host="localhost", port=6333)

# Get foods from backend
foods_response = requests.get("http://localhost:8000/foods?limit=641")
foods = foods_response.json()['foods']

# Create collection if not exists
client.recreate_collection(
    collection_name="nutrition_knowledge",
    vectors_config={"size": 768, "distance": "Cosine"}
)

# Insert vectors (requires embedding model)
# TODO: Implement embedding logic
```

**Bước 3: Verify**
```bash
curl http://localhost:8001/chat/collection/info
# Should show: "points_count": 641
```

---

### ⚠️ Issue 3: Nutrition Search Schema Mismatch

**Triệu chứng**:
```json
{
  "detail": [
    {
      "type": "missing",
      "loc": ["body", "food_name"],
      "msg": "Field required"
    }
  ]
}
```

**Nguyên nhân**: Test dùng sai parameter name

**Cách fix**:

**Đúng**:
```json
{
  "food_name": "cơm trắng",
  "limit": 5
}
```

**Sai**:
```json
{
  "query": "cơm trắng",  // ❌ Wrong parameter
  "limit": 5
}
```

---

## Troubleshooting

### ❌ AI Services không start

**Check logs**:
```bash
docker logs nutriai-ai-services -f
```

**Common issues**:
- Port 8001 already in use
- `.env` file missing
- Python dependencies not installed

**Fix**:
```bash
# Rebuild container
docker compose down
docker compose build ai_services
docker compose up -d
```

---

### ❌ Cannot connect to Qdrant

**Check Qdrant container**:
```bash
docker ps | grep qdrant

# If not running
docker compose up -d qdrant
```

**Test connection**:
```bash
curl http://localhost:6333/
```

---

### ❌ Vision API returns 500

**Possible causes**:
1. Gemini API key invalid
2. Image format not supported
3. Image too large (>10MB)

**Debug**:
```bash
# Check logs
docker logs nutriai-ai-services | grep vision

# Test with sample image
curl -X POST http://localhost:8001/vision/analyze \
  -H "Content-Type: application/json" \
  -d @sample_image.json
```

---

## File Structure

```
ai_services/
├── app/
│   ├── main.py              # FastAPI app
│   ├── config.py            # Configuration
│   │
│   ├── routes/
│   │   ├── vision.py        # Vision endpoints
│   │   ├── chat.py          # RAG chatbot
│   │   └── nutrition.py     # Nutrition search
│   │
│   ├── services/
│   │   ├── gemini_service.py    # Gemini API
│   │   ├── qdrant_service.py    # Vector DB
│   │   └── nutrition_service.py # Calculations
│   │
│   └── prompts/
│       └── *.txt            # Prompt templates
│
├── scripts/
│   └── seed_qdrant.py       # (Optional) Seed script
│
├── requirements.txt         # Dependencies
├── Dockerfile
└── .env                     # API keys
```

---

## Environment Variables

```env
# .env file for ai_services/

# Gemini API
GEMINI_API_KEY=your-api-key-here
GEMINI_MODEL=gemini-1.5-flash

# Qdrant
QDRANT_HOST=qdrant
QDRANT_PORT=6333
QDRANT_COLLECTION=nutrition_knowledge

# Backend connection
BACKEND_URL=http://backend:8000

# Logging
LOG_LEVEL=INFO
```

---

## API Performance

| Endpoint | Avg Response Time | Notes |
|----------|-------------------|-------|
| `/health` | <50ms | Health checks |
| `/nutrition/search` | <200ms | Fuzzy search |
| `/nutrition/calculate` | <100ms | Math operations |
| `/vision/analyze` | 2-5s | Gemini API call |
| `/chat/ask` | 3-8s | Embedding + Gemini |

---

## Next Steps

### Priority 1 (Critical)
- [ ] Fix Gemini API quota
  - Get new API key
  - Update `.env`
  - Test Vision + Chat modules

### Priority 2 (Important)
- [ ] Seed Qdrant collection
  - Write/run seed script
  - Verify 641 foods embedded
  - Test RAG chatbot

- [ ] Fix schema documentation
  - Update Swagger examples
  - Add request/response samples
  - Test all endpoints

### Priority 3 (Nice to have)
- [ ] Add rate limiting
- [ ] Implement caching (Redis)
- [ ] Add metrics/monitoring
- [ ] Create health dashboard
- [ ] Add integration tests

---

## Testing Checklist

Test các module AI:

- [ ] System Health
  - [ ] GET `/health` returns 200
  - [ ] GET `/` returns service info

- [ ] Vision Module
  - [ ] GET `/vision/health` returns healthy
  - [ ] POST `/vision/analyze` (with valid image)
  - [ ] Error handling for invalid images

- [ ] Chat Module (requires Gemini + Qdrant)
  - [ ] GET `/chat/health` returns healthy
  - [ ] GET `/chat/collection/info` shows >0 points
  - [ ] POST `/chat/ask` returns relevant answer
  - [ ] Sources are accurate

- [ ] Nutrition Module
  - [ ] GET `/nutrition/health` returns healthy
  - [ ] GET `/nutrition/stats` shows 641 foods
  - [ ] POST `/nutrition/search` finds foods
  - [ ] POST `/nutrition/calculate-nutrition` computes correctly

---

## Resources

- **Swagger UI**: http://localhost:8001/docs
- **OpenAPI Spec**: http://localhost:8001/openapi.json
- **Qdrant Dashboard**: http://localhost:6333/dashboard
- **Gemini API Docs**: https://ai.google.dev/docs
- **Qdrant Docs**: https://qdrant.tech/documentation/

---

## Support

**Logs**:
```bash
# AI Services logs
docker logs nutriai-ai-services -f

# Qdrant logs
docker logs qdrant -f
```

**Restart services**:
```bash
# Restart AI services only
docker compose restart ai_services

# Restart all AI-related services
docker compose restart ai_services qdrant
```

---

**📊 Trạng thái**: ⚠️ **Partial** - Infrastructure OK, needs Gemini key + Qdrant seeding

**Last Updated**: February 28, 2026
