"""Test fee document retrieval to verify the fix"""

import sys
import os
import django

# Configure Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'chatbot.settings')
sys.path.append(os.path.dirname(__file__))
django.setup()

from ai_module.ollama_client import DocumentRetriever

def test_fee_retrieval():
    """Test that fee queries properly retrieve fee documents"""
    retriever = DocumentRetriever()
    
    # Test various fee-related queries
    test_queries = [
        "How much is the registration fee?",
        "What are the tuition fees?",
        "How much does it cost to enroll?",
        "Registration fee for college",
        "High school fees"
    ]
    
    print("Testing fee document retrieval...")
    print("=" * 50)
    
    for query in test_queries:
        print(f"\nQuery: '{query}'")
        context = retriever.retrieve_relevant_context(query, max_docs=3)
        
        if context:
            print(f"✓ Retrieved {len(context)} characters")
            print(f"Preview: {context[:150]}...")
            
            # Check if fee information is present
            has_fee_info = any(word in context.lower() for word in ['1,700', '1,350', '600', '1,500', 'php'])
            if has_fee_info:
                print("✓ Contains actual fee amounts")
            else:
                print("✗ Missing fee amounts")
        else:
            print("✗ No context retrieved")
    
    print("\n" + "=" * 50)
    print("Test complete!")

if __name__ == "__main__":
    test_fee_retrieval()
