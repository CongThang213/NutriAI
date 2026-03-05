#!/usr/bin/env python3
"""
Debug: Check if specific foods are in Qdrant
"""
import sys
sys.path.insert(0, '/app')

import logging
logging.getLogger().setLevel(logging.ERROR)

from app.services.local_embedding_service import get_local_embedding_service
from app.services.retrieval_service import RetrievalService

emb_svc = get_local_embedding_service()
ret_svc = RetrievalService(qdrant_url='http://qdrant:6333', embedding_service=emb_svc)

# Test exact matching queries
test_terms = [
    "Thịt bò",
    "Beef",
    "Cánh gà",
    "Chicken wings",
    "Cam",
    "Orange"
]

print("🔍 EXACT TERM SEARCH TEST\n" + "="*70)

for term in test_terms:
    results = ret_svc.search(term, top_k=5, score_threshold=0.3)
    print(f"\n'{term}': {len(results)} results")
    
    if results:
        for i, r in enumerate(results[:3], 1):
            content_preview = r['content'][:80].replace('\n', ' ')
            print(f"  {i}. [{r['score']:.3f}] {r['title'][:45]}")
            print(f"     {content_preview}...")

print("\n" + "="*70)
