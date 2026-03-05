# 🔧 AI Services - Báo Cáo Chi Tiết Issues & Fixes

## 📊 Tổng Quan Test Results

**Date**: 2026-02-28  
**Tested**: 6 modules trong `ai_services/app/services/`

| Module | Status | Issues Found |
|--------|--------|--------------|
| 1. Vision Service | ⚠️ Partial | Schema documentation mismatch |
| 2. Nutrition Service | ❌ Broken | Search returns 0 results |
| 3. Fuzzy Matcher | ❌ Broken | No matches for Vietnamese food |
| 4. Embedding Service | ⚠️ Blocked | Gemini API quota exceeded |
| 5. Retrieval Service | ⚠️ Empty | Qdrant has 0 vectors |
| 6. Chat Service | ⚠️ Blocked | Gemini API quota exceeded |

---

## 🐛 Issue #1: Nutrition Search Returns 0 Results

### Vấn đề
```bash
POST /nutrition/search
Request: {"food_name": "cơm trắng", "limit": 3}
Response: {"results": []}  # ← Empty!
```

**Test queries đều fail**:
- `"pho bo"` → No match
- `"banh mi"` → No match  
- `"com tam"` → No match

### Root Cause

**1. Schema mismatch in test**:
```python
# Test script gửi sai parameter
{"food_name": "cơm trắng", "limit": 3}  # ❌ "limit" is not in schema!

# Actual schema expects:
class NutritionSearchRequest(BaseModel):
    food_name: str
    return_top_k: bool = False    # ← Thiếu parameter này!
    threshold: int = 80
```

**2. Fuzzy matcher có issue**:
- Database có 641 foods
- Nhưng không match được "cơm trắng", "pho bo"
- Có thể do:
  - Vietnamese diacritics không được xử lý đúng
  - Food names trong DB không match với query
  - Threshold (80) quá cao

### Fix

**Fix 1: Update test script với đúng schema**
```python
# Đúng:
{
    "food_name": "cơm trắng",
    "return_top_k": True,  # ← Add this
    "threshold": 70        # ← Lower threshold
}

# Hoặc thêm "limit" vào schema nếu cần:
class NutritionSearchRequest(BaseModel):
    food_name: str
    limit: int = 3  # ← Add this field
    threshold: int = 70
```

**Fix 2: Debug fuzzy matcher**

Kiểm tra xem food names trong database:
```bash
# Check actual food names
docker exec -it nutriai-backend psql -U nutriaiuser -d nutriai -c \
  "SELECT name_vi, name_en FROM foods WHERE name_vi ILIKE '%cơm%' LIMIT 5;"
```

**Fix 3: Lower threshold**
```python
# In nutrition_service.py, change default threshold
threshold: int = Field(
    70,  # ← Was 80, now 70 (more permissive)
    ge=0,
    le=100
)
```

**Fix 4: Test fuzzy matcher directly**

Create test script:
```python
# test_fuzzy_matcher.py
from ai_services.app.services.fuzzy_matcher import vietnamese_matcher

test_queries = [
    "cơm trắng",
    "com trang",  # No diacritics
    "pho bo",
    "Phở bò"
]

candidates = [
    "Cơm trắng",
    "Cơm trắng nấu",
    "Phở bò Hà Nội",
    "Bánh mì"
]

for query in test_queries:
    match = vietnamese_matcher.find_best_match(
        query=query,
        candidates=[(c, c) for c in candidates],
        threshold=70
    )
    print(f"{query} → {match}")
```

---

## 🐛 Issue #2: Nutrition Calculate - Wrong Schema

### Vấn đề
```bash
POST /nutrition/calculate-nutrition
Request: {
    "food_name": "Cơm trắng",      # ❌ Wrong field
    "serving_size_g": 200,         # ❌ Wrong field
    "quantity": 1                  # ❌ Wrong field
}

Error: Field 'food_id' required
       Field 'portion_grams' required
```

### Root Cause

**Schema mismatch**:
```python
# Test expects:
{
    "food_name": str,
    "serving_size_g": float,
    "quantity": float
}

# Actual schema:
class CalculateNutritionRequest(BaseModel):
    food_id: str              # ← UUID, not name!
    portion_grams: float      # ← Total grams, not per serving
```

### Fix

**Option 1: Update test với đúng schema**
```python
# Đúng:
{
    "food_id": "123e4567-e89b-12d3-a456-426614174000",
    "portion_grams": 200
}
```

**Option 2: Change API để accept food_name** (Recommended)

Sửa schema để flexible hơn:
```python
class CalculateNutritionRequest(BaseModel):
    # Accept either food_id OR food_name
    food_id: Optional[str] = None
    food_name: Optional[str] = None
    portion_grams: float
    
    @model_validator(mode='after')
    def check_food_identifier(self):
        if not self.food_id and not self.food_name:
            raise ValueError("Must provide either food_id or food_name")
        return self
```

