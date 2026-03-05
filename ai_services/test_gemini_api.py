#!/usr/bin/env python3
"""Test Gemini API connectivity and quota status"""

import os
import sys
import google.generativeai as genai

def test_gemini_api():
    """Test both generation and embeddings"""
    
    api_key = os.getenv('GOOGLE_API_KEY')
    if not api_key:
        print("❌ No API key found")
        return False
    
    genai.configure(api_key=api_key)
    
    # First, list available models
    print("📋 Checking available models...")
    try:
        models = genai.list_models()
        generation_models = [m.name for m in models if 'generateContent' in m.supported_generation_methods]
        embedding_models = [m.name for m in models if 'embedContent' in m.supported_generation_methods]
        print(f"Found {len(generation_models)} generation models")
        print(f"Found {len(embedding_models)} embedding models")
        
        if generation_models:
            print(f"First generation model: {generation_models[0]}")
        
        if embedding_models:
            print(f"Embedding models: {', '.join(embedding_models[:3])}")
        else:
            print("⚠️  No embedding models found - checking alternative...")
            # List all models to see what's available
            all_models = [m.name for m in models]
            embed_like = [m for m in all_models if 'embed' in m.lower()]
            if embed_like:
                print(f"Models with 'embed': {embed_like}")
    except Exception as e:
        print(f"Warning: Could not list models: {e}")
    
    try:
        # Test 1: Text generation - try multiple model names
        model_names = ['gemini-1.5-flash', 'gemini-1.0-pro', 'gemini-pro']
        print("\n🧪 Testing Gemini generation...")
        
        for model_name in model_names:
            try:
                model = genai.GenerativeModel(model_name)
                response = model.generate_content(
                    "Say 'Working' in 1 word",
                    generation_config={"max_output_tokens": 10}
                )
                print(f"✅ Generation working with {model_name}: {response.text.strip()}")
                break
            except Exception as e:
                if "404" in str(e):
                    continue
                else:
                    raise
        
        # Test 2: Embeddings
        print("\n🧪 Testing embeddings...")
        embedding_worked = False
        
        # Try method 1: Direct embed_content
        try:
            result = genai.embed_content(
                model="models/text-embedding-004",
                content="Test embedding",
                task_type="retrieval_document"
            )
            vector_size = len(result['embedding'])
            print(f"✅ Embeddings working (text-embedding-004): {vector_size}D vector")
            embedding_worked = True
        except Exception as e1:
            print(f"⚠️  text-embedding-004 not available: {str(e1)[:80]}")
            
            # Try method 2: Use generation model for embeddings (less ideal but works)
            try:
                print("   Trying alternative: embedding-001...")
                result = genai.embed_content(
                    model="models/embedding-001",
                    content="Test embedding"
                )
                vector_size = len(result['embedding'])
                print(f"✅ Embeddings working (embedding-001): {vector_size}D vector")
                embedding_worked = True
            except Exception as e2:
                print(f"⚠️  embedding-001 also not available")
                print(f"\n❌ NO EMBEDDING MODELS ACCESSIBLE")
                print("   This API key may not have embedding access")
                print("   Options:")
                print("   1. Use different API key with embedding access")
                print("   2. Use alternative: OpenAI embeddings")
                print("   3. Use local embeddings (slower but free)")
        
        if not embedding_worked:
            print("\n⚠️  WARNING: Embeddings not working")
            print("✅ Generation is working though!")
            print("   Can proceed with limited functionality")
            return False
        
        if vector_size != 768:
            print(f"⚠️  Warning: Expected 768D, got {vector_size}D")
        
        print("\n🎉 ALL GEMINI APIS WORKING!")
        print("✅ Ready to seed Qdrant database")
        return True
        
    except Exception as e:
        error_msg = str(e)
        print(f"❌ ERROR: {error_msg}")
        
        if "quota" in error_msg.lower() or "429" in error_msg:
            print("\n⚠️  QUOTA EXCEEDED - Need new API key")
            print("📝 Get new key: https://aistudio.google.com/app/apikey")
        elif "403" in error_msg:
            print("\n⚠️  API KEY INVALID")
        elif "connection" in error_msg.lower():
            print("\n⚠️  NETWORK ERROR")
        
        return False

if __name__ == "__main__":
    success = test_gemini_api()
    sys.exit(0 if success else 1)
