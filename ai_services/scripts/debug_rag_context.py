#!/usr/bin/env python3
"""
Debug RAG - Show exactly what's being passed to Gemini
"""
import sys
sys.path.insert(0, '/app')

import os, logging
logging.getLogger().setLevel(logging.ERROR)

from app.services.local_embedding_service import get_local_embedding_service
from app.services.retrieval_service import RetrievalService
import google.generativeai as genai

GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
genai.configure(api_key=GOOGLE_API_KEY)
model = genai.GenerativeModel('models/gemini-2.5-flash')

emb_svc = get_local_embedding_service()
ret_svc = RetrievalService(qdrant_url='http://qdrant:6333', embedding_service=emb_svc)

query = "Thịt bò có bao nhiêu calories?"

print(f"Query: {query}\n")

results = ret_svc.search(query, top_k=2, score_threshold=0.35)

print(f"Found {len(results)} results:\n")

for i, r in enumerate(results, 1):
    print(f"[{i}] {r['title']} (score: {r['score']:.3f})")
    print(f"    Content length: {len(r['content'])} chars")
    print(f"    Content preview: {r['content'][:150]}...")
    print()

# Build context exactly as in demo
context = "\n\n".join([
    f"[Nguồn {i+1}] {r['title']}:\n{r['content']}"
    for i, r in enumerate(results[:2])
])

print("="*70)
print("CONTEXT BEING PASSED TO GEMINI:")
print("="*70)
print(context)
print("="*70)

prompt = f"""Bạn là trợ lý dinh dưỡng AI. Trả lời ngắn gọn, chính xác.

THÔNG TIN:
{context}

CÂU HỎI: {query}

TRẢ LỜI (1-2 câu, có số liệu cụ thể nếu có):"""

print("\nGenerating answer...")
response = model.generate_content(prompt)
print(f"\nANSWER: {response.text}")
