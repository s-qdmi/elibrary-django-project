from django.shortcuts import render
from catalog.utils import get_recommendations
from .models import Employee

def home(request):
    """Home page view with personalized recommendations."""
    recommended_books = get_recommendations(request.user, limit=4)
    
    context = {
        'recommended_books': recommended_books,
    }
    return render(request, 'pages/home.html', context)

def about(request):
    """About page with dynamic employees and testimonials."""
    employees = Employee.objects.all()
    
    context = {
        'employees': employees,
    }
    return render(request, 'pages/about.html', context)