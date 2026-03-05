#!/usr/bin/env python3
"""
Test semantic search với various thresholds và queries
"""
import sys
sys.path.insert(0, '/app')

import logging
logging.getLogger().setLevel(logging.ERROR)

from app.services.local_embedding_service import get_local_embedding_service
from app.services.retrieval_service import RetrievalService

# Initialize
emb_svc = get_local_embedding_service()
ret_svc = RetrievalService(qdrant_url='http://qdrant:6333', embedding_service=emb_svc)

# Test queries
queries = [
    "Cánh gà có bao nhiêu protein?",    # Có trong DB
    "Thịt gà nướng calories",           # Gần với "gà"
    "Món ăn từ gạo",                    # Rice-based
    "Thịt bò calories",                 # Có trong DB (ba chỉ bò)
]

thresholds = [0.3, 0.4, 0.5]

print("🔍 SEMANTIC SEARCH THRESHOLD TESTING\n" + "="*70)

for query in queries:
    print(f"\n❓ Query: '{query}'")
    print("-" * 70)
    
    for threshold in thresholds:
        results = ret_svc.search(query, top_k=3, score_threshold=threshold)
        
        if results:
            print(f"  Threshold {threshold}: {len(results)} results")
            for i, r in enumerate(results[:2], 1):
                print(f"    {i}. {r['title'][:50]}... (score: {r['score']:.3f})")
        else:
            print(f"  Threshold {threshold}: No results")
    print()

print("="*70)
print("✅ Testing complete!")