Then update route logic:
```python
@router.post("/calculate-nutrition")
async def calculate_nutrition(
    request: CalculateNutritionRequest,
    db: Session = Depends(get_db)
):
    # Find food by ID or name
    if request.food_id:
        food = db.query(Food).filter(Food.id == request.food_id).first()
    else:
        # Use fuzzy search
        result = nutrition_service.search_food(
            db=db,
            food_name=request.food_name,
            return_top_k=False,
            threshold=80
        )
        if not result["matched"]:
            raise HTTPException(404, "Food not found")
        food = result["food"]
    
    # Calculate nutrition...
```

---

## 🐛 Issue #3: Vision Analyze - Schema Documentation Issue

### Vấn đề
```bash
POST /vision/analyze
Request: {"image": "base64_string", "language": "vi"}
Error: Field 'image' required
```

**Nhưng** endpoint expects **file upload**, không phải JSON!

### Root Cause

**Schema mismatch**:
```python
# Test gửi JSON:
{"image": "base64_string"}

# Actual endpoint expects multipart/form-data:
@router.post("/analyze")
async def analyze_food_image(
    image: UploadFile = File(...),    # ← File upload!
    user_hint: Optional[str] = Form(None)
):
```

### Fix

**Option 1: Test với file upload**
```python
# Correct test:
with open("test_food.jpg", "rb") as f:
    files = {"image": f}
    data = {"user_hint": "Phở bò"}
    response = requests.post(
        "http://localhost:8001/vision/analyze",
        files=files,
        data=data
    )
```

**Option 2: Add base64 endpoint** (Recommended for mobile apps)

Create additional endpoint:
```python
class VisionAnalyzeBase64Request(BaseModel):
    image_base64: str = Field(..., description="Base64-encoded image")
    user_hint: Optional[str] = None

@router.post("/analyze-base64")
async def analyze_food_image_base64(request: VisionAnalyzeBase64Request):
    """
    Phân tích ảnh từ base64 string (for mobile apps)
    """
    # Decode base64 → PIL Image
    import base64
    from io import BytesIO
    
    image_data = base64.b64decode(request.image_base64)
    image = Image.open(BytesIO(image_data))
    
    # Process with vision service
    result = await vision_service.analyze_image(image, request.user_hint)
    return result
```

---

## 🐛 Issue #4: Gemini API Quota Exceeded

### Vấn đề
```json
{
  "error": "429 You exceeded your current quota, please check your plan and billing details"
}
```

