import os
import django
import json
from django.test import RequestFactory
# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'chatbot.settings')
django.setup()

from django.contrib.auth.models import User
from django.http import JsonResponse
from chat.views import send_message
from chat.models import ChatSession, Message

def test_greeting_title_generation():
    print("Testing title generation with greeting...")
    
    # Get or create user
    user, _ = User.objects.get_or_create(username='testuser')
    
    # Create a fresh session
    import uuid
    session_id = f'test_{uuid.uuid4().hex[:12]}'
    session = ChatSession.objects.create(
        user=user,
        title='New Chat',
        status='active',
        session_id=session_id
    )
    
    factory = RequestFactory()
    
    # 1. Send greeting
    print(f"Sending greeting: 'Hello' for session {session.id}")
    data = {'message': 'Hello', 'session_id': session.id, 'model': 'llama3:8b'}
    request = factory.post('/chat/api/send-message/', data=json.dumps(data), content_type='application/json')
    request.user = user
    
    response = send_message(request)
    result = json.loads(response.content)
    
    session.refresh_from_db()
    print(f"After greeting - total_messages: {session.total_messages}, title: '{session.title}'")
    
    # 2. Send actual question
    print(f"\nSending actual question: 'What are the enrollment requirements?'")
    data = {'message': 'What are the enrollment requirements?', 'session_id': session.id, 'model': 'llama3:8b'}
    request = factory.post('/chat/api/send-message/', data=json.dumps(data), content_type='application/json')
    request.user = user
    
    response = send_message(request)
    result = json.loads(response.content)
    
    session.refresh_from_db()
    print(f"After question - total_messages: {session.total_messages}, title: '{session.title}'")
    
    if session.title != 'New Chat':
        print(f"\nSUCCESS: Title generated: '{session.title}'")
    else:
        print("\nFAILURE: Title still 'New Chat'")

if __name__ == "__main__":
    test_greeting_title_generation()
