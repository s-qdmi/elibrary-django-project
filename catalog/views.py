from django.shortcuts import render, get_object_or_404
from .models import Book, Category


def catalog(request):
    """Display all available books."""
    books = Book.objects.filter(is_available=True).select_related('category')
    categories = Category.objects.all()
    
    context = {
        'books': books,
        'categories': categories,
    }
    return render(request, 'catalog/catalog.html', context)


def book_detail(request, slug):
    """Display a single book's details."""
    book = get_object_or_404(Book, slug=slug)
    
    context = {
        'book': book,
    }
    return render(request, 'catalog/book_detail.html', context)