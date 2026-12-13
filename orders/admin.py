from django.contrib import admin
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    """Show order items inline on the Order admin page."""
    model = OrderItem
    extra = 0
    readonly_fields = ('book', 'price')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'full_name', 'status', 'total_price', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = (
        'user__username', 'user__email', 'id',
        'full_name', 'city', 'postal_code'
    )
    readonly_fields = ('user', 'total_price', 'created_at', 'updated_at')
    inlines = [OrderItemInline]
    ordering = ('-created_at',)
    
    fieldsets = (
        ('Customer', {
            'fields': ('user', 'total_price', 'status')
        }),
        ('Shipping Address', {
            'fields': (
                'full_name', 'phone',
                'address_line1', 'address_line2',
                'city', 'state', 'postal_code', 'country',
            )
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'book', 'price')
    list_filter = ('book',)
    search_fields = ('book__title', 'order__user__username')
    readonly_fields = ('order', 'book', 'price')