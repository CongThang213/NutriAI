import os
import google.generativeai as genai

GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
print(f"API Key exists: {'Yes' if GOOGLE_API_KEY else 'No'}")

genai.configure(api_key=GOOGLE_API_KEY)
model = genai.GenerativeModel('gemini-1.5-flash')

try:
    response = model.generate_content("Say hello in Vietnamese")
    print(f"✅ Success: {response.text}")
except Exception as e:
    print(f"❌ Error: {e}")
