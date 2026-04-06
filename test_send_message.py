#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'chatbot.settings')
django.setup()

from django.contrib.auth.models import User
from chat.models import ChatSession, Message
from faq.utils import find_faq_match

print("Simulating message sending...\n")

try:
    # Get admin user
    admin = User.objects.get(username='admin')
    print(f"✓ Found user: {admin.username}")
    
    # Create or get session
    session = ChatSession.objects.filter(user=admin, status='active').first()
    if not session:
        import uuid
        session = ChatSession.objects.create(
            user=admin,
            status='active',
            session_id=f'session_{uuid.uuid4().hex[:12]}'
        )
        print(f"✓ Created new session: {session.session_id}")
    else:
        print(f"✓ Using existing session: {session.session_id}")
    
    # Test question
    question = "What programs does the school offer?"
    print(f"\n1. Testing question: {question}")
    
    # Find FAQ match
    print("   Finding FAQ match...")
    faq_match = find_faq_match(question)
    print(f"   Matched: {faq_match['matched']}")
    print(f"   Score: {faq_match['score']}")
    
    # Simulate the view logic
    response_text = ""
    from_faq = False
    confidence = 0.0
    
    if faq_match and faq_match['matched']:
        response_text = faq_match['answer']
        from_faq = True
        confidence = faq_match['score']
        print(f"   ✓ Using FAQ response")
    else:
        response_text = "No matching FAQ found"
        print(f"   ✗ No FAQ match")
    
    # Try to save the messages
    print(f"\n2. Creating user message...")
    try:
        user_msg = Message.objects.create(
            session=session,
            sender='user',
            content=question,
        )
        print(f"   ✓ User message created: {user_msg.id}")
    except Exception as e:
        print(f"   ✗ Error creating user message: {e}")
        raise
    
    print(f"\n3. Incrementing message count...")
    try:
        session.add_message()
        print(f"   ✓ Message count incremented")
    except Exception as e:
        print(f"   ✗ Error incrementing: {e}")
        raise
    
    print(f"\n4. Creating bot message...")
    try:
        bot_msg = Message.objects.create(
            session=session,
            sender='bot',
            content=response_text,
            from_faq=from_faq,
            confidence_score=confidence if from_faq else None
        )
        print(f"   ✓ Bot message created: {bot_msg.id}")
    except Exception as e:
        print(f"   ✗ Error creating bot message: {e}")
        print(f"      from_faq={from_faq}, confidence_score={confidence if from_faq else None}")
        raise
    
    print(f"\n5. Incrementing message count again...")
    try:
        session.add_message()
        session.update_activity()
        print(f"   ✓ Session updated: {session.total_messages} messages")
    except Exception as e:
        print(f"   ✗ Error updating session: {e}")
        raise
    
    print(f"\n✓ SUCCESS: All operations completed successfully!")
    
except Exception as e:
    print(f"\n✗ ERROR: {str(e)}")
    import traceback
    traceback.print_exc()
