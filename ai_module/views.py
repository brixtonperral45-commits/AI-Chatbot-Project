from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json

from .ollama_client import OllamaClient, DocumentRetriever


def is_staff_or_superuser(user):
    """Check if user is staff or superuser"""
    return user.is_staff or user.is_superuser


@login_required
@user_passes_test(is_staff_or_superuser)
@require_http_methods(["GET"])
def ai_status(request):
    """Check AI service status"""
    client = OllamaClient()
    connection_ok = client.check_connection()

    context = {
        'connection_ok': connection_ok,
        'ollama_base_url': client.base_url,
        'ollama_model': client.model,
        'title': 'AI Service Status - PCDS Admin'
    }

    return render(request, 'ai_module/ai_status.html', context)


@csrf_exempt
@require_http_methods(["POST"])
def ai_chat_api(request):
    """API endpoint for direct AI chat (fallback for chat system)"""
    try:
        data = json.loads(request.body)
        message = data.get('message', '').strip()

        if not message:
            return JsonResponse({'error': 'Empty message'}, status=400)

        # Get relevant context
        retriever = DocumentRetriever()
        context = retriever.retrieve_relevant_context(message)

        # Generate response with RAG enabled
        client = OllamaClient(use_rag=True)
        response = client.generate_response(message, context)

        if response['success']:
            return JsonResponse({
                'success': True,
                'response': response['response'],
                'model': response.get('model', 'unknown'),
                'from_cache': response.get('from_cache', False)
            })
        else:
            return JsonResponse({
                'success': False,
                'error': response.get('response', 'AI service unavailable')
            }, status=503)

    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
    except Exception as e:
        return JsonResponse({'error': 'Internal server error'}, status=500)


@login_required
@user_passes_test(is_staff_or_superuser)
@require_http_methods(["GET"])
def ai_test(request):
    """Test AI functionality"""
    test_message = request.GET.get('message', 'Hello, can you tell me about PCDS?')

    try:
        # Get context and generate response
        retriever = DocumentRetriever()
        context = retriever.retrieve_relevant_context(test_message)

        client = OllamaClient(use_rag=True)
        response = client.generate_response(test_message, context)

        context_data = {
            'test_message': test_message,
            'response': response,
            'context_used': context,
            'title': 'AI Test Interface - PCDS Admin'
        }

        return render(request, 'ai_module/ai_test.html', context_data)

    except Exception as e:
        messages.error(request, f'AI test failed: {str(e)}')
        return render(request, 'ai_module/ai_test.html', {
            'test_message': test_message,
            'error': str(e),
            'title': 'AI Test Interface - PCDS Admin'
        })


@login_required
@user_passes_test(is_staff_or_superuser)
@require_http_methods(["POST"])
def ai_test_api(request):
    """API endpoint for testing AI responses"""
    try:
        data = json.loads(request.body)
        message = data.get('message', '').strip()
        include_context = data.get('include_context', True)

        if not message:
            return JsonResponse({'error': 'Empty message'}, status=400)

        context = ""
        if include_context:
            retriever = DocumentRetriever()
            context = retriever.retrieve_relevant_context(message)

        client = OllamaClient(use_rag=True)
        response = client.generate_response(message, context)

        return JsonResponse({
            'success': True,
            'message': message,
            'response': response,
            'context': context,
            'include_context': include_context
        })

    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
    except Exception as e:
        return JsonResponse({'error': f'AI test failed: {str(e)}'}, status=500)