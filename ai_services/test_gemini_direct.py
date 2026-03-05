"""
Test Gemini API key trực tiếp
"""
import google.generativeai as genai
import os
from pathlib import Path

# Load key from config
import sys
sys.path.insert(0, str(Path(__file__).parent))
from app.config import settings

print("=" * 80)
print("🧪 TESTING GEMINI API KEY DIRECTLY")
print("=" * 80)

print(f"\n🔑 API Key: {settings.GOOGLE_API_KEY[:20]}...{settings.GOOGLE_API_KEY[-4:]}")
print(f"📦 Model: {settings.GEMINI_MODEL}")

# Test 1: Configure API
print("\n📝 TEST 1: Configure API")
try:
    genai.configure(api_key=settings.GOOGLE_API_KEY)
    print("✅ API configured successfully")
except Exception as e:
    print(f"❌ Configuration failed: {e}")
    exit(1)

# Test 2: List models
print("\n📝 TEST 2: List Available Models")
try:
    models = genai.list_models()
    print(f"✅ Can access model API")
    
    # Find Gemini models
    gemini_models = [m for m in models if 'gemini' in m.name.lower()]
    print(f"   Found {len(gemini_models)} Gemini models:")
    for model in gemini_models[:3]:
        print(f"   - {model.name}")
except Exception as e:
    print(f"❌ Cannot list models: {e}")

# Test 3: Simple generation
print("\n📝 TEST 3: Generate Text (Simple)")
try:
    model = genai.GenerativeModel(settings.GEMINI_MODEL)
    response = model.generate_content("Say hello in 3 words")
    
    print(f"✅ Text generation WORKS!")
    print(f"   Response: {response.text}")
    
except Exception as e:
    error_str = str(e)
    
    if '429' in error_str or 'quota' in error_str.lower():
        print(f"❌ QUOTA EXCEEDED!")
        print(f"   Error: {error_str[:200]}")
        print(f"\n💡 Solutions:")
        print(f"   1. Wait 5-10 minutes for quota to reset (Free tier: 15 RPM)")
        print(f"   2. Get new API key from different project")
        print(f"   3. Enable billing on your Google Cloud project")
        print(f"   4. Check: https://console.cloud.google.com/billing")
    elif '403' in error_str:
        print(f"❌ API NOT ENABLED!")
        print(f"   Error: {error_str[:200]}")
        print(f"\n💡 Solution:")
        print(f"   1. Go to: https://console.cloud.google.com/apis/")
        print(f"   2. Enable 'Generative Language API'")
    elif '401' in error_str:
        print(f"❌ INVALID API KEY!")
        print(f"   Error: {error_str[:200]}")
        print(f"\n💡 Solution:")
        print(f"   1. Check key at: https://aistudio.google.com/app/apikey")
        print(f"   2. Regenerate key if needed")
    else:
        print(f"❌ Unknown error: {e}")

# Test 4: Check quota info
print("\n📝 TEST 4: Quota Information")
print(f"💡 Free Tier Limits:")
print(f"   - Requests: 15/minute, 1500/day")
print(f"   - Tokens: 1M/minute, 50K/day")
print(f"\n💡 Check your usage:")
print(f"   https://aistudio.google.com/app/apikey")
print(f"   https://console.cloud.google.com/iam-admin/quotas")

print("\n" + "=" * 80)
