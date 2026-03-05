#!/usr/bin/env python3
"""
Complete Function Calling Demo - Full Workflow
1. User query → 2. Gemini calls function → 3. Execute → 4. Send result back → 5. Final answer
"""
import sys
sys.path.insert(0, '/app')

import os
import logging
logging.getLogger().setLevel(logging.ERROR)

import warnings
warnings.filterwarnings('ignore', category=FutureWarning)

import google.generativeai as genai
from google.generativeai import protos
from google.generativeai.types import content_types

# Configure
GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
genai.configure(api_key=GOOGLE_API_KEY)

# Mock search_food implementation
def search_food_impl(criteria: str) -> dict:
    """Mock search function - in production, calls retrieval_service"""
    mock_db = {
        "high protein": [
            {"name": "Thịt bò", "protein": "26.0g/100g", "calories": "250 kcal"},
            {"name": "Ức gà", "protein": "31.0g/100g", "calories": "165 kcal"},
            {"name": "Cá hồi", "protein": "25.0g/100g", "calories": "208 kcal"},
        ],
        "low carbs": [
            {"name": "Rau cải", "carbs": "3.0g/100g"},
            {"name": "Bông cải xanh", "carbs": "7.0g/100g"},
        ],
        "high fiber": [
            {"name": "Bông cải xanh", "fiber": "3.0g/100g"},
            {"name": "Rau cải", "fiber": "2.5g/100g"},
        ]
    }
    
    criteria_lower = criteria.lower()
    
    if "protein" in criteria_lower:
        return {"results": mock_db["high protein"], "count": 3}
    elif "carb" in criteria_lower:
        return {"results": mock_db["low carbs"], "count": 2}
    elif "fiber" in criteria_lower:
        return {"results": mock_db["high fiber"], "count": 2}
    else:
        return {"results": [], "count": 0, "note": "No results found"}

# Define tool/function
search_food_declaration = {
    "function_declarations": [{
        "name": "search_food",
        "description": "Search database for foods matching nutrition criteria (high protein, low carbs, high fiber, etc.)",
        "parameters": {
            "type": "object",
            "properties": {
                "criteria": {
                    "type": "string",
                    "description": "Nutrition criteria: 'high protein', 'low carbs', 'high fiber'"
                }
            },
            "required": ["criteria"]
        }
    }]
}

model = genai.GenerativeModel('models/gemini-2.5-flash')

print("="*70)
print("Complete Function Calling Workflow")
print("="*70)

# Test queries
queries = [
    "Find high protein foods for me",
    "Tìm thực phẩm giàu protein",
    "I need low carb options",
]

for query in queries:
    print(f"\n{'='*70}")
    print(f"❓ Query: {query}")
    print('='*70)
    
    # Step 1: Send query with tools
    print("\n[Step 1] Sending query to Gemini...")
    response = model.generate_content(query, tools=[search_food_declaration])
    
    # Step 2: Check if function was called
    function_call = None
    for part in response.candidates[0].content.parts:
        if hasattr(part, 'function_call') and part.function_call:
            function_call = part.function_call
            break
    
    if function_call:
        print(f"[Step 2] ✅ Gemini called: {function_call.name}()")
        print(f"         Arguments: {dict(function_call.args)}")
        
        # Step 3: Execute function
        print(f"[Step 3] Executing function...")
        result = search_food_impl(**dict(function_call.args))
        print(f"         Found {result.get('count', 0)} results")
        
        # Step 4: Send result back to Gemini
        print(f"[Step 4] Sending results back to Gemini...")
        
        # Build function response
        function_response_part = protos.Part(
            function_response=protos.FunctionResponse(
                name=function_call.name,
                response={"content": result}
            )
        )
        
        # Get final answer with context
        final_response = model.generate_content(
            [
                protos.Content(parts=[protos.Part(text=query)]),
                response.candidates[0].content,  # Include function call
                protos.Content(parts=[function_response_part])  # Function result
            ]
        )
        
        # Step 5: Display final answer
        print(f"[Step 5] ✅ Final answer generated\n")
        print("💬 Assistant:")
        print("-" * 70)
        print(final_response.text)
        print("-" * 70)
        
    else:
        print("[Step 2] No function call - Direct answer")
        print(f"\n💬 {response.text}")

print(f"\n{'='*70}")
print("✅ Complete Function Calling Demo Finished!")
print("="*70)
