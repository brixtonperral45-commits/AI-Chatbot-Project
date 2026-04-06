from django.urls import path
from . import views

app_name = 'ai_module'

urlpatterns = [
    # AI status and testing (staff only)
    path('status/', views.ai_status, name='ai_status'),
    path('test/', views.ai_test, name='ai_test'),

    # API endpoints
    path('api/chat/', views.ai_chat_api, name='ai_chat_api'),
    path('api/test/', views.ai_test_api, name='ai_test_api'),
]