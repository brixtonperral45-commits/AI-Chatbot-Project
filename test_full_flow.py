#!/usr/bin/env python
import os
import django
import json

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'chatbot.settings')
django.setup()

from django.contrib.auth.models import User
from chat.models import ChatSession, Message
from faq.utils import find_faq_match, get_suggested_faqs
from faq.models import FAQ

print("Comprehensive message sending test...\n")

try:
    # Step 1: Get user
    print("1. Getting user...")
    admin = User.objects.get(username='admin')
    print(f"   ✓ Found: {admin.username}")
    
    # Step 2: Get or create session
    print("\n2. Getting/creating session...")
    session = ChatSession.objects.filter(user=admin, status='active').first()
    if not session:
        import uuid
        session = ChatSession.objects.create(
            user=admin,
            status='active',
            session_id=f'session_{uuid.uuid4().hex[:12]}'
        )
    print(f"   ✓ Session: {session.session_id}")
    
    # Step 3: Test message
    user_message = "What are the admission requirements?"
    print(f"\n3. Testing with message: '{user_message}'")
    
    # Step 4: Create user message
    print("\n4. Creating user message...")
    user_msg = Message.objects.create(
        session=session,
        sender='user',
        content=user_message,
    )
    print(f"   ✓ Created: {user_msg.id}")
    
    # Step 5: Increment count
    print("\n5. Incrementing message count...")
    session.add_message()
    print(f"   ✓ Count now: {session.total_messages}")
    
    # Step 6: Find FAQ match
    print("\n6. Finding FAQ match...")
    faq_match = find_faq_match(user_message)
    print(f"   Matched: {faq_match['matched']}")
    print(f"   Score: {faq_match['score']}")
    
    # Step 7: Setup response
    print("\n7. Setting up response...")
    response_text = ""
    from_faq = False
    confidence = 0.0
    
    if faq_match and faq_match['matched']:
        response_text = faq_match['answer']
        from_faq = True
        confidence = faq_match['score']
        print(f"   ✓ Using FAQ response")
    
    # Step 8: Create bot message
    print("\n8. Creating bot message...")
    bot_msg = Message.objects.create(
        session=session,
        sender='bot',
        content=response_text,
        from_faq=from_faq,
        confidence_score=confidence if from_faq else None
    )
    print(f"   ✓ Created: {bot_msg.id}")
    
    # Step 9: Increment count again
    print("\n9. Incrementing count for bot message...")
    session.add_message()
    print(f"   ✓ Count now: {session.total_messages}")
    
    # Step 10: Update activity
    print("\n10. Updating activity...")
    session.update_activity()
    print(f"   ✓ Updated")
    
    # Step 11: Get suggested FAQs
    print("\n11. Getting suggested FAQs...")
    try:
        suggested_faqs = get_suggested_faqs(user_message, limit=3)
        print(f"   ✓ Got {len(suggested_faqs)} suggestions")
        print(f"   Type: {type(suggested_faqs)}")
        if suggested_faqs:
            print(f"   First item type: {type(suggested_faqs[0])}")
    except Exception as e:
        print(f"   ✗ Error: {e}")
        import traceback
        traceback.print_exc()
        raise
    
    # Step 12: Build response JSON
    print("\n12. Building response JSON...")
    try:
        suggested_faqs_list = []
        for faq in suggested_faqs:
            print(f"     Processing FAQ: {faq.id}")
            item = {
                'id': faq.id,
                'question': faq.question,
                'category': faq.category.name if faq.category else 'General'
            }
            print(f"       ✓ Item: {item}")
            suggested_faqs_list.append(item)
        
        response_json = {
            'success': True,
            'response': response_text,
            'from_faq': from_faq,
            'confidence': confidence,
            'message_id': bot_msg.id,
            'session_id': session.id,
            'suggested_faqs': suggested_faqs_list
        }
        
        # Try to serialize it
        json_str = json.dumps(response_json, default=str)
        print(f"   ✓ JSON serialized successfully")
        print(f"   Length: {len(json_str)} chars")
        
    except Exception as e:
        print(f"   ✗ Error building JSON: {e}")
        import traceback
        traceback.print_exc()
        raise
    
    print("\n✓ SUCCESS: All steps completed!")
    
except Exception as e:
    print(f"\n✗ FAILED: {e}")
    import traceback
    traceback.print_exc()
