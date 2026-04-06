"""
URL configuration for PCDS Chatbot project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import redirect
from . import views

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),

    # Home page
    path('', views.home, name='home'),

    # Main chat interface
    path('chat/', include('chat.urls')),

    # User accounts
    path('accounts/', include('accounts.urls')),

    # FAQ system
    path('faq/', include('faq.urls')),

    # AI module (admin only)
    path('ai/', include('ai_module.urls')),

    # API endpoints
    path('api/', include([
        path('chat/', include(('chat.urls', 'chat'), namespace='chat-api')),
        path('faq/', include(('faq.urls', 'faq'), namespace='faq-api')),
        path('ai/', include(('ai_module.urls', 'ai_module'), namespace='ai-api')),
    ])),
]

# Serve media files during development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
