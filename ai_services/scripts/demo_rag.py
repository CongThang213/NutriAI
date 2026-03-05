#!/usr/bin/env python3
"""
Quick RAG demo - Single query test
"""
import sys
sys.path.insert(0, '/app')

import os
from app.services.local_embedding_service import get_local_embedding_service
from app.services.retrieval_service import RetrievalService
import google.generativeai as genai

# Configure Gemini
GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
genai.configure(api_key=GOOGLE_API_KEY)
model = genai.GenerativeModel('models/gemini-2.5-flash')  # Latest stable model

# Initialize services (silent mode)
import logging
logging.getLogger().setLevel(logging.ERROR)

embedding_service = get_local_embedding_service()
retrieval_service = RetrievalService(
    qdrant_url='http://qdrant:6333',
    embedding_service=embedding_service
)

# Test query
query = "Phở bò có bao nhiêu calo và protein?"

print(f"\n{'='*70}")
print(f"🧪 RAG PIPELINE DEMO")
print(f"{'='*70}")
print(f"❓ Question: {query}\n")

# Step 1: Search
print("🔍 Searching knowledge base...")
results = retrieval_service.search(query, top_k=3, score_threshold=0.3)

if results:
    print(f"✅ Found {len(results)} relevant documents:\n")
    for i, doc in enumerate(results, 1):
        print(f"  [{i}] {doc['title']}")
        print(f"      Score: {doc['score']:.3f}")
        print(f"      Preview: {doc['content'][:100]}...\n")
    
    # Step 2: Generate answer
    print("🧠 Generating answer with Gemini...\n")
    
    context_text = "\n\n".join([
        f"[Nguồn {i+1}] {doc['title']}:\n{doc['content'][:300]}"
        for i, doc in enumerate(results[:3])
    ])
    
    prompt = f"""Bạn là trợ lý dinh dưỡng AI. Trả lời câu hỏi dựa trên context bên dưới.

CONTEXT:
{context_text}

CÂU HỎI: {query}

TRẢ LỜI (ngắn gọn, có trích dẫn nguồn):"""
    
    response = model.generate_content(prompt)
    
    print(f"{'─'*70}")
    print(f"💬 ANSWER:")
    print(f"{'─'*70}")
    print(response.text)
    print(f"{'─'*70}\n")
    
    print("✅ RAG Pipeline working perfectly! 🎉")
else:
    print("⚠️ No results found")
