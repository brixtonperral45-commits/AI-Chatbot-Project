from django.urls import path
from . import views

app_name = 'chat'

urlpatterns = [
    # Main chat interface
    path('', views.chat_home, name='chat_home'),

    # Chat history and sessions
    path('history/', views.chat_history, name='chat_history'),
    path('session/<int:session_id>/', views.chat_session_detail, name='session_detail'),
    path('session/<int:session_id>/rate/', views.rate_conversation, name='rate_conversation'),
    path('session/<int:session_id>/end/', views.end_session, name='end_session'),
    path('session/<int:session_id>/delete/', views.delete_session, name='delete_session'),
    path('session/new/', views.create_new_session, name='create_new_session'),

    # API endpoints
    path('send/', views.send_message, name='send'),
    path('api/send-message/', views.send_message, name='send_message'),
    path('api/submit-feedback/', views.submit_feedback, name='submit_feedback'),
    path('api/session/<int:session_id>/messages/', views.get_session_messages, name='get_session_messages'),

    # Analytics
    path('analytics/', views.chat_analytics, name='chat_analytics'),
]
