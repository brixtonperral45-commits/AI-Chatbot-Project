#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'chatbot.settings')
django.setup()

from django.contrib.auth.models import User
from chat.models import ChatSession, Message

# Test sending a message
print("Testing message sending...\n")

# Get the admin user
try:
    admin = User.objects.get(username='admin')
    print(f"Found admin user: {admin.username}")
    
    # Create or get a chat session
    session, created = ChatSession.objects.get_or_create(
        user=admin,
        status='active',
        defaults={'session_id': 'test_session_001'}
    )
    print(f"Session: {session.session_id} (created: {created})\n")
    
    # Create a test message
    msg = Message.objects.create(
        session=session,
        sender='user',
        content='What are the admission requirements?',
        from_faq=False,
        confidence_score=None
    )
    print(f"✓ User message created: {msg.id}")
    
    # Create a bot response
    bot_msg = Message.objects.create(
        session=session,
        sender='bot',
        content='To be admitted to PCDS undergraduate programs, you need: High school diploma or equivalent...',
        from_faq=True,
        confidence_score=0.95
    )
    print(f"✓ Bot message created: {bot_msg.id}")
    
    # Update session activity
    session.add_message()
    session.add_message()
    session.update_activity()
    print(f"✓ Session updated: {session.total_messages} messages\n")
    
    print("SUCCESS: Message creation works correctly!")
    
except User.DoesNotExist:
    print("ERROR: Admin user not found")
except Exception as e:
    print(f"ERROR: {str(e)}")
