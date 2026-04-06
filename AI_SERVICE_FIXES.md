## 🔧 AI Service - Issues & Fixes

### Issue 1: ❌ Qdrant API Changed
**Error:** `'QdrantClient' object has no attribute 'search'`

**Cause:** After upgrading `qdrant-client`, the API changed from `search()` to `search_points()`

**Fix Applied:** ✅
- Updated `retrieval_service.py` line 113
- Changed `self.client.search()` → `self.client.search_points()`

---

### Issue 2: ❌ Invalid Gemini API Key  
**Error:** `API key not valid. Please pass a valid API key`

**Cause:** The API key in `.env` is invalid, expired, or revoked

**Solution Required:** You need a valid Gemini API key from Google

**Steps to fix:**
1. Go to: https://ai.google.dev/
2. Click **"Get API Key"**
3. Create a new API key
4. Copy to `ai_services/.env`:
   ```
   GOOGLE_API_KEY=<your_new_key>
   GOOGLE_AI_API_KEY=<your_new_key>
   ```

**Test your key:** 
```bash
cd D:\projects\flutter\NutriAI\ai_services
python test_api_key.py
```

---

### Issue 3: ⚠️ Qdrant Not Connected
**Warning:** Service tries to use Qdrant but may not be running

**Current Setting:** `QDRANT_URL=http://127.0.0.1:6333`

**Options:**
- Local: Start Qdrant on localhost (requires Docker/installation)
- Cloud: Use Qdrant Cloud (recommended)
- Mock: Start with chat features only (requires initialization)

---

## 📋 Files Modified

| File | Change |
|------|--------|
| `ai_services/app/services/retrieval_service.py` | Fixed Qdrant `search()` → `search_points()` |
| `ai_services/app/routes/chat.py` | Now uses `settings` object for API key loading |
| `ai_services/test_api_key.py` | ✨ NEW - Script to validate API key |

---

## 🧪 Testing

1. **Test API Key:**
   ```bash
   python test_api_key.py
   ```

2. **Start AI Service:**
   ```bash
   python -m uvicorn app.main:app --port 8001
   ```

3. **Check Health:**
   ```bash
   curl http://localhost:8001/health
   ```

---

## ⚙️ Full Setup Checklist

- [ ] Valid Gemini API key in `.env`
- [ ] Qdrant service running or configured
- [ ] Backend service running on port 8000
- [ ] AI service running on port 8001
- [ ] Flutter app can reach both services
