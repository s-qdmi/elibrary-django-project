from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST

from catalog.models import Book
from .forms import AddToCartForm
from .cart import Cart


@login_required
def cart_detail(request):
    """Display the contents of the cart."""
    cart = Cart(request)
    return render(request, 'cart/detail.html', {
        'cart': cart,
        'total_price': cart.get_total_price(),
    })


@login_required
@require_POST
def cart_add(request, book_id):
    """Add a book to the cart (POST only)."""
    cart = Cart(request)
    book = get_object_or_404(Book, id=book_id, is_available=True)
    
    form = AddToCartForm(request.POST)
    if form.is_valid():
        quantity = form.cleaned_data['quantity']
        override = form.cleaned_data.get('override', False)
        success, message = cart.add(book, quantity=quantity, override_quantity=override)
        
        if success:
            messages.success(request, message)
        else:
            messages.error(request, message)
    
    return redirect('catalog:book_detail', slug=book.slug)


@login_required
@require_POST
def cart_remove(request, book_id):
    """Remove a book from the cart (POST only)."""
    cart = Cart(request)
    book = get_object_or_404(Book, id=book_id)
    cart.remove(book)
    messages.info(request, f"Removed '{book.title}' from your cart.")
    return redirect('cart:cart_detail')


@login_required
@require_POST
def cart_update(request, book_id):
    """Update the quantity of a book in the cart (POST only)."""
    cart = Cart(request)
    book = get_object_or_404(Book, id=book_id)
    
    try:
        quantity = int(request.POST.get('quantity', 1))
    except (TypeError, ValueError):
        quantity = 1
    
    success, message = cart.update_quantity(book, quantity)
    if success:
        messages.success(request, message)
    else:
        messages.error(request, message)
    
    return redirect('cart:cart_detail')