from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction

from cart.cart import Cart
from .models import Order, OrderItem
from .forms import CheckoutForm


@login_required
def checkout(request):
    """Process the cart and create an order with shipping address."""
    cart = Cart(request)
    
    if not cart:
        messages.warning(request, "Your cart is empty.")
        return redirect('catalog:catalog')
    
    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                order = form.save(commit=False)
                order.user = request.user
                order.total_price = cart.get_total_price()
                order.status = 'pending'
                order.save()
                
                for item in cart:
                    book = item['book']
                    quantity = item['quantity']
                    
                    # Re-check stock hasn't changed
                    if book.stock < quantity:
                        messages.error(
                            request,
                            f"Sorry, '{book.title}' only has {book.stock} copies left. Please update your cart."
                        )
                        return redirect('cart:cart_detail')
                    
                    # Create the order item
                    OrderItem.objects.create(
                        order=order,
                        book=book,
                        quantity=quantity,
                        price=item['price']
                    )
                    
                    # Decrement stock
                    book.stock -= quantity
                    book.save(update_fields=['stock'])
                
                cart.clear()
                
                messages.success(request, f"Order #{order.id} placed successfully!")
                return redirect('orders:order_confirmation', order_id=order.id)
    else:
        form = CheckoutForm(initial={
            'full_name': request.user.get_full_name() or request.user.username,
        })
    
    return render(request, 'orders/checkout.html', {
        'form': form,
        'cart': cart,
        'total_price': cart.get_total_price(),
    })


@login_required
def order_confirmation(request, order_id):
    """Show confirmation page after a successful order."""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    return render(request, 'orders/order_confirmation.html', {
        'order': order,
    })


@login_required
def purchases(request):
    """Display all the user's purchases."""
    order_items = OrderItem.objects.filter(
        order__user=request.user
    ).select_related('book', 'order').order_by('-order__created_at')
    
    return render(request, 'orders/purchases.html', {
        'order_items': order_items,
    })