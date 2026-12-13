from django.db import models
from django.conf import settings
from catalog.models import Book


class Order(models.Model):
    """A single purchase made by a user, shipped to an address."""
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('shipped', 'Shipped'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]
    
    # Customer and pricing
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='orders'
    )
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    
    # Shipping address
    full_name = models.CharField(max_length=200, help_text="Recipient's full name")
    phone = models.CharField(max_length=20, help_text="Contact phone for delivery")
    address_line1 = models.CharField(max_length=200, help_text="Street address")
    address_line2 = models.CharField(max_length=200, blank=True, help_text="Apartment, suite, etc. (optional)")
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100, help_text="State, province, or region")
    postal_code = models.CharField(max_length=20)
    country = models.CharField(max_length=100)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'order'
        verbose_name_plural = 'orders'
    
    def __str__(self):
        return f"Order #{self.id} by {self.user.username} ({self.created_at:%Y-%m-%d})"
    
    def get_items_count(self):
        """Total number of physical books in this order."""
        return sum(item.quantity for item in self.items.all())
    
    def get_full_address(self):
        """Return the formatted shipping address as a single string."""
        lines = [self.full_name, self.address_line1]
        if self.address_line2:
            lines.append(self.address_line2)
        lines.append(f"{self.city}, {self.state} {self.postal_code}")
        lines.append(self.country)
        return '\n'.join(lines)


class OrderItem(models.Model):
    """A single book line-item within an order."""
    
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items'
    )
    book = models.ForeignKey(
        Book,
        on_delete=models.PROTECT,
        related_name='order_items'
    )
    quantity = models.PositiveIntegerField(default=1)  # <-- ADDED THIS BACK
    price = models.DecimalField(max_digits=10, decimal_places=2)
    
    class Meta:
        ordering = ['book__title']
    
    def __str__(self):
        return f"{self.quantity}x {self.book.title} (Order #{self.order.id})"