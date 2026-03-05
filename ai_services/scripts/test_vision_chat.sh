#!/bin/bash

# Test Script: Vision → Chat Integration (Task 8)
# Full workflow test using curl

BASE_URL="http://localhost:8001"

echo "================================================================================"
echo "🧪 Task 8: Vision → Chat Integration Test"
echo "================================================================================"

# === TEST 1: Phở bò questions ===
echo ""
echo "📸 Test 1: Phở bò - Vietnamese cuisine"
echo "--------------------------------------------------------------------------------"

VISION_CONTEXT_PHO='{
  "is_food": true,
  "food_name": "Phở bò",
  "food_type": "recipe",
  "components": ["bánh phở", "thịt bò", "hành", "ngò", "nước dùng"],
  "database_match": {
    "item_type": "recipe",
    "name_vi": "Phở bò",
    "nutrition": {
      "calories_per_serving": 450,
      "protein_g": 25,
      "carbs_g": 60,
      "fat_g": 10
    }
  }
}'

echo ""
echo "[Test 1.1] Question: Món này bao nhiêu calories?"
curl -s -X POST "$BASE_URL/chat/with-vision" \
  -H "Content-Type: application/json" \
  -d "{
    \"question\": \"Món này bao nhiêu calories?\",
    \"vision_context\": $VISION_CONTEXT_PHO,
    \"user_context\": {
      \"user_id\": \"test_user\",
      \"current_weight\": 70,
      \"goal_type\": \"lose_weight\"
    }
  }" | jq -r '"\n✅ Answer: \(.answer)\n   Vision food: \(.vision_food)\n   Processing: \(.processing_time_ms)ms"'

echo ""
echo "[Test 1.2] Question: How much protein does it have?"
curl -s -X POST "$BASE_URL/chat/with-vision" \
  -H "Content-Type: application/json" \
  -d "{
    \"question\": \"How much protein does it have?\",
    \"vision_context\": $VISION_CONTEXT_PHO
  }" | jq -r '"\n✅ Answer: \(.answer)\n   Processing: \(.processing_time_ms)ms"'

echo ""
echo "[Test 1.3] Question: Món này có tốt cho giảm cân không?"
curl -s -X POST "$BASE_URL/chat/with-vision" \
  -H "Content-Type: application/json" \
  -d "{
    \"question\": \"Món này có tốt cho giảm cân không?\",
    \"vision_context\": $VISION_CONTEXT_PHO,
    \"user_context\": {
      \"goal_type\": \"lose_weight\",
      \"daily_target\": 1800
    }
  }" | jq -r '"\n✅ Answer: \(.answer)\n   Processing: \(.processing_time_ms)ms"'

# === TEST 2: Chicken breast questions ===
echo ""
echo ""
echo "================================================================================"
echo "📸 Test 2: Ức gà nướng - High protein"
echo "================================================================================"

VISION_CONTEXT_CHICKEN='{
  "is_food": true,
  "food_name": "Ức gà nướng",
  "food_type": "ingredient",
  "components": ["ức gà", "muối", "tiêu"],
  "database_match": {
    "item_type": "food",
    "name_vi": "Ức gà (nướng)",
    "nutrition": {
      "calories_per_serving": 165,
      "protein_g": 31,
      "carbs_g": 0,
      "fat_g": 3.6
    }
  }
}'

echo ""
echo "[Test 2.1] Question: Is this good for building muscle?"
curl -s -X POST "$BASE_URL/chat/with-vision" \
  -H "Content-Type: application/json" \
  -d "{
    \"question\": \"Is this good for building muscle?\",
    \"vision_context\": $VISION_CONTEXT_CHICKEN,
    \"user_context\": {
      \"goal_type\": \"build_muscle\"
    }
  }" | jq -r '"\n✅ Answer: \(.answer)\n   Processing: \(.processing_time_ms)ms"'

echo ""
echo "[Test 2.2] Question: Bao nhiêu protein trong 100g?"
curl -s -X POST "$BASE_URL/chat/with-vision" \
  -H "Content-Type: application/json" \
  -d "{
    \"question\": \"Bao nhiêu protein trong 100g?\",
    \"vision_context\": $VISION_CONTEXT_CHICKEN
  }" | jq -r '"\n✅ Answer: \(.answer)\n   Processing: \(.processing_time_ms)ms"'

# === TEST 3: Edge case - Non-food ===
echo ""
echo ""
echo "================================================================================"
echo "📸 Test 3: Edge Case - Non-food image"
echo "================================================================================"

echo ""
echo "[Test 3.1] Non-food context (should reject)"
RESULT=$(curl -s -X POST "$BASE_URL/chat/with-vision" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is this?",
    "vision_context": {
      "is_food": false,
      "description": "Not food"
    }
  }')

if echo "$RESULT" | grep -q "not food"; then
  echo "✅ Correctly rejected non-food image"
else
  echo "⚠️  Unexpected response: $RESULT"
fi

# === TEST 4: Complex question ===
echo ""
echo ""
echo "================================================================================"
echo "📸 Test 4: Complex question requiring RAG + Vision"
echo "================================================================================"

echo ""
echo "[Test 4.1] Question: Compare this to white rice"
curl -s -X POST "$BASE_URL/chat/with-vision" \
  -H "Content-Type: application/json" \
  -d "{
    \"question\": \"So sánh món này với cơm trắng về calories và carbs?\",
    \"vision_context\": $VISION_CONTEXT_PHO
  }" | jq -r '"\n✅ Answer: \(.answer)\n   Sources used: \(.sources | length)\n   Processing: \(.processing_time_ms)ms"'

echo ""
echo ""
echo "================================================================================"
echo "✅ Vision → Chat Integration Tests Complete!"
echo "================================================================================"
