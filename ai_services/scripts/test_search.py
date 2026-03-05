#!/usr/bin/env python3
"""
Quick test of semantic search after seeding
"""
import sys
sys.path.insert(0, '/app')

import asyncio
from app.services.local_embedding_service import get_local_embedding_service
from app.services.retrieval_service import RetrievalService


async def test_search():
    """Test semantic search with sample queries"""
    print("\n🧪 Testing Semantic Search\n" + "=" * 50)
    
    # Initialize services
    emb_svc = get_local_embedding_service()
    ret_svc = RetrievalService(qdrant_url='http://qdrant:6333', embedding_service=emb_svc)
    
    # Test queries
    queries = [
        "Phở bò có bao nhiêu calo?",
        "Món ăn nhiều protein",
        "Beef pho nutrition",
        "Cách nấu cơm",
        "High fiber foods"
    ]
    
    for query in queries:
        print(f"\n🔍 Query: '{query}'")
        results = ret_svc.search(query, top_k=3)
        
        if not results:
            print("  No results found")
            continue
            
        for i, result in enumerate(results, 1):
            title = result.get('title', 'N/A')
            score = result.get('score', 0.0)
            content_preview = result.get('content', '')[:100]
            source = result.get('source', 'unknown')
            print(f"  {i}. {title}")
            print(f"     Score: {score:.3f} | Source: {source}")
            print(f"     Preview: {content_preview}...")
            print()


if __name__ == '__main__':
    asyncio.run(test_search())
