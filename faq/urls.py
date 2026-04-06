from django.urls import path
from . import views

app_name = 'faq'

urlpatterns = [
    # Public FAQ views
    path('', views.faq_list, name='faq_list'),
    path('<int:faq_id>/', views.faq_detail, name='faq_detail'),

    # FAQ management (staff only)
    path('admin/', views.faq_admin_list, name='faq_admin_list'),
    path('create/', views.faq_create, name='faq_create'),
    path('<int:faq_id>/edit/', views.faq_edit, name='faq_edit'),
    path('<int:faq_id>/delete/', views.faq_delete, name='faq_delete'),

    # Category management (staff only)
    path('categories/', views.category_list, name='category_list'),
    path('categories/create/', views.category_create, name='category_create'),
    path('categories/<int:category_id>/edit/', views.category_edit, name='category_edit'),
    path('categories/<int:category_id>/delete/', views.category_delete, name='category_delete'),

    # API endpoints
    path('api/search/', views.faq_search_api, name='faq_search_api'),
    path('<int:faq_id>/feedback/', views.faq_feedback_api, name='faq_feedback_api'),

    # Analytics (staff only)
    path('analytics/', views.faq_analytics, name='faq_analytics'),
]