#!/usr/bin/env python
"""Test class schedule query directly to verify chatbot response"""

import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'chatbot.settings')
django.setup()

from ai_module.ollama_client import OllamaClient, DocumentRetriever
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

print("\n" + "="*70)
print("🧪 Testing Class Schedule Query")
print("="*70)

# Test query
test_query = "What are the class schedules?"

print(f"\n📝 Query: {test_query}\n")

# Step 1: Check RAG retrieval
print("Step 1: Testing RAG Context Retrieval")
print("-" * 70)
try:
    retriever = DocumentRetriever()
    context = retriever.retrieve_relevant_context(test_query)
    if context:
        print(f"✅ RAG found context ({len(context)} chars):")
        print(f"   Preview: {context[:200]}...\n")
    else:
        print("❌ RAG found no context\n")
except Exception as e:
    print(f"❌ RAG retrieval error: {e}\n")
    context = ""

# Step 2: Test Ollama response with RAG
print("Step 2: Testing Ollama Response with RAG")
print("-" * 70)
try:
    client = OllamaClient(model='mistral', use_rag=True)
    response = client.generate_response(test_query, context)
    
    print(f"Success: {response.get('success')}")
    print(f"Used RAG: {response.get('used_rag')}")
    print(f"Has documents: {response.get('has_documents')}")
    print(f"Document count: {response.get('document_count')}")
    print(f"\nResponse:")
    print(f"{response.get('response')}")
    
except Exception as e:
    print(f"❌ Error: {e}")

print("\n" + "="*70)
