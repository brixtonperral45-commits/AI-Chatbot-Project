import os
import django
from django.conf import settings

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'chatbot.settings')
django.setup()

from ai_module.gemini_client import GeminiClient

def test_gemini():
    print("Testing Gemini Client...")
    client = GeminiClient(model='models/gemini-2.5-flash')
    if not client.api_key:
        print("Error: GEMINI_API_KEY not set in settings.")
        return

    response = client.generate_response("Hello, tell me about PCDS school.")
    if response['success']:
        print("Gemini Response Success!")
        print(f"Response: {response['response'][:200]}...")
    else:
        print(f"Gemini Response Failed: {response.get('error')}")

if __name__ == "__main__":
    test_gemini()
