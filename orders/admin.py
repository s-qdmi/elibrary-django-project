from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse, path
from django.shortcuts import render, get_object_or_404
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 1
    readonly_fields = ('book', 'price')
    autocomplete_fields = ['book']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'actions_buttons', 'user', 'full_name', 'status', 'total_price', 'created_at')
    list_display_links = ('id',)
    list_filter = ('status', 'created_at')
    search_fields = ('user__username', 'full_name', 'city', 'postal_code')
    
    # These are always read-only (historical data)
    readonly_fields = ('user', 'total_price', 'created_at', 'updated_at')
    
    inlines = [OrderItemInline]
    list_editable = ('status',)
    
    def get_urls(self):
        """Add a custom URL for the view-only address page."""
        urls = super().get_urls()
        custom_urls = [
            path(
                '<int:order_id>/view-address/', 
                self.admin_site.admin_view(self.view_address), 
                name='orders_order_view_address'
            ),
        ]
        return custom_urls + urls

    def view_address(self, request, order_id):
        """Custom view to display ONLY the shipping address read-only."""
        order = get_object_or_404(Order, id=order_id)
        context = {
            **self.admin_site.each_context(request),
            'order': order,
            'title': f'Shipping Address for Order #{order.id}',
        }
        return render(request, 'admin/orders/order_view_address.html', context)

    def changelist_view(self, request, extra_context=None):
        """Store request object so we can check permissions in list display."""
        self.request = request
        return super().changelist_view(request, extra_context)
    
    def actions_buttons(self, obj):
        """Display Address, Edit, and Delete buttons together safely."""
        address_url = reverse('admin:orders_order_view_address', args=[obj.id])
        edit_url = reverse('admin:orders_order_change', args=[obj.id])
        delete_url = reverse('admin:orders_order_delete', args=[obj.id])
        
        # Check permissions
        request = getattr(self, 'request', None)
        can_change = True if not request else self.has_change_permission(request, obj)
        can_delete = True if not request else self.has_delete_permission(request, obj)
        
        # 1. Address button (always visible, view-only)
        html = format_html(
            '<a class="btn btn-sm btn-info me-1" href="{}">Address</a>', 
            address_url
        )
        
        # 2. Edit button (only if user has change permission)
        if can_change:
            html += format_html('<a class="btn btn-sm btn-primary me-1" href="{}">Edit</a>', edit_url)
            
        # 3. Delete button (only if user has delete permission)
        if can_delete:
            html += format_html('<a class="btn btn-sm btn-danger" href="{}">Delete</a>', delete_url)
            
        return html
    
    actions_buttons.short_description = 'Actions'
    
    fieldsets = (
        ('Customer', {
            'fields': ('user', 'total_price', 'status')
        }),
        ('Shipping Address', {
            'fields': (
                'full_name', 'phone',
                'address_line1', 'address_line2',
                'city', 'state', 'postal_code', 'country',
            ),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['mark_as_processing', 'mark_as_shipped', 'mark_as_delivered']
    
    @admin.action(description='Mark selected orders as Processing')
    def mark_as_processing(self, request, queryset):
        queryset.update(status='processing')
    
    @admin.action(description='Mark selected orders as Shipped')
    def mark_as_shipped(self, request, queryset):
        queryset.update(status='shipped')
    
    @admin.action(description='Mark selected orders as Delivered')
    def mark_as_delivered(self, request, queryset):
        queryset.update(status='delivered')