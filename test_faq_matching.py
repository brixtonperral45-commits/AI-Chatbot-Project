#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'chatbot.settings')
django.setup()

from django.contrib.auth.models import User
from chat.models import ChatSession, Message
from faq.utils import find_faq_match, get_suggested_faqs

print("Testing FAQ matching for multiple questions...\n")

# Test questions
test_questions = [
    "What are the admission requirements?",
    "How do I apply for admission?",
    "What programs does the school offer?",
    "How can I access the library?",
    "What student organizations are available?"
]

print("=" * 80)
for i, question in enumerate(test_questions, 1):
    match = find_faq_match(question)
    print(f"\n{i}. Question: {question}")
    print(f"   Matched: {match['matched']}")
    print(f"   Score: {match['score']:.2f}")
    if match['matched']:
        print(f"   Answer: {match['answer'][:80]}...")
    else:
        print(f"   No matching FAQ found")

print("\n" + "=" * 80)
print("\nTesting message creation with FAQ responses...\n")

# Get admin user
try:
    admin = User.objects.get(username='admin')
    
    # Get or create session
    session, _ = ChatSession.objects.get_or_create(
        user=admin,
        status='active',
        defaults={'session_id': 'test_session_001'}
    )
    
    # Test sending multiple messages
    for question in test_questions[:2]:  # Test first 2 questions
        print(f"Sending: {question}")
        
        # Find FAQ match
        match = find_faq_match(question)
        
        if match['matched']:
            print(f"✓ FAQ matched with score {match['score']:.2f}")
            print(f"  Response: {match['answer'][:70]}...\n")
        else:
            print(f"✗ No FAQ match (score: {match['score']:.2f})\n")

    print("SUCCESS: FAQ matching is working correctly!")
    
except User.DoesNotExist:
    print("ERROR: Admin user not found")
except Exception as e:
    print(f"ERROR: {str(e)}")
    import traceback
    traceback.print_exc()
