#!/usr/bin/env python3
"""
Simple search verification - show what we're actually finding
"""
import sys
sys.path.insert(0, '/app')

import logging
logging.getLogger().setLevel(logging.ERROR)

from app.services.local_embedding_service import get_local_embedding_service
from app.services.retrieval_service import RetrievalService

emb_svc = get_local_embedding_service()
ret_svc = RetrievalService(qdrant_url='http://qdrant:6333', embedding_service=emb_svc)

queries = [
    "Thịt bò calories",
    "Cánh gà protein",
]

for query in queries:
    print(f"\n{'='*70}")
    print(f"Query: '{query}'")
    print("-"*70)
    
    results = ret_svc.search(query, top_k=3, score_threshold=0.35)
    
    for i, r in enumerate(results, 1):
        print(f"\n[{i}] SCORE: {r['score']:.3f}")
        print(f"TITLE: {r['title']}")
        print(f"CONTENT:\n{r['content'][:200]}...")
        print(f"SOURCE: {r['source']}")
