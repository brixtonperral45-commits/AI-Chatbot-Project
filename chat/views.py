import json
import logging
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.conf import settings
from django.utils import timezone

from .models import ChatSession, Message, Feedback, ConversationRating
from faq.utils import find_faq_match, get_suggested_faqs
from ai_module.ollama_client import OllamaClient, DocumentRetriever

logger = logging.getLogger(__name__)


@require_http_methods(["GET"])
def chat_home(request):
    """Main chat interface"""
    import uuid
    # Get or create active session
    if request.user.is_authenticated:
        active_sessions = ChatSession.objects.filter(user=request.user, status='active').order_by('-last_activity')
        session = active_sessions.first()
        if not session:
            session = ChatSession.objects.create(
                user=request.user,
                status='active',
                session_id=f'session_{uuid.uuid4().hex[:12]}'
            )
        elif active_sessions.count() > 1:
            # Keep the most recent active session and end duplicates
            for duplicate_session in active_sessions[1:]:
                duplicate_session.end_session()
    else:
        # For demo purposes, create a temporary session without user
        session = ChatSession.objects.filter(status='active').first()
        if not session:
            session = ChatSession.objects.create(
                user=None,  # Allow null user for demo
                status='active',
                session_id=f'demo_{uuid.uuid4().hex[:12]}'
            )

    # Get recent messages for this session
    messages_list = session.messages.order_by('timestamp')[:50]  # Limit for performance

    # Get recent chat sessions for sidebar (only for authenticated users)
    chat_sessions = []
    if request.user.is_authenticated:
        chat_sessions = ChatSession.objects.filter(user=request.user).order_by('-last_activity')[:10]

    # Get suggested FAQs
    suggested_faqs = get_suggested_faqs("", limit=5)  # Empty query for general suggestions

    context = {
        'session': session,
        'current_session': session,
        'messages_list': messages_list,
        'chat_sessions': chat_sessions,
        'suggested_faqs': suggested_faqs,
        'title': 'PCDS Chatbot'
    }

    return render(request, 'chat/chat_home.html', context)


@login_required
@require_http_methods(["GET"])
def chat_history(request):
    """Display user's chat history"""
    sessions = ChatSession.objects.filter(user=request.user).order_by('-started_at')

    # Pagination
    paginator = Paginator(sessions, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'title': 'Chat History - PCDS Chatbot'
    }

    return render(request, 'chat/chat_history.html', context)


@login_required
@require_http_methods(["GET"])
def chat_session_detail(request, session_id):
    """View a specific chat session"""
    session = get_object_or_404(ChatSession, id=session_id, user=request.user)
    messages_list = session.messages.order_by('timestamp')

    # Get session statistics
    total_messages = messages_list.count()
    user_messages = messages_list.filter(sender='user').count()
    bot_messages = messages_list.filter(sender='bot').count()

    # Get feedback for this session
    feedback_list = Feedback.objects.filter(message__session=session).select_related('message')

    recent_sessions = ChatSession.objects.filter(user=request.user).order_by('-last_activity')[:10]

    context = {
        'session': session,
        'current_session': session,
        'recent_sessions': recent_sessions,
        'messages': messages_list,
        'messages_list': messages_list,
        'total_messages': total_messages,
        'user_messages': user_messages,
        'bot_messages': bot_messages,
        'feedback_list': feedback_list,
        'title': f'Chat Session - {session.started_at.strftime("%Y-%m-%d %H:%M")}'
    }

    return render(request, 'chat/chat_session_detail.html', context)


