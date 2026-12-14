from django.urls import path
from . import views

app_name = 'tracking'

urlpatterns = [
    # Main Dashboard Page
    path('dashboard/', views.analytics_dashboard, name='analytics_dashboard'),
    
    # JSON API Endpoints for Charts and Tables
    path('api/summary/', views.analytics_summary_json, name='analytics_summary'),
    path('api/revenue/', views.analytics_revenue_json, name='analytics_revenue'),
    path('api/top-books/', views.analytics_top_books_json, name='analytics_top_books'),
    path('api/top-rated/', views.analytics_top_rated_json, name='analytics_top_rated'),
    path('api/category-views/', views.analytics_category_views_json, name='analytics_category_views'),
    path('api/search-terms/', views.analytics_search_terms_json, name='analytics_search_terms'),
    path('api/unviewed-books/', views.analytics_unviewed_books_json, name='analytics_unviewed_books'),
]