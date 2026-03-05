#!/usr/bin/env python3
"""
Production RAG Demo - With Query Preprocessing
Fixes: Query preprocessing for better Vietnamese semantic search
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
    """Extract key terms from Vietnamese question for better semantic search"""
    # Remove question patterns (preserve key terms)
    processed = query
    
    # "có chứa X không" → "X"
    processed = re.sub(r'có\s+chứa\s+([\w\s]+?)\s+không', r'\1', processed)
    
    # Remove common question words
    patterns = [r'\bcó bao nhiêu\b', r'\bbao nhiêu\b', r'\bchứa\b', 
                r'\bcó\b', r'\bkhông\b', r'\bgiá trị\b', r'\blượng\b', r'\bhàm lượng\b']
    for pattern in patterns:
        processed = re.sub(pattern, '', processed)
    
    # Remove punctuation and clean whitespace
    processed = re.sub(r'[?!,.]', '', processed)
    processed = ' '.join(processed.split())
    
    return processed.strip()

def rag_answer(query: str, verbose: bool = True):
    """Generate RAG answer with query preprocessing"""
    # Preprocess for search
    processed_query = preprocess_query(query)
    
    if verbose:
        print(f"❓ {query}")
        if processed_query != query:
            print(f"   🔍 Search: {processed_query}")
    
    # Search
    results = ret_svc.search(processed_query, top_k=3, score_threshold=0.35)
    
    if not results:
        print(f"❌ Không tìm thấy thông tin\n")
        return
    
    if verbose:
        print(f"📚 Tìm thấy {len(results)} nguồn (top score: {results[0]['score']:.3f})")
    
    # Build context with full content
    context = "\n\n".join([
        f"[Nguồn {i+1}] {r['title']}:\n{r['content']}"
        for i, r in enumerate(results[:2])
    ])
    
    # Generate with original query
    prompt = f"""Bạn là trợ lý dinh dưỡng AI. Trả lời ngắn gọn, chính xác dựa trên thông tin được cung cấp.

THÔNG TIN:
{context}

CÂU HỎI: {query}

TRẢ LỜI (1-2 câu, có số liệu cụ thể):"""
    
    response = model.generate_content(prompt)
    print(f"💬 {response.text}\n")
    return response.text

if __name__ == "__main__":
    print("="*70)
    print("RAG DEMO - Vietnamese Nutrition Assistant")
    print("="*70 + "\n")
    
    test_queries = [
        "Thịt bò có bao nhiêu calories?",
        "100g cánh gà chứa bao nhiêu protein?",
        "Cam có chứa vitamin C không?",
        "Cơm trắng carbs bao nhiêu?",
        "Sữa tươi có đường không?",
    ]
    
    for query in test_queries:
        rag_answer(query)
        print("-"*70 + "\n")
    
    print("✅ RAG Pipeline Complete!")
    print("   - Query preprocessing: ✅")
    print("   - Semantic search: ✅ (threshold 0.35)")
    print("   - Context building: ✅ (full content)")
    print("   - Answer generation: ✅ (Gemini 2.5 Flash)")