@csrf_exempt
@require_http_methods(["POST"])
def send_message(request):
    """Handle sending a message and getting response"""
    try:
        logger.info(f"Send message request from user: {request.user if request.user.is_authenticated else 'Anonymous'}")
        data = json.loads(request.body)
        user_message = data.get('message', '').strip()
        session_id = data.get('session_id')
        model_name = data.get('model', settings.OLLAMA_MODEL)  # Use settings default

        logger.info(f"Message: '{user_message}', Session ID: {session_id}, Model: {model_name}")

        if not user_message:
            logger.warning("Empty message received")
            return JsonResponse({'error': 'Empty message'}, status=400)

        # Get or create session
        if session_id:
            if request.user.is_authenticated:
                session = get_object_or_404(ChatSession, id=session_id, user=request.user)
            else:
                session = get_object_or_404(ChatSession, id=session_id)
        else:
            import uuid
            if request.user.is_authenticated:
                active_sessions = ChatSession.objects.filter(user=request.user, status='active').order_by('-last_activity')
                session = active_sessions.first()
                if not session:
                    session = ChatSession.objects.create(
                        user=request.user,
                        status='active',
                        session_id=f'session_{uuid.uuid4().hex[:12]}'
                    )
                elif active_sessions.count() > 1:
                    for duplicate_session in active_sessions[1:]:
                        duplicate_session.end_session()
            else:
                # For demo, allow anonymous sessions
                session = ChatSession.objects.filter(status='active').first()
                if not session:
                    session = ChatSession.objects.create(
                        user=None,  # Allow null user for demo
                        status='active',
                        session_id=f'demo_{uuid.uuid4().hex[:12]}'
                    )

        # Update session activity
        session.update_activity()

        # Save user message
        user_msg = Message.objects.create(
            session=session,
            sender='user',
            content=user_message,
        )
        session.add_message()  # Increment message count for user message

        response_text = ""
        from_faq = False
        confidence = 0.0

        # Prefer RAG-based AI first, then fall back to FAQ only if necessary
        try:
            retriever = DocumentRetriever()
            context = retriever.retrieve_relevant_context(user_message)
            logger.info(f"Retrieved context length: {len(context)}")

            client = OllamaClient(model=model_name, use_rag=True)
            logger.info("Attempting to generate AI response with RAG")
            ai_response = client.generate_response(user_message, context)
            logger.info(f"AI response success: {ai_response.get('success', False)}, fallback_mode: {ai_response.get('fallback_mode', False)}")

            if ai_response.get('success'):
                response_text = ai_response.get('response', '')
                from_faq = False
                confidence = None
                if ai_response.get('fallback_mode', False):
                    logger.warning("Using AI fallback response from RAG path")
                logger.info(f"Using AI response: {response_text[:100]}...")

                if not response_text:
                    logger.warning("AI returned empty response, using FAQ fallback")
                    faq_match = find_faq_match(user_message)
                    logger.info(f"FAQ match result: {faq_match}")

                    if faq_match and faq_match['matched']:
                        response_text = faq_match['answer']
                        from_faq = True
                        confidence = faq_match['score']
                        logger.info(f"Using fallback FAQ response: {response_text[:100]}...")
                    elif 'courses' in user_message.lower() or 'programs' in user_message.lower():
                        response_text = "PCDS offers these undergraduate programs: BSIT, BSN, BSRT, BS Criminology, BSHM, and DHRT."
                        from_faq = True
                        confidence = 1.0
                        logger.info("Using hardcoded courses answer as fallback")
                    elif any(word in user_message.lower() for word in ['enrollment', 'enroll', 'admission', 'admit', 'apply', 'application', 'requirements', 'needed', 'documents']):
                        response_text = """**For High School Applicants:**
- Form 138 (Report Card)
- Birth Certificate
- Passport-size pictures (4x6)

**For College Applicants:**
- High School Card or Diploma
- Good Moral Certificate
- Birth Certificate
- Passport-size pictures (4x6)

*Note: No entrance examinations, GPA requirements, or interviews are required for admission to PCDS.*"""
                        from_faq = True
                        confidence = 1.0
                        logger.info("Using hardcoded enrollment requirements answer as fallback")
                    else:
                        response_text = "Thank you for your question. Our AI service is temporarily unavailable. Please check our FAQ or contact support@pcds.edu.ph for assistance."
                        from_faq = False
                        confidence = None
                        logger.error("AI returned empty response and no fallback answer was available")
            else:
                logger.warning("AI response unavailable, using FAQ fallback")
                faq_match = find_faq_match(user_message)
                logger.info(f"FAQ match result: {faq_match}")

                if faq_match and faq_match['matched']:
                    response_text = faq_match['answer']
                    from_faq = True
                    confidence = faq_match['score']
                    logger.info(f"Using fallback FAQ response: {response_text[:100]}...")
                elif 'courses' in user_message.lower() or 'programs' in user_message.lower():
                    response_text = "PCDS offers these undergraduate programs: BSIT, BSN, BSRT, BS Criminology, BSHM, and DHRT."
                    from_faq = True
                    confidence = 1.0
                    logger.info("Using hardcoded courses answer as fallback")
                elif any(word in user_message.lower() for word in ['enrollment', 'enroll', 'admission', 'admit', 'apply', 'application', 'requirements', 'needed', 'documents']):
                    response_text = """**For High School Applicants:**
- Form 138 (Report Card)
- Birth Certificate
- Passport-size pictures (4x6)

**For College Applicants:**
- High School Card or Diploma
- Good Moral Certificate
- Birth Certificate
- Passport-size pictures (4x6)

*Note: No entrance examinations, GPA requirements, or interviews are required for admission to PCDS.*"""
                    from_faq = True
                    confidence = 1.0
                    logger.info("Using hardcoded enrollment requirements answer as fallback")
                else:
                    response_text = ai_response.get('response', "Thank you for your question. Our AI service is temporarily unavailable. Please check our FAQ or contact support@pcds.edu.ph for assistance.")
                    from_faq = False
                    confidence = None
                    logger.error(f"AI fallback response used: {response_text}")
        except Exception as e:
            logger.error(f"AI response error: {str(e)}")
            faq_match = find_faq_match(user_message)
            logger.info(f"FAQ match result after AI error: {faq_match}")

            if faq_match and faq_match['matched']:
                response_text = faq_match['answer']
                from_faq = True
                confidence = faq_match['score']
            elif 'courses' in user_message.lower() or 'programs' in user_message.lower():
                response_text = "PCDS offers these undergraduate programs: BSIT, BSN, BSRT, BS Criminology, BSHM, and DHRT."
                from_faq = True
                confidence = 1.0
            elif any(word in user_message.lower() for word in ['enrollment', 'enroll', 'admission', 'admit', 'apply', 'application', 'requirements', 'needed', 'documents']):
                response_text = """**For High School Applicants:**
- Form 138 (Report Card)
- Birth Certificate
- Passport-size pictures (4x6)

**For College Applicants:**
- High School Card or Diploma
- Good Moral Certificate
- Birth Certificate
- Passport-size pictures (4x6)

*Note: No entrance examinations, GPA requirements, or interviews are required for admission to PCDS.*"""
                from_faq = True
                confidence = 1.0
            else:
                response_text = "Thank you for your question. I'm experiencing technical difficulties. Please check our FAQ section or contact support for help."
                from_faq = False
                confidence = None

        # Save bot message
        bot_msg = Message.objects.create(
            session=session,
            sender='bot',
            content=response_text,
            from_faq=from_faq,
            confidence_score=confidence if from_faq else None
        )
        session.add_message()  # Increment message count for bot message
        session.update_activity()  # Update activity after bot response

        # Get suggested FAQs for follow-up
        suggested_faqs = []
        try:
            suggested_faqs = get_suggested_faqs(user_message, limit=3)
        except Exception as e:
            logger.error(f"Error getting suggested FAQs: {str(e)}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")

        # Build response
        suggested_faqs_list = []
        try:
            suggested_faqs_list = [
                {
                    'id': faq.id,
                    'question': faq.question,
                    'category': faq.category.name if faq.category else 'General'
                } for faq in suggested_faqs
            ]
        except Exception as e:
            logger.error(f"Error building suggested FAQs list: {str(e)}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")

        return JsonResponse({
            'success': True,
            'response': response_text,
            'from_faq': from_faq,
            'confidence': confidence,
            'message_id': bot_msg.id,
            'session_id': session.id,
            'suggested_faqs': suggested_faqs_list
        })

    except json.JSONDecodeError:
        logger.error("Invalid JSON in request body")
        return JsonResponse({'success': False, 'error': 'Invalid JSON'}, status=400)
    except Exception as e:
        logger.error(f"Send message error: {str(e)}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@csrf_exempt
@login_required
@require_http_methods(["POST"])
def submit_feedback(request):
    """Submit feedback for a message"""
    try:
        data = json.loads(request.body)
        message_id = data.get('message_id')
        is_helpful = data.get('is_helpful')
        rating = data.get('rating')  # 1-5 scale
        comment = data.get('comment', '')

        if message_id is None or is_helpful is None:
            return JsonResponse({'error': 'Missing required fields'}, status=400)

        message = get_object_or_404(Message, id=message_id, session__user=request.user)

        # Create or update feedback
        feedback, created = Feedback.objects.get_or_create(
            message=message,
            defaults={
                'is_helpful': bool(is_helpful),
                'rating': rating,
                'comment': comment
            }
        )

        if not created:
            feedback.is_helpful = bool(is_helpful)
            feedback.rating = rating
            feedback.comment = comment
            feedback.save()

        # Update message helpfulness if it's from FAQ
        if message.from_faq and hasattr(message, 'faq'):
            message.faq.update_helpfulness(bool(is_helpful))

        return JsonResponse({'success': True})

    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
    except Exception as e:
        logger.error(f"Submit feedback error: {str(e)}")
        return JsonResponse({'error': 'Internal server error'}, status=500)


@login_required
@require_http_methods(["POST"])
def rate_conversation(request, session_id):
    """Rate an entire conversation"""
    session = get_object_or_404(ChatSession, id=session_id, user=request.user)

    rating = request.POST.get('rating')
    comment = request.POST.get('comment', '')

    if not rating or not rating.isdigit() or not (1 <= int(rating) <= 5):
        messages.error(request, 'Please provide a valid rating (1-5).')
        return redirect('chat:session_detail', session_id=session_id)

    ConversationRating.objects.create(
        session=session,
        rating=int(rating),
        comment=comment
    )

    messages.success(request, 'Thank you for your feedback!')
    return redirect('chat:session_detail', session_id=session_id)


@login_required
@require_http_methods(["POST"])
def end_session(request, session_id):
    """End a chat session"""
    session = get_object_or_404(ChatSession, id=session_id, user=request.user)

    if session.status == 'active':
        session.end_session()
        messages.success(request, 'Chat session ended successfully.')
    else:
        messages.info(request, 'Session was already ended.')

    return redirect('chat:chat_home')


@login_required
@require_http_methods(["POST", "GET"])
def create_new_session(request):
    """Create a new chat session"""
    # End any active sessions for this user
    ChatSession.objects.filter(
        user=request.user,
        status='active'
    ).update(status='ended', ended_at=timezone.now())

    # Create new session with a unique session_id
    import uuid
    session = ChatSession.objects.create(
        user=request.user,
        status='active',
        session_id=f'session_{uuid.uuid4().hex[:12]}'
    )

    messages.success(request, 'New chat session started.')
    return redirect('chat:chat_home')


@login_required
@require_http_methods(["POST"])
def delete_session(request, session_id):
    """Delete a specific chat session"""
    session = get_object_or_404(ChatSession, id=session_id, user=request.user)
    session.delete()
    messages.success(request, 'Chat session deleted successfully.')
    return redirect('chat:chat_history')


@login_required
@require_http_methods(["GET"])
def get_session_messages(request, session_id):
    """API endpoint to get messages for a session (for AJAX loading)"""
    session = get_object_or_404(ChatSession, id=session_id, user=request.user)

    messages_list = session.messages.order_by('timestamp').values(
        'id', 'sender', 'content', 'timestamp', 'from_faq', 'confidence_score'
    )

    return JsonResponse({
        'success': True,
        'messages': list(messages_list)
    })


@login_required
@require_http_methods(["GET"])
def chat_analytics(request):
    """Display chat analytics for the user"""
    user = request.user

    # Basic statistics
    total_sessions = ChatSession.objects.filter(user=user).count()
    total_messages = Message.objects.filter(session__user=user).count()
    total_feedback = Feedback.objects.filter(message__session__user=user).count()

    # Message breakdown
    user_messages = Message.objects.filter(session__user=user, sender='user').count()
    bot_messages = Message.objects.filter(session__user=user, sender='bot').count()
    faq_messages = Message.objects.filter(session__user=user, sender='bot', from_faq=True).count()

    # Feedback statistics
    helpful_feedback = Feedback.objects.filter(message__session__user=user, is_helpful=True).count()
    unhelpful_feedback = Feedback.objects.filter(message__session__user=user, is_helpful=False).count()

    # Recent activity (last 30 days)
    thirty_days_ago = timezone.now() - timedelta(days=30)
    recent_sessions = ChatSession.objects.filter(
        user=user,
        created_at__gte=thirty_days_ago
    ).count()

    context = {
        'total_sessions': total_sessions,
        'total_messages': total_messages,
        'total_feedback': total_feedback,
        'user_messages': user_messages,
        'bot_messages': bot_messages,
        'faq_messages': faq_messages,
        'helpful_feedback': helpful_feedback,
        'unhelpful_feedback': unhelpful_feedback,
        'recent_sessions': recent_sessions,
        'title': 'Chat Analytics - PCDS Chatbot'
    }

    return render(request, 'chat/chat_analytics.html', context)
