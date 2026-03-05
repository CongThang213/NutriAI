#!/usr/bin/env python3
"""
RAG with Query Preprocessing - Remove question words to improve search
"""
import sys
sys.path.insert(0, '/app')

import os, logging, re
logging.getLogger().setLevel(logging.ERROR)

from app.services.local_embedding_service import get_local_embedding_service
from app.services.retrieval_service import RetrievalService
import google.generativeai as genai

GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
genai.configure(api_key=GOOGLE_API_KEY)
model = genai.GenerativeModel('models/gemini-2.5-flash')

emb_svc = get_local_embedding_service()
ret_svc = RetrievalService(qdrant_url='http://qdrant:6333', embedding_service=emb_svc)

def preprocess_query(query: str) -> str:
    """
    Extract key terms from Vietnamese question for better semantic search
    
    Examples:
    - "Thịt bò có bao nhiêu calories?" → "Thịt bò calories"
    - "Cánh gà protein bao nhiêu?" → "Cánh gà protein"
    - "Cam có vitamin C không?" → "Cam vitamin C"
    """
    # Remove common question patterns
    patterns = [
        r'\bcó bao nhiêu\b',
        r'\bbao nhiêu\b',
        r'\bcó\s+(\w+)\s+không\b',  # "có X không" → keep X
        r'\bgiá trị\b',
        r'\blượng\b',
        r'\bhàm lượng\b',
    ]
    
    processed = query
    for pattern in patterns:
        if 'không' in pattern:  # Special case: "có X không" → keep X
            processed = re.sub(r'có\s+(\w+)\s+không', r'\1', processed)
        else:
            processed = re.sub(pattern, '', processed)
    
    # Remove punctuation
    processed = re.sub(r'[?!,.]', '', processed)
    
    # Clean whitespace
    processed = ' '.join(processed.split())
    
    return processed.strip()

def rag_answer(query: str):
    # Preprocess query
    processed_query = preprocess_query(query)
    print(f"❓ Original: {query}")
    print(f"🔍 Processed: {processed_query}\n")
    
    # Search with processed query
    results = ret_svc.search(processed_query, top_k=3, score_threshold=0.35)
    
    if not results:
        print(f"❌ Không tìm thấy thông tin\n")
        return
    
    print(f"📚 Found {len(results)} sources:")
    for i, r in enumerate(results, 1):
        print(f"  [{i}] {r['title']} (score: {r['score']:.3f})")
    print()
    
    # Build context
    context = "\n\n".join([
        f"[Nguồn {i+1}] {r['title']}:\n{r['content']}"
        for i, r in enumerate(results[:2])
    ])
    
    # Generate answer with ORIGINAL query
    prompt = f"""Bạn là trợ lý dinh dưỡng AI. Trả lời ngắn gọn, chính xác.

THÔNG TIN:
{context}

CÂU HỎI: {query}

TRẢ LỜI (1-2 câu, có số liệu cụ thể nếu có):"""
    
    response = model.generate_content(prompt)
    print(f"💬 {response.text}\n")

# Test queries
queries = [
    "Thịt bò có bao nhiêu calories?",
    "Cánh gà protein bao nhiêu?",
    "Cam có vitamin C không?",
    "Phở bò giá trị dinh dưỡng",
]

print("="*70)
print("RAG WITH QUERY PREPROCESSING")
print("="*70 + "\n")

for query in queries:
    rag_answer(query)
    print("-"*70 + "\n")
