from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from .models import Category, Book, Review


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'created_at')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('id', 'actions_buttons', 'title', 'author', 'category', 'price', 'stock', 'is_available')
    list_display_links = ('id',)
    list_filter = ('category', 'is_available', 'created_at')
    search_fields = ('title', 'author', 'isbn')
    prepopulated_fields = {'slug': ('title',)}
    list_editable = ('price', 'stock', 'is_available')
    readonly_fields = ('created_at', 'updated_at')
    
    def actions_buttons(self, obj):
        """Display Edit and Delete buttons together."""
        edit_url = reverse('admin:catalog_book_change', args=[obj.id])
        delete_url = reverse('admin:catalog_book_delete', args=[obj.id])
        return format_html(
            '<a class="btn btn-sm btn-primary me-1" href="{}">Edit</a>'
            '<a class="btn btn-sm btn-danger" href="{}">Delete</a>',
            edit_url,
            delete_url
        )
    actions_buttons.short_description = 'Actions'
    
    fieldsets = (
        ('Basic Info', {
            'fields': ('title', 'author', 'isbn', 'category', 'slug', 'description')
        }),
        ('Pricing & Stock', {
            'fields': ('price', 'stock', 'is_available')
        }),
        ('Publication Details', {
            'fields': ('publisher', 'published_date', 'page_count'),
            'classes': ('collapse',)
        }),
        ('Media Files', {
            'fields': ('cover_image', 'ebook_file', 'audio_file')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('user', 'book', 'rating', 'created_at')
    list_filter = ('rating', 'created_at', 'book__category')
    search_fields = ('user__username', 'book__title', 'comment')
    readonly_fields = ('user', 'book', 'created_at', 'updated_at')