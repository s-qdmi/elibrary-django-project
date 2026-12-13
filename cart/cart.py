from decimal import Decimal
from django.conf import settings
from catalog.models import Book


class Cart:
    """
    Session-based shopping cart.
    
    The cart is stored in request.session as a dictionary:
    {
        'book_id': {'quantity': int, 'price': str},
        ...
    }
    
    Price is stored as a string because JSON (the session backend)
    cannot serialize Decimal. We convert back when iterating.
    """
    
    def __init__(self, request):
        """Initialize the cart from the session."""
        self.session = request.session
        cart = self.session.get(settings.CART_SESSION_ID)
        if not cart:
            cart = self.session[settings.CART_SESSION_ID] = {}
        self.cart = cart
    
    def add(self, book, quantity=1, override_quantity=False):
        """
        Add a book to the cart or update its quantity.
        
        Returns:
            tuple: (success: bool, message: str)
        """
        book_id = str(book.id)
        
        # Validate availability
        if not book.is_available:
            return False, "This book is no longer available."
        if book.stock <= 0:
            return False, "This book is out of stock."
        
        # Calculate new quantity
        current = self.cart.get(book_id, {}).get('quantity', 0)
        new_quantity = quantity if override_quantity else current + quantity
        
        # Check stock limit
        if new_quantity > book.stock:
            return False, f"Only {book.stock} copies available."
        
        # Save to cart
        self.cart[book_id] = {
            'quantity': new_quantity,
            'price': str(book.price),
        }
        self.save()
        return True, f"Added '{book.title}' to your cart."
    
    def save(self):
        """Mark the session as modified so Django persists it."""
        self.session.modified = True
    
    def remove(self, book):
        """Remove a book from the cart."""
        book_id = str(book.id)
        if book_id in self.cart:
            del self.cart[book_id]
            self.save()
    
    def update_quantity(self, book, quantity):
        """
        Set a specific quantity for a book.
        If quantity <= 0, the item is removed.
        
        Returns:
            tuple: (success: bool, message: str)
        """
        book_id = str(book.id)
        
        if quantity <= 0:
            self.remove(book)
            return True, "Item removed from cart."
        
        if quantity > book.stock:
            return False, f"Only {book.stock} copies available."
        
        if book_id in self.cart:
            self.cart[book_id]['quantity'] = quantity
            self.save()
            return True, "Cart updated."
        
        return False, "Item not in cart."
    
    def clear(self):
        """Empty the cart completely (used after checkout)."""
        if settings.CART_SESSION_ID in self.session:
            del self.session[settings.CART_SESSION_ID]
            self.save()
    
    def __iter__(self):
        """
        Iterate over cart items, yielding dicts with:
        - book: Book instance
        - quantity: int
        - price: Decimal
        - total_price: Decimal
        """
        book_ids = self.cart.keys()
        books = Book.objects.filter(id__in=book_ids)
        
        for book in books:
            item = self.cart[str(book.id)]
            yield {
                'book': book,
                'quantity': item['quantity'],
                'price': Decimal(item['price']),
                'total_price': Decimal(item['price']) * item['quantity'],
            }
    
    def __len__(self):
        """Total number of items (sum of all quantities)."""
        return sum(item['quantity'] for item in self.cart.values())
    
    def get_total_price(self):
        """Total price of all items in the cart."""
        return sum(
            Decimal(item['price']) * item['quantity']
            for item in self.cart.values()
        )