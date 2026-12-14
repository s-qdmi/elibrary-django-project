from django.db import models
from django.conf import settings
from catalog.models import Book


class BookView(models.Model):
    """Tracks when a user views a book."""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='book_views',
        null=True,  # Allow anonymous views
        blank=True
    )
    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name='views'
    )
    viewed_at = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    
    class Meta:
        ordering = ['-viewed_at']
        indexes = [
            models.Index(fields=['book', 'viewed_at']),
            models.Index(fields=['viewed_at']),
        ]
    
    def __str__(self):
        user_str = self.user.username if self.user else 'Anonymous'
        return f"{user_str} viewed {self.book.title} at {self.viewed_at}"


class SearchTerm(models.Model):
    """Tracks search queries."""
    term = models.CharField(max_length=200, db_index=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='searches'
    )
    results_count = models.PositiveIntegerField(default=0)
    searched_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-searched_at']
        indexes = [
            models.Index(fields=['term', 'searched_at']),
            models.Index(fields=['searched_at']),
        ]
        verbose_name_plural = 'Search terms'
    
    def __str__(self):
        return f"'{self.term}' ({self.results_count} results)"