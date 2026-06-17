import os
import django
import google.generativeai as genai
from django.conf import settings

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'chatbot.settings')
django.setup()

def list_models():
    api_key = getattr(settings, 'GEMINI_API_KEY', None)
    if not api_key:
        print("API Key not found")
        return
    
    genai.configure(api_key=api_key)
    print("Available Gemini Models:")
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(f"- {m.name}")

if __name__ == "__main__":
    list_models()
