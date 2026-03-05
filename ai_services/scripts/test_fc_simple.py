#!/usr/bin/env python3
"""
Gemini Function Calling - Simplified Test
Using dict-based tool declaration
"""
import sys
sys.path.insert(0, '/app')

import os
import logging
logging.getLogger().setLevel(logging.ERROR)

import google.generativeai as genai

# Configure
GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
genai.configure(api_key=GOOGLE_API_KEY)

# Check SDK version
print(f"Gemini SDK version: {genai.__version__}")

# Define function as dict (OpenAI-style)
search_food_func = {
    "function_declarations": [{
        "name": "search_food",
        "description": "Search for foods in nutrition database by criteria",
        "parameters": {
            "type": "object",
            "properties": {
                "criteria": {
                    "type": "string",
                    "description": "Search criteria like 'high protein', 'low carbs'"
                }
            },
            "required": ["criteria"]
        }
    }]
}

model = genai.GenerativeModel('models/gemini-2.5-flash')

print("\n" + "="*70)
print("Testing Gemini Function Calling")
print("="*70)

# Simple test
query = "Find high protein foods for me"
print(f"\n❓ Query: {query}\n")

try:
    # Try with tools parameter
    response = model.generate_content(
        query,
        tools=[search_food_func]
    )
    
    print(f"✅ Response received")
    
    # Check for function call FIRST (before accessing .text)
    has_function_call = False
    if hasattr(response, 'candidates') and response.candidates:
        for candidate in response.candidates:
            if hasattr(candidate, 'content') and hasattr(candidate.content, 'parts'):
                for part in candidate.content.parts:
                    if hasattr(part, 'function_call') and part.function_call:
                        has_function_call = True
                        print(f"\n🔧 Function called: {part.function_call.name}")
                        print(f"   Args: {dict(part.function_call.args)}")
    
    # Only try to access .text if no function call
    if not has_function_call:
        print(f"\n💬 Response text: {response.text}")
    else:
        print(f"\n✅ SUCCESS! Gemini detected intent and called search_food()")
    
except Exception as e:
    print(f"❌ Error: {type(e).__name__}: {str(e)}")

print("\n" + "="*70)
