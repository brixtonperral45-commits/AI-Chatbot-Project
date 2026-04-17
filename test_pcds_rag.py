#!/usr/bin/env python
"""
Quick test script for PCDS RAG system
Run this to verify everything works
"""

import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'chatbot.settings')
django.setup()

from ai_module.rag_system import PCDSRAGSystem
from ai_module.ollama_client import OllamaClient

def test_rag_system():
    print("=" * 60)
    print("🧪 PCDS RAG System Test")
    print("=" * 60)

    # Initialize RAG
    rag = PCDSRAGSystem()
    stats = rag.get_stats()

    print(f"\n📊 RAG Status:")
    print(f"   Documents loaded: {stats['total_chunks']}")
    print(f"   Has documents: {stats['has_documents']}")

    if not stats['has_documents']:
        print("\n⚠️ No documents found! Run:")
        print("   python manage.py rag_init")
        return

    # Test queries
    test_queries = [
        "What programs does PCDS offer?",
        "What is MWSP?",
        "What are the Senior High School tracks?",
        "Does PCDS have BS Nursing?",
        "What TESDA courses are available?",
        "What is the school motto?",
        "What college degrees can I take?",
        "Is there a program for working students?"
    ]

    print("\n🔍 Testing RAG Retrieval:")
    print("-" * 60)

    for query in test_queries:
        print(f"\nQ: {query}")
        context = rag.retrieve_context(query)
        if context:
            # Show first 200 chars of context
            preview = context[:200].replace('\n', ' ')
            print(f"   ✅ Found: {preview}...")
        else:
            print(f"   ❌ No context found")

    print("\n" + "=" * 60)
    print("✅ RAG System Test Complete!")
    print("=" * 60)

def test_ollama_with_rag():
    print("\n" + "=" * 60)
    print("🤖 Testing Ollama with RAG")
    print("=" * 60)

    client = OllamaClient()

    # Check Ollama connection
    if not client.check_connection():
        print("\n⚠️ Ollama is not running!")
        print("   Start Ollama with: ollama serve")
        return

    print("\n✅ Ollama is running")

    # Test question
    question = "What college programs does PCDS offer?"

    print(f"\nQ: {question}")
    print("Generating response with RAG...")

    result = client.generate_response(question)

    if result['success']:
        print(f"\nA: {result['response']}")
        print(f"\n📊 Stats:")
        print(f"   Used RAG: {result.get('used_rag', 'N/A')}")
        print(f"   Has documents: {result.get('has_documents', 'N/A')}")
        print(f"   Document count: {result.get('document_count', 'N/A')}")
    else:
        print(f"\n❌ Error: {result.get('error', 'Unknown error')}")

if __name__ == "__main__":
    test_rag_system()
    test_ollama_with_rag()