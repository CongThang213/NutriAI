"""
Test Script: Vision → Chat Integration (Task 8)
Tests the complete workflow of analyzing food image then asking questions
"""

import httpx
import asyncio
import json
from pathlib import Path


BASE_URL = "http://localhost:8001"


async def test_vision_chat_workflow():
    """
    Test complete Vision → Chat workflow
    
    Workflow:
    1. User uploads food image
    2. Vision analyzes → Returns food_name, nutrition, etc.
    3. User asks follow-up question
    4. Chat answers using vision context + RAG
    """
    
    print("=" * 80)
    print("🧪 Task 8: Vision → Chat Integration Test")
    print("=" * 80)
    
    # === TEST 1: Mock vision context (simulate /vision/analyze result) ===
    print("\n📸 Step 1: Simulate vision analysis (Phở bò)")
    print("-" * 80)
    
    mock_vision_context = {
        "is_food": True,
        "food_name": "Phở bò",
        "food_type": "recipe",
        "components": ["bánh phở", "thịt bò", "hành", "ngò", "nước dùng"],
        "description": "Món phở truyền thống với thịt bò và nước dùng thơm",
        "confidence": 0.92,
        "database_match": {
            "item_type": "recipe",
            "item_id": "recipe-123",
            "name_vi": "Phở bò",
            "nutrition": {
                "calories_per_serving": 450,
                "protein_g": 25,
                "carbs_g": 60,
                "fat_g": 10
            }
        },
        "portion_presets": [
            {"size_label": "small", "display_name_vi": "Phần nhỏ", "grams": 400},
            {"size_label": "medium", "display_name_vi": "Phần vừa", "grams": 500},
            {"size_label": "large", "display_name_vi": "Phần lớn", "grams": 600}
        ]
    }
    
    print(f"✓ Vision identified: {mock_vision_context['food_name']}")
    print(f"✓ Nutrition: {mock_vision_context['database_match']['nutrition']}")
    
    # === TEST 2: Ask follow-up questions using Vision + Chat ===
    print("\n💬 Step 2: Ask follow-up questions")
    print("-" * 80)
    
    test_questions = [
        "Món này bao nhiêu calories?",
        "How much protein does it have?",
        "Món này có tốt cho giảm cân không?",
        "What are the main ingredients?",
        "Thịt bò trong phở có bao nhiêu calo?"
    ]
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        for i, question in enumerate(test_questions, 1):
            print(f"\n[Test {i}] Question: {question}")
            
            try:
                response = await client.post(
                    f"{BASE_URL}/chat/with-vision",
                    json={
                        "question": question,
                        "vision_context": mock_vision_context,
                        "user_context": {
                            "user_id": "test_user",
                            "current_weight": 70,
                            "goal_type": "lose_weight"
                        }
                    }
                )
                
                if response.status_code == 200:
                    result = response.json()
                    print(f"✅ Answer: {result['answer'][:200]}...")
                    print(f"   Vision food: {result['vision_food']}")
                    print(f"   Additional sources: {len(result.get('sources', []))}")
                    print(f"   Processing time: {result['processing_time_ms']}ms")
                else:
                    print(f"❌ Error {response.status_code}: {response.text}")
                    
            except Exception as e:
                print(f"❌ Exception: {str(e)}")
    
    # === TEST 3: Different food - Chicken breast ===
    print("\n\n" + "=" * 80)
    print("📸 Test 3: Different food - Grilled Chicken Breast")
    print("=" * 80)
    
    chicken_vision_context = {
        "is_food": True,
        "food_name": "Ức gà nướng",
        "food_type": "ingredient",
        "components": ["ức gà", "muối", "tiêu", "dầu ô liu"],
        "description": "Ức gà nướng giàu protein, ít béo",
        "confidence": 0.88,
        "database_match": {
            "item_type": "food",
            "item_id": "food-456",
            "name_vi": "Ức gà (nướng)",
            "nutrition": {
                "calories_per_serving": 165,
                "protein_g": 31,
                "carbs_g": 0,
                "fat_g": 3.6
            }
        }
    }
    
    chicken_questions = [
        "Is this good for building muscle?",
        "Bao nhiêu protein trong 100g?",
        "Can I eat this for dinner?"
    ]
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        for i, question in enumerate(chicken_questions, 1):
            print(f"\n[Test {i}] Question: {question}")
            
            try:
                response = await client.post(
                    f"{BASE_URL}/chat/with-vision",
                    json={
                        "question": question,
                        "vision_context": chicken_vision_context,
                        "user_context": {
                            "goal_type": "build_muscle"
                        }
                    }
                )
                
                if response.status_code == 200:
                    result = response.json()
                    print(f"✅ Answer: {result['answer'][:200]}...")
                    print(f"   Processing time: {result['processing_time_ms']}ms")
                else:
                    print(f"❌ Error {response.status_code}: {response.text}")
                    
            except Exception as e:
                print(f"❌ Exception: {str(e)}")
    
    # === TEST 4: Edge case - Non-food (should fail gracefully) ===
    print("\n\n" + "=" * 80)
    print("📸 Test 4: Edge Case - Non-food image")
    print("=" * 80)
    
    non_food_context = {
        "is_food": False,
        "description": "Không phải món ăn"
    }
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.post(
                f"{BASE_URL}/chat/with-vision",
                json={
                    "question": "What is this?",
                    "vision_context": non_food_context
                }
            )
            
            if response.status_code == 400:
                print(f"✅ Correctly rejected non-food: {response.json()['detail']}")
            else:
                print(f"⚠️  Unexpected status {response.status_code}: {response.text}")
                
        except Exception as e:
            print(f"❌ Exception: {str(e)}")
    
    print("\n\n" + "=" * 80)
    print("✅ Vision → Chat Integration Tests Complete!")
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(test_vision_chat_workflow())
