#!/usr/bin/env python3
"""Quick test of Ollama integration"""

import os
import django
from pathlib import Path

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'chatbot.settings')
django.setup()

from ai_module.ollama_client import OllamaClient

print("Testing Ollama integration...")

client = OllamaClient()
if client.check_connection():
    print("✓ Connection successful")
    try:
        response = client.generate_response('Hello, this is a test message for the school chatbot.')
        if response['success']:
            print("✓ AI response generated successfully")
            print(f"Response preview: {response['response'][:150]}...")
        else:
            print("✗ AI response failed")
    except Exception as e:
        print(f"✗ Error: {e}")
else:
    print("✗ Connection failed")