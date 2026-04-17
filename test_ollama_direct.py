import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'chatbot.settings')
sys.path.insert(0, os.path.dirname(__file__))
django.setup()

from ai_module.ollama_client import OllamaClient

# Test Ollama client directly
client = OllamaClient(use_rag=False)
print("Testing Ollama client...")

try:
    response = client.generate_response("What is the registration fee?", max_tokens=100)
    print(f"Success: {response['success']}")
    print(f"Response: {response['response']}")
    print(f"Model: {response['model']}")
    print(f"Duration: {response['total_duration']} ns")
except Exception as e:
    print(f"Error: {e}")