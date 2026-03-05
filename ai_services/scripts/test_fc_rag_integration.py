#!/usr/bin/env python3
"""
Function Calling + RAG Integration
Real search_food() using retrieval_service with 839 documents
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

from app.services.local_embedding_service import get_local_embedding_service
from app.services.retrieval_service import RetrievalService

# Configure
GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
genai.configure(api_key=GOOGLE_API_KEY)

# Initialize RAG services
print("🔧 Initializing RAG services...")
emb_svc = get_local_embedding_service()
retrieval_svc = RetrievalService(qdrant_url='http://qdrant:6333', embedding_service=emb_svc)
print("✅ RAG services ready\n")

def search_food_real(criteria: str, limit: int = 5) -> dict:
    """
    Real search implementation using RAG retrieval service
    
    Args:
        criteria: Search criteria (e.g., "high protein", "low carbs", "Thịt bò")
        limit: Max results to return
    
    Returns:
        Dict with results from real database
    """
    print(f"   🔍 Searching database: '{criteria}' (limit: {limit})")
    
    # Search with RAG
    results = retrieval_svc.search(
        query=criteria,
        top_k=limit,
        score_threshold=0.35  # Optimized for Vietnamese
    )
    
    # Format results
    formatted_results = []
    for r in results:
        formatted_results.append({
            "title": r.get('title', 'Unknown'),
            "content": r.get('content', '')[:200],  # First 200 chars
            "score": round(r.get('score', 0), 3),
            "source": r.get('source', 'unknown')
        })
    
    return {
        "success": True,
        "results": formatted_results,
        "count": len(formatted_results),
        "query": criteria
    }

# Define tool (SDK 0.8.6 format - no "default" in schema)
search_food_declaration = {
    "function_declarations": [{
        "name": "search_food",
        "description": """Search NutriAI's nutrition database (839 foods + recipes) for items matching criteria.
        
        Examples:
        - "high protein" → finds protein-rich foods
        - "low carbs" → finds low-carb options  
        - "Thịt bò" → finds beef items
        - "vitamin C" → finds vitamin C sources
        """,
        "parameters": {
            "type": "object",
            "properties": {
                "criteria": {
                    "type": "string",
                    "description": "Search criteria: nutrition attribute (high protein, low carbs) or specific food name (Vietnamese or English)"
                },
                "limit": {
                    "type": "integer",
                    "description": "Maximum results to return (typical: 3-5)"
                }
            },
            "required": ["criteria"]
        }
    }]
}

model = genai.GenerativeModel('models/gemini-2.5-flash')

print("="*70)
print("Function Calling + RAG Integration Test")
print("="*70)
print(f"📊 Database: 839 documents (641 foods + 198 recipes)")
print(f"🔧 Tool: search_food() with real retrieval_service\n")

# Test queries
test_queries = [
    "Find high protein foods",
    "Tìm thực phẩm giàu protein", 
    "What foods have vitamin C?",
    "Tìm món ăn ít carbs",
    "Show me chicken dishes",
]

for query in test_queries:
    print("="*70)
    print(f"❓ User: {query}")
    print("="*70)
    
    # Send to Gemini with tools
    response = model.generate_content(query, tools=[search_food_declaration])
    
    # Check for function call
    function_call = None
    for part in response.candidates[0].content.parts:
        if hasattr(part, 'function_call') and part.function_call:
            function_call = part.function_call
            break
    
    if function_call:
        print(f"\n✅ Gemini called: {function_call.name}()")
        print(f"   Arguments: {dict(function_call.args)}\n")
        
        # Execute REAL search
        result = search_food_real(**dict(function_call.args))
        
        print(f"📊 Search Results from Database:")
        print(f"   Found: {result['count']} items\n")
        
        for i, item in enumerate(result['results'][:3], 1):
            print(f"   [{i}] {item['title']} (score: {item['score']})")
            print(f"       {item['content'][:100]}...")
            print()
        
        # Send results back to Gemini
        function_response_part = protos.Part(
            function_response=protos.FunctionResponse(
                name=function_call.name,
                response={"content": result}
            )
        )
        
        final_response = model.generate_content([
            protos.Content(parts=[protos.Part(text=query)]),
            response.candidates[0].content,
            protos.Content(parts=[function_response_part])
        ])
        
        print("💬 Assistant Answer:")
        print("-" * 70)
        print(final_response.text)
        print("-" * 70)
    else:
        print(f"\n💬 Direct answer (no function call):\n{response.text}")
    
    print()

print("="*70)
print("✅ Function Calling + RAG Integration Complete!")
print("="*70)