**Affected modules**:
- Vision Service (can't analyze images)
- Chat Service (can't generate answers)
- Embedding Service (can't create embeddings)

### Fix

**Get new Gemini API key**:

1. Go to https://aistudio.google.com/app/apikey
2. Click "Create API key"
3. Copy new key
4. Update `.env`:
   ```bash
   # ai_services/.env
   GOOGLE_API_KEY=your-new-api-key-here
   ```
5. Restart:
   ```bash
   docker compose restart ai_services
   ```

---

## 🐛 Issue #5: Qdrant Collection Empty (0 vectors)

### Vấn đề
```json
{
  "collection_name": "nutriai_knowledge",
  "points_count": 0  // ← Empty!
}
```

**Impact**: RAG chatbot không có knowledge base để trả lời câu hỏi.

### Fix

**Seed Qdrant với food knowledge**:

**Step 1: Check if seed script exists**
```bash
ls ai_services/scripts/seed_qdrant.py
```

**Step 2: Create seed script if missing**
```python
# ai_services/scripts/seed_qdrant.py
import asyncio
from qdrant_client import QdrantClient
from app.services.embedding_service import EmbeddingService
from app.database import SessionLocal, Food
from app.config import settings

async def seed_qdrant():
    """Seed Qdrant with food knowledge"""
    
    # Initialize services
    client = QdrantClient(url="http://qdrant:6333")
    embedder = EmbeddingService(api_key=settings.GOOGLE_API_KEY)
    
    # Recreate collection
    client.recreate_collection(
        collection_name="nutriai_knowledge",
        vectors_config={"size": 768, "distance": "Cosine"}
    )
    
    # Load all foods
    db = SessionLocal()
    foods = db.query(Food).filter(Food.is_deleted == False).all()
    
    print(f"📦 Seeding {len(foods)} foods...")
    
    # Create embeddings and insert
    points = []
    for i, food in enumerate(foods):
        # Create document text
        doc = f"{food.name_vi} ({food.name_en}). "
        doc += f"Calories: {food.calories_per_100g} kcal/100g. "
        doc += f"Protein: {food.protein_g_per_100g}g, "
        doc += f"Carbs: {food.carbs_g_per_100g}g, "
        doc += f"Fat: {food.fat_g_per_100g}g."
        
        # Embed
        vector = embedder.embed_text(doc, task_type="retrieval_document")
        
        # Create point
        points.append({
            "id": i,
            "vector": vector,
            "payload": {
                "food_id": str(food.id),
                "name_vi": food.name_vi,
                "name_en": food.name_en,
                "text": doc
            }
        })
        
        if (i + 1) % 50 == 0:
            print(f"  Processed {i + 1}/{len(foods)}...")
    
    # Upload to Qdrant
    client.upsert(
        collection_name="nutriai_knowledge",
        points=points
    )
    
    print(f"✅ Seeded {len(points)} vectors to Qdrant")
    db.close()

if __name__ == "__main__":
    asyncio.run(seed_qdrant())
```

**Step 3: Run seed script**
```bash
docker exec -it nutriai-ai-services python scripts/seed_qdrant.py
```

**Step 4: Verify**
```bash
curl http://localhost:8001/chat/collection/info
# Should show: "points_count": 641
```

---

## 📋 Priority Action Plan

### 🔴 Priority 1 (Critical - Fix Now)

1. **Fix Nutrition Search Schema**
   - [ ] Update test script với đúng schema (`return_top_k`, `threshold`)
   - [ ] Lower threshold từ 80 → 70
   - [ ] Test lại với "cơm trắng", "pho bo"

2. **Fix Nutrition Calculate Schema**
   - [ ] Option A: Update test với `food_id` + `portion_grams`
   - [ ] Option B: Modify API để accept `food_name` (flexible)

3. **Fix Vision Test**
   - [ ] Update test với file upload thay vì JSON
   - [ ] Or create `/vision/analyze-base64` endpoint

### 🟡 Priority 2 (Important - Fix Soon)

4. **Get New Gemini API Key**
   - [ ] Visit https://aistudio.google.com/app/apikey
   - [ ] Create new API key
   - [ ] Update `ai_services/.env`
   - [ ] Restart services

5. **Seed Qdrant Collection**
   - [ ] Create/run seed script
   - [ ] Verify 641 vectors loaded
   - [ ] Test RAG chatbot

### 🟢 Priority 3 (Nice to Have)

6. **Add Missing Documentation**
   - [ ] Document correct API schemas in Swagger
   - [ ] Add example requests for each endpoint
   - [ ] Create integration test suite

7. **Debug Fuzzy Matcher**
   - [ ] Check actual food names in database
   - [ ] Test Vietnamese diacritics handling
   - [ ] Add unit tests for fuzzy matching

---

## 🧪 Updated Test Script

Đây là test script với **fixes applied**:

```python
# test_ai_modules_fixed.py

# MODULE 2: Nutrition Search - FIXED
resp = requests.post(
    f"{BASE_URL}/nutrition/search",
    json={
        "food_name": "cơm trắng",
        "return_top_k": True,    # ← ADDED
        "threshold": 70           # ← LOWERED
    },
    timeout=5
)

# MODULE 2: Nutrition Calculate - FIXED (Option A: Use food_id)
# First, search for food to get ID
search_resp = requests.post(
    f"{BASE_URL}/nutrition/search",
    json={"food_name": "Cơm trắng", "return_top_k": False, "threshold": 70}
)
if search_resp.status_code == 200:
    food = search_resp.json()["food"]
    food_id = food["id"]
    
    # Then calculate
    calc_resp = requests.post(
        f"{BASE_URL}/nutrition/calculate-nutrition",
        json={
            "food_id": food_id,      # ← USE ID
            "portion_grams": 200     # ← CORRECT FIELD
        }
    )

# MODULE 1: Vision Analyze - FIXED (file upload)
with open("test_food.jpg", "rb") as f:
    files = {"image": ("food.jpg", f, "image/jpeg")}
    data = {"user_hint": "Phở bò"}
    resp = requests.post(
        f"{BASE_URL}/vision/analyze",
        files=files,
        data=data
    )
```

---

## 📊 Summary

**Total Issues**: 5  
**Critical**: 3 (nutrition search, calculate, vision)  
**Blocking**: 2 (Gemini quota, Qdrant empty)

**Estimated Fix Time**:
- Schema fixes: 30 minutes
- Gemini API key: 5 minutes
- Qdrant seeding: 1 hour (including script creation)

**Next Steps**:
1. Fix schemas (quick wins)
2. Get new Gemini key (unblock Vision + Chat)
3. Seed Qdrant (enable RAG chatbot)
4. Re-test all modules
5. Update documentation

---

**Status**: ⚠️ **5 issues identified, ready to fix**  
**Last Updated**: 2026-02-28
