#!/usr/bin/env python3
"""
Final RAG Demo - Optimized for Vietnamese semantic search
"""
import sys
sys.path.insert(0, '/app')

import os
import logging
logging.getLogger().setLevel(logging.ERROR)

from app.services.local_embedding_service import get_local_embedding_service
from app.services.retrieval_service import RetrievalService
import google.generativeai as genai

# Configure Gemini
GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
genai.configure(api_key=GOOGLE_API_KEY)
model = genai.GenerativeModel('models/gemini-2.5-flash')

# Initialize
emb_svc = get_local_embedding_service()
ret_svc = RetrievalService(qdrant_url='http://qdrant:6333', embedding_service=emb_svc)

def rag_answer(query: str):
    """Complete RAG pipeline"""
    print(f"\n{'='*70}")
    print(f"❓ {query}\n")
    
    # Search with optimized threshold
    results = ret_svc.search(query, top_k=3, score_threshold=0.35)
    
    if not results:
        print("⚠️ Không tìm thấy thông tin liên quan")
        return
    
    # Show sources
    print(f"📚 Tìm thấy {len(results)} nguồn:")
    for i, r in enumerate(results, 1):
        print(f"  [{i}] {r['title'][:55]}... (điểm: {r['score']:.3f})")
    
    # Generate answer
    context = "\n\n".join([
        f"[Nguồn {i+1}] {r['title']}:\n{r['content']}"  # Full content!
        for i, r in enumerate(results[:2])
    ])
    
    prompt = f"""Bạn là trợ lý dinh dưỡng AI. Trả lời ngắn gọn, chính xác.

THÔNG TIN:
{context}

CÂU HỎI: {query}

TRẢ LỜI (1-2 câu, có số liệu cụ thể nếu có):"""
    
    response = model.generate_content(prompt)
    print(f"\n💬 {response.text}\n")

# Final test
print("""
╔══════════════════════════════════════════════════════════════════════╗
║          🎉 RAG PIPELINE - FINAL OPTIMIZED VERSION                   ║
╠══════════════════════════════════════════════════════════════════════╣
║  ✅ Local embeddings: 384D all-MiniLM-L6-v2                          ║
║  ✅ Vector database: Qdrant with 839 documents                       ║
║  ✅ Threshold optimized: 0.35 (for Vietnamese)                       ║
║  ✅ Answer generation: Gemini 2.5 Flash                              ║
╚══════════════════════════════════════════════════════════════════════╝
""")

queries = [
    "Thịt bò có bao nhiêu calories?",
    "Cánh gà protein bao nhiêu?",
    "Cam có vitamin C không?",
    "Nước cam ép tốt cho sức khỏe?",
    "Thực phẩm giàu protein"
]

for query in queries:
    try:
        rag_answer(query)
    except Exception as e:
        print(f"❌ Lỗi: {e}\n")

print("="*70)
print("✅ RAG PIPELINE TEST HOÀN TẤT!")
print("="*70)
