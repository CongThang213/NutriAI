#!/usr/bin/env python3
"""
Better RAG demo with queries that match our database
"""
import sys
sys.path.insert(0, '/app')

import os
from app.services.local_embedding_service import get_local_embedding_service
from app.services.retrieval_service import RetrievalService
import google.generativeai as genai

# Silent logging
import logging
logging.getLogger().setLevel(logging.ERROR)

# Configure Gemini
GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
genai.configure(api_key=GOOGLE_API_KEY)
model = genai.GenerativeModel('models/gemini-2.5-flash')

# Initialize services
embedding_service = get_local_embedding_service()
retrieval_service = RetrievalService(
    qdrant_url='http://qdrant:6333',
    embedding_service=embedding_service
)

def test_rag_query(query: str):
    """Test RAG with a single query"""
    print(f"\n{'='*70}")
    print(f"❓ Query: {query}\n")
    
    # Search with lower threshold for better recall
    results = retrieval_service.search(query, top_k=3, score_threshold=0.4)  # Changed from 0.5
    
    if not results:
        print("⚠️ No results found (score < 0.4)")  # Updated message
        return
    
    print(f"✅ Found {len(results)} relevant documents:\n")
    for i, doc in enumerate(results, 1):
        print(f"  [{i}] {doc['title']}")
        print(f"      Score: {doc['score']:.3f}\n")
    
    # Generate answer
    context_text = "\n\n".join([
        f"[Nguồn {i+1}] {doc['title']}:\n{doc['content'][:250]}"
        for i, doc in enumerate(results[:2])  # Top 2
    ])
    
    prompt = f"""Bạn là trợ lý dinh dưỡng AI chuyên nghiệp. Trả lời câu hỏi dựa trên thông tin bên dưới.

CONTEXT:
{context_text}

CÂU HỎI: {query}

TRẢ LỜI (2-3 câu, có trích dẫn nguồn):"""
    
    response = model.generate_content(prompt)
    
    print(f"💬 ANSWER:")
    print(f"{'─'*70}")
    print(response.text)
    print(f"{'─'*70}\n")


# Test with improved queries (matching database naming)
print("""
🧪 RAG PIPELINE TEST - Improved Queries
======================================================================
""")

test_queries = [
    "Thịt bò có bao nhiêu calo?",      # We have "Thịt bò" in DB!
    "Cánh gà protein bao nhiêu?",      # We have "Cánh gà"
    "Cam có vitamin C không?",          # We have "Cam" 
    "Nước cam ép dinh dưỡng?",         # We have this too
]

for query in test_queries:
    try:
        test_rag_query(query)
    except Exception as e:
        print(f"❌ Error: {e}\n")

print("✅ RAG PIPELINE TEST COMPLETE! 🎉")
