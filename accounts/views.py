from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_http_methods
from .forms import (
    LoginForm, UserProfileForm, UserRegistrationForm,
    PreferencesForm, NotificationSettingsForm, PasswordChangeFormCustom,
    UserDetailsForm
)
from .models import UserProfile, NotificationSettings, ApplicationSettings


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
    # Ensure notification settings exist
    if not hasattr(request.user, 'notification_settings'):
        NotificationSettings.objects.create(user=request.user)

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


@login_required
@csrf_protect
@require_http_methods(["GET", "POST"])
def settings_view(request):
    """Main settings page"""
    profile = request.user.userprofile
    # Create notification settings if it doesn't exist
    if not hasattr(request.user, 'notification_settings'):
        NotificationSettings.objects.create(user=request.user)
    notification_settings = request.user.notification_settings

    if request.method == 'POST':
        theme = request.POST.get('theme')
        if theme and theme in dict(UserProfile.THEME_CHOICES).keys():
            profile.theme = theme
            profile.save()
            return HttpResponse(status=204)

    context = {
        'profile': profile,
        'notification_settings': notification_settings,
        'title': 'Settings - PCDS Chatbot'
    }

    return render(request, 'accounts/settings.html', context)


@login_required
@csrf_protect
@require_http_methods(["GET", "POST"])
def account_settings_view(request):
    """Update account details (name, email)"""
    user_details_form = UserDetailsForm(instance=request.user)
    
    if request.method == 'POST':
        user_details_form = UserDetailsForm(request.POST, instance=request.user)
        if user_details_form.is_valid():
            user_details_form.save()
            messages.success(request, 'Your account details have been updated successfully.')
            return redirect('accounts:account_settings')
        else:
            messages.error(request, 'Please correct the errors below.')
    
    context = {
        'user_details_form': user_details_form,
        'title': 'Account Settings - PCDS Chatbot'
    }
    
    return render(request, 'accounts/account_settings.html', context)


@login_required
@csrf_protect
@require_http_methods(["GET", "POST"])
def preferences_view(request):
    """Update user preferences (theme, language, privacy)"""
    profile = request.user.userprofile
    
    if request.method == 'POST':
        form = PreferencesForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your preferences have been updated successfully.')
            return redirect('accounts:preferences')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = PreferencesForm(instance=profile)
    
    context = {
        'form': form,
        'profile': profile,
        'title': 'Preferences - PCDS Chatbot'
    }
    
    return render(request, 'accounts/preferences.html', context)


@login_required
@csrf_protect
@require_http_methods(["GET", "POST"])
def notifications_view(request):
    """Update notification preferences"""
    # Create notification settings if it doesn't exist
    if not hasattr(request.user, 'notification_settings'):
        NotificationSettings.objects.create(user=request.user)
    notification_settings = request.user.notification_settings
    
    if request.method == 'POST':
        form = NotificationSettingsForm(request.POST, instance=notification_settings)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your notification settings have been updated successfully.')
            return redirect('accounts:notifications')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = NotificationSettingsForm(instance=notification_settings)
    
    context = {
        'form': form,
        'notification_settings': notification_settings,
        'title': 'Notification Settings - PCDS Chatbot'
    }
    
    return render(request, 'accounts/notifications.html', context)


@login_required
@csrf_protect
@require_http_methods(["GET", "POST"])
def privacy_settings_view(request):
    """Update privacy and security settings"""
    profile = request.user.userprofile
    
    if request.method == 'POST':
        profile.profile_visibility = request.POST.get('profile_visibility', 'private')
        profile.show_activity_status = request.POST.get('show_activity_status') == 'on'
        profile.allow_messages = request.POST.get('allow_messages') == 'on'
        profile.save()
        messages.success(request, 'Your privacy settings have been updated successfully.')
        return redirect('accounts:privacy')
    
    context = {
        'profile': profile,
        'title': 'Privacy & Security - PCDS Chatbot'
    }
    
    return render(request, 'accounts/privacy_settings.html', context)


@login_required
@csrf_protect
@require_http_methods(["GET", "POST"])
def change_password_view(request):
    """Handle password change"""
    
    if request.method == 'POST':
        form = PasswordChangeFormCustom(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            # Refresh auth token so user stays logged in
            update_session_auth_hash(request, user)
            messages.success(request, 'Your password has been changed successfully.')
            return redirect('accounts:change_password')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = PasswordChangeFormCustom(request.user)
    
    context = {
        'form': form,
        'title': 'Change Password - PCDS Chatbot'
    }
    
    return render(request, 'accounts/change_password.html', context)
