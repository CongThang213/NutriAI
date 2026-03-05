#!/usr/bin/env python3
"""
Gemini Function Calling Demo - Simple Test
Test với 1 tool: search_food()
"""
import sys
sys.path.insert(0, '/app')

import os
import logging
logging.getLogger().setLevel(logging.ERROR)

import google.generativeai as genai
from typing import Dict, Any

# Configure Gemini
GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
genai.configure(api_key=GOOGLE_API_KEY)

# Define the search_food tool
search_food_declaration = {
    "name": "search_food",
    "description": "Search for foods in the nutrition database based on criteria like high protein, low carbs, etc.",
    "parameters": {
        "type": "object",
        "properties": {
            "criteria": {
                "type": "string",
                "description": "Search criteria: 'high protein', 'low carbs', 'high fiber', 'low calorie', or specific food name"
            },
            "limit": {
                "type": "integer",
                "description": "Maximum number of results to return (default: 5)",
                "default": 5
            }
        },
        "required": ["criteria"]
    }
}

def search_food_impl(criteria: str, limit: int = 5) -> Dict[str, Any]:
    """
    Mock implementation of search_food
    In production, this would call retrieval_service.search()
    """
    # Mock database results
    mock_results = {
        "high protein": [
            {"name": "Thịt bò", "protein": "26.0g", "calories": "250 kcal"},
            {"name": "Ức gà", "protein": "31.0g", "calories": "165 kcal"},
            {"name": "Cá hồi", "protein": "25.0g", "calories": "208 kcal"},
            {"name": "Trứng gà", "protein": "13.0g", "calories": "155 kcal"},
        ],
        "low carbs": [
            {"name": "Rau cải", "carbs": "3.0g", "calories": "23 kcal"},
            {"name": "Bông cải xanh", "carbs": "7.0g", "calories": "34 kcal"},
            {"name": "Đậu hũ", "carbs": "2.0g", "calories": "76 kcal"},
        ]
    }
    
    # Simple search logic
    criteria_lower = criteria.lower()
    
    if "protein" in criteria_lower:
        results = mock_results["high protein"][:limit]
    elif "carb" in criteria_lower or "tinh bột" in criteria_lower:
        results = mock_results["low carbs"][:limit]
    else:
        results = [{"name": "Không tìm thấy", "note": f"Criteria: {criteria}"}]
    
    return {
        "success": True,
        "results": results,
        "count": len(results)
    }

# Initialize model
model = genai.GenerativeModel('models/gemini-2.5-flash')

# Create tool/function declaration
tools = [search_food_declaration]

print("="*70)
print("Gemini Function Calling Demo")
print("="*70)
print(f"\n🔧 Tool: search_food(criteria, limit=5)")
print(f"📝 Description: Search nutrition database\n")

# Test queries
test_queries = [
    "Tìm cho tôi các món ăn giàu protein",
    "Tôi cần thực phẩm ít tinh bột",
    "Show me high protein foods",
]

for query in test_queries:
    print("-"*70)
    print(f"\n❓ User: {query}\n")
    
    # Start chat with tools
    chat = model.start_chat()
    response = chat.send_message(query, tools=tools)
    
    # Check if function was called
    if response.candidates[0].content.parts:
        for part in response.candidates[0].content.parts:
            if hasattr(part, 'function_call') and part.function_call:
                fc = part.function_call
                print(f"🔧 Function Called: {fc.name}")
                print(f"   Parameters: {dict(fc.args)}")
                
                # Execute function
                if fc.name == "search_food":
                    result = search_food_impl(**dict(fc.args))
                    print(f"\n📊 Results:")
                    for i, item in enumerate(result['results'], 1):
                        print(f"   [{i}] {item}")
                    
                    # Send result back to model
                    function_response = genai.protos.Part(
                        function_response=genai.protos.FunctionResponse(
                            name=fc.name,
                            response={"result": result}
                        )
                    )
                    
                    final_response = chat.send_message(function_response)
                    print(f"\n💬 Assistant: {final_response.text}")
            else:
                # No function call, direct response
                print(f"💬 Assistant (no function): {response.text}")
    else:
        print(f"💬 Assistant: {response.text}")
    
    print()

print("="*70)
print("✅ Function Calling Demo Complete!")
print("="*70)
