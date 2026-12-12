from django.contrib import admin
from .models import Category, Book


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'created_at')
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    ordering = ('name',)


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'isbn', 'category', 'price', 'stock', 'is_available')
    list_filter = ('category', 'is_available', 'published_date')
    search_fields = ('title', 'author', 'isbn', 'description')
    prepopulated_fields = {'slug': ('title',)}
    list_editable = ('price', 'stock', 'is_available')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('Basic Info', {
            'fields': ('title', 'slug', 'author', 'isbn', 'description')
        }),
        ('Pricing & Stock', {
            'fields': ('price', 'stock', 'is_available')
        }),
        ('Classification', {
            'fields': ('category', 'publisher', 'published_date', 'page_count')
        }),
        ('Media', {
            'fields': ('cover_image', 'ebook_file', 'audio_file')
        }),
        ('Tracking', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )