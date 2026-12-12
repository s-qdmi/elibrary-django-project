from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class Category(models.Model):
    """Main category."""
    name = models.CharField(max_length=30, unique=True)
    slug = models.SlugField(max_length=50, unique=True, blank=True)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='categories/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Book(models.Model):
    """A book belonging to a category."""
    title = models.CharField(max_length=100)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    author = models.CharField(max_length=75)
    isbn = models.CharField(max_length=20, unique=True)
    description = models.TextField()
    price = models.DecimalField(max_digits=8, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    
    # Relationships
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name='books'
    )
    
    # Media files
    cover_image = models.ImageField(upload_to='books/covers/')
    ebook_file = models.FileField(
        upload_to='books/ebooks/',
        blank=True,
        null=True,
        help_text="PDF, EPUB, or other e-book format"
    )
    audio_file = models.FileField(
        upload_to='books/audio/',
        blank=True,
        null=True,
        help_text="MP3, M4B, or other audio format"
    )
    
    # Metadata
    publisher = models.CharField(max_length=150, blank=True)
    published_date = models.DateField(null=True, blank=True)
    page_count = models.PositiveIntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_available = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at', 'id']

    def __str__(self):
        return f"{self.title} by {self.author}"

    #Appends a number to the book's slug field in case two books have the same slug
    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)
            slug = base_slug
            counter = 1
            while Book.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('catalog:book_detail', kwargs={'slug': self.slug})

    @property
    def is_in_stock(self):
        return self.stock > 0 and self.is_available