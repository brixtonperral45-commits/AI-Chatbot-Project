from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from faq.models import FAQ

def home(request):
    """Home page view"""
    # Get popular FAQs for display
    recent_faqs = FAQ.objects.filter(is_active=True).order_by('-views_count')[:6]

    context = {
        'recent_faqs': recent_faqs,
    }
    return render(request, 'home.html', context)