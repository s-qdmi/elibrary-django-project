from django.urls import path
from . import views

app_name = 'catalog'

urlpatterns = [
    path('', views.catalog, name='catalog'),
    path('book/<slug:slug>/', views.book_detail, name='book_detail'),
]