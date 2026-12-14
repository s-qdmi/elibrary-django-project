from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Q, Avg, Count

from .models import Book, Category, Review
from tracking.models import BookView, SearchTerm

from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from .forms import ReviewForm

# The number of books shown per page by default
DEFAULT_PER_PAGE = 12

# Whitelist of possible choices for DEFAULT_PER_PAGE - DoS protection
PER_PAGE_CHOICES = (12, 24, 48)

# Available sort options for the catalog and corresponding url parameters
SORT_CHOICES = (
    ("newest", "Newest arrivals"),
    ("oldest", "Oldest arrivals"),
    ("title_asc", "Title: A to Z"),
    ("title_desc", "Title: Z to A"),
    ("price_asc", "Price: Low to High"),
    ("price_desc", "Price: High to Low"),
)

# Maps sort SORT_CHOICES options.
SORT_FIELDS = {
    "newest": ("-created_at", "-id"),
    "oldest": ("created_at", "id"),
    "title_asc": ("title", "id"),
    "title_desc": ("-title", "-id"),
    "price_asc": ("price", "id"),
    "price_desc": ("-price", "id"),
}

def catalog(request):
    """Browsable catalog, display one page at a time."""

    # Extract filter parameters from URL
    query = request.GET.get("q", "")
    category_slug = request.GET.get("category", "").strip()
    in_stock_only = request.GET.get("in_stock") == "1"
    sort_by = request.GET.get("sort", "newest")

    # Validate sort_by against allowed options
    if sort_by not in SORT_FIELDS:
        sort_by = "newest"
    
    # Validate user-supplied per_page against PER_PAGE_CHOICES
    try:
        per_page = int(request.GET.get("per_page", DEFAULT_PER_PAGE))
    except (TypeError, ValueError):
        per_page = DEFAULT_PER_PAGE
    if per_page not in PER_PAGE_CHOICES:
        per_page = DEFAULT_PER_PAGE

    # Build the base queryset
    books = Book.objects.filter(is_available=True).select_related("category")

    # Apply search filter
    if query:
        #Remove whitespace for db
        clean_query = query.strip()
        books = books.filter(
            Q(title__icontains=clean_query) |
            Q(author__icontains=clean_query) |
            Q(isbn__icontains=clean_query)
        )
        
        # Track the search term for analytics and ignore some noise
        if len(clean_query) >= 2:
            SearchTerm.objects.create(
                term=clean_query,
                user=request.user if request.user.is_authenticated else None,
                results_count=books.count()
            )

    # Apply category filter
    if category_slug:
        books = books.filter(category__slug=category_slug)

    # Apply stock filter
    if in_stock_only:
        books = books.filter(stock__gt=0)

    # Apply sorting
    books = books.order_by(*SORT_FIELDS[sort_by])

    categories = Category.objects.all()

    # Paginate books variable based on user's parameters
    paginator = Paginator(books, per_page)
    page_obj = paginator.get_page(request.GET.get("page"))

    # Create array of links for pages, get_elided_page_range returns a shortened list from paginator in case there are many pages
    page_links = []
    for number in paginator.get_elided_page_range(
        page_obj.number, on_each_side=2, on_ends=1
    ):
        if number == paginator.ELLIPSIS:
            page_links.append({"ellipsis": True})
        else:
            page_links.append(
                {"number": number, "current": number == page_obj.number}
            )

    # Save active filter parameters to apply between page changes
    active_params = {}
    if query:
        active_params["q"] = query
    if category_slug:
        active_params["category"] = category_slug
    if in_stock_only:
        active_params["in_stock"] = "1"
    if sort_by != "newest":
        active_params["sort"] = sort_by
    if per_page != DEFAULT_PER_PAGE:
        active_params["per_page"] = str(per_page)

    context = {
        "books": page_obj.object_list,
        "page_obj": page_obj,
        "paginator": paginator,
        "categories": categories,
        "page_links": page_links,
        "active_params": active_params,
        "per_page": per_page,
        "per_page_choices": PER_PAGE_CHOICES,
        "total_results": paginator.count,
        "start_index": page_obj.start_index(),
        "end_index": page_obj.end_index(),
        "current_query": query,
        "current_category": category_slug,
        "current_in_stock": in_stock_only,
        "current_sort": sort_by,
        "sort_choices": SORT_CHOICES,
    }
    return render(request, "catalog/catalog.html", context)


def book_detail(request, slug):
    book = get_object_or_404(Book, slug=slug, is_available=True)
    
    # Track the view
    BookView.objects.create(
        user=request.user if request.user.is_authenticated else None,
        book=book,
        ip_address=request.META.get('REMOTE_ADDR')
    )
    
    # Get reviews and stats
    reviews = book.reviews.select_related('user').all()
    stats = book.reviews.aggregate(
        avg_rating=Avg('rating'),
        review_count=Count('id')
    )
    
    # Get user's own review (if logged in)
    user_review = None
    if request.user.is_authenticated:
        user_review = book.reviews.filter(user=request.user).first()
    
    # Get related books (same category, exclude current)
    related_books = Book.objects.filter(
        category=book.category,
        is_available=True
    ).exclude(id=book.id)[:4]
    
    return render(request, 'catalog/book_detail.html', {
        'book': book,
        'related_books': related_books,
        'reviews': reviews,
        'avg_rating': round(stats['avg_rating'] or 0, 1),
        'review_count': stats['review_count'],
        'user_review': user_review,
    })


@login_required
@require_POST
def submit_review(request, book_id):
    """AJAX endpoint to submit or update a review."""
    from django.shortcuts import get_object_or_404
    book = get_object_or_404(Book, id=book_id, is_available=True)
    
    form = ReviewForm(request.POST)
    if not form.is_valid():
        return JsonResponse({'success': False, 'error': 'Invalid data.'}, status=400)
    
    rating = form.cleaned_data['rating']
    comment = form.cleaned_data['comment']
    
    if rating < 1 or rating > 5:
        return JsonResponse({'success': False, 'error': 'Rating must be between 1 and 5.'}, status=400)
    
    # Create or update the review
    review, created = Review.objects.update_or_create(
        user=request.user,
        book=book,
        defaults={'rating': rating, 'comment': comment}
    )
    
    # Get updated stats
    stats = book.reviews.aggregate(
        avg_rating=Avg('rating'),
        review_count=Count('id')
    )
    
    return JsonResponse({
        'success': True,
        'created': created,
        'review': {
            'id': review.id,
            'rating': review.rating,
            'comment': review.comment,
            'username': request.user.username,
            'created_at': review.created_at.strftime('%b %d, %Y'),
        },
        'stats': {
            'avg_rating': round(stats['avg_rating'] or 0, 1),
            'review_count': stats['review_count'],
        }
    })


@login_required
@require_POST
def delete_review(request, review_id):
    """AJAX endpoint to delete a review (only the owner can delete)."""
    from django.shortcuts import get_object_or_404
    review = get_object_or_404(Review, id=review_id, user=request.user)
    book = review.book
    review.delete()
    
    # Get updated stats
    stats = book.reviews.aggregate(
        avg_rating=Avg('rating'),
        review_count=Count('id')
    )
    
    return JsonResponse({
        'success': True,
        'stats': {
            'avg_rating': round(stats['avg_rating'] or 0, 1),
            'review_count': stats['review_count'],
        }
    })