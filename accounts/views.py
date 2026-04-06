from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_http_methods
from .forms import LoginForm, UserProfileForm, UserRegistrationForm
from .models import UserProfile


@csrf_protect
@require_http_methods(["GET", "POST"])
def login_view(request):
    """Handle user login"""
    if request.user.is_authenticated:
        return redirect('chat:chat_home')

    if request.method == 'POST':
        form = LoginForm(request, request.POST)
        if form.is_valid():
            # AuthenticationForm.get_user() returns the authenticated user
            user = form.get_user()
            
            # Ensure user has a profile
            if not hasattr(user, 'userprofile'):
                UserProfile.objects.create(user=user)
            
            login(request, user)
            messages.success(request, f'Welcome back, {user.get_full_name() or user.username}!')

            # Redirect to next URL if provided
            next_url = request.GET.get('next')
            if next_url:
                return redirect(next_url)
            return redirect('chat:chat_home')
        else:
            # Show all form errors
            if form.errors:
                for field, errors in form.errors.items():
                    for error in errors:
                        if field == '__all__':
                            messages.error(request, str(error))
                        else:
                            messages.error(request, f'{error}')
    else:
        form = LoginForm(request)

    return render(request, 'accounts/login.html', {
        'form': form,
        'title': 'Login - PCDS Chatbot'
    })


@require_http_methods(["GET"])
def logout_view(request):
    """Handle user logout"""
    logout(request)
    messages.info(request, 'You have been logged out successfully.')
    return redirect('accounts:login')


@csrf_protect
@require_http_methods(["GET", "POST"])
def register_view(request):
    """Handle user registration"""
    if request.user.is_authenticated:
        return redirect('chat:chat_home')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Profile is created automatically via signal

            # Log the user in
            login(request, user)
            messages.success(request, f'Welcome to PCDS Chatbot, {user.get_full_name() or user.username}!')
            return redirect('chat:chat_home')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserRegistrationForm()

    return render(request, 'accounts/register.html', {
        'form': form,
        'title': 'Register - PCDS Chatbot'
    })


@login_required
@csrf_protect
@require_http_methods(["GET", "POST"])
def profile_view(request):
    """Display and update user profile"""
    try:
        profile = request.user.userprofile
    except UserProfile.DoesNotExist:
        # Create profile if it doesn't exist
        profile = UserProfile.objects.create(user=request.user)

    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your profile has been updated successfully.')
            return redirect('accounts:profile')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserProfileForm(instance=profile)

    return render(request, 'accounts/profile.html', {
        'form': form,
        'profile': profile,
        'title': 'My Profile - PCDS Chatbot'
    })


@login_required
@require_http_methods(["GET"])
def dashboard_view(request):
    """User dashboard showing chat statistics"""
    profile = request.user.userprofile

    # Get user's chat statistics
    chat_sessions = request.user.chat_sessions.all()
    total_sessions = chat_sessions.count()
    active_sessions = chat_sessions.filter(status='active').count()
    total_messages = sum(session.messages.count() for session in chat_sessions)

    # Recent activity
    recent_sessions = chat_sessions.order_by('-created_at')[:5]

    context = {
        'profile': profile,
        'total_sessions': total_sessions,
        'active_sessions': active_sessions,
        'total_messages': total_messages,
        'recent_sessions': recent_sessions,
        'title': 'Dashboard - PCDS Chatbot'
    }

    return render(request, 'accounts/dashboard.html', context)
