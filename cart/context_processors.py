from .cart import Cart


def cart(request):
    """
    Make the cart item count available in all templates.
    Used by the navbar to show the cart badge.
    """
    if not request.user.is_authenticated:
        return {'cart_item_count': 0}
    
    cart = Cart(request)
    return {'cart_item_count': len(cart)}