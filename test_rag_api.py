#!/usr/bin/env python3
"""Test RAG API endpoint"""
import requests
import json

API_URL = "http://localhost:8001/chat/rag"

def test_rag(question):
    """Test RAG endpoint with a question"""
    print(f"\n{'='*70}")
    print(f"Question: {question}")
    print('='*70)
    
    try:
        response = requests.post(
            API_URL,
            params={"question": question},
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"\n✅ Status: {response.status_code}")
            print(f"📝 Processed Query: {data.get('processed_query', 'N/A')}")
            print(f"📚 Sources: {', '.join(data.get('sources', [])[:3])}")
            print(f"⏱️  Processing: {data.get('processing_ms', 0)}ms")
            print(f"\n💬 Answer:")
            print(data.get('answer', 'No answer'))
        else:
            print(f"\n❌ Status: {response.status_code}")
            print(f"Error: {response.text}")
    
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")

if __name__ == "__main__":
    test_queries = [
        "Thịt bò có bao nhiêu calories?",
        "Cánh gà protein bao nhiêu?",
        "Cam có chứa vitamin C không?",
        "Cơm trắng carbs",
    ]
    
    print("\n" + "="*70)
    print("RAG API Test Suite")
    print("="*70)
    
    for query in test_queries:
        test_rag(query)
    
    print("\n" + "="*70)
    print("✅ All tests complete!")
    print("="*70 + "\n")
