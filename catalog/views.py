from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator

from .models import Book, Category

# The number of books shown per page by default
DEFAULT_PER_PAGE = 12

# Whitelist of possible choices for DEFAULT_PER_PAGE - DoS protection
PER_PAGE_CHOICES = (12, 24, 48)

def catalog(request):
    """Browsable catalog, display one page at a time."""

    books = (
        Book.objects.filter(is_available=True)
        .select_related("category")
        .order_by("-created_at", "-id")
    )
    categories = Category.objects.all()
    
    # Validate user-supplied per_page against PER_PAGE_CHOICES
    try:
        per_page = int(request.GET.get("per_page", DEFAULT_PER_PAGE))
    except (TypeError, ValueError):
        per_page = DEFAULT_PER_PAGE
    if per_page not in PER_PAGE_CHOICES:
        per_page = DEFAULT_PER_PAGE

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

    context = {
        "books": page_obj.object_list,
        "page_obj": page_obj,
        "paginator": paginator,
        "categories": categories,
        "page_links": page_links,
        "query_suffix": f"&per_page={per_page}" if per_page != DEFAULT_PER_PAGE else "",
        "per_page": per_page,
        "per_page_choices": PER_PAGE_CHOICES,
        "total_results": paginator.count,
        "start_index": page_obj.start_index(),
        "end_index": page_obj.end_index(),
    }
    return render(request, "catalog/catalog.html", context)


def book_detail(request, slug):
    """Display a single book's details."""
    book = get_object_or_404(Book, slug=slug)
    
    context = {
        'book': book,
    }
    return render(request, 'catalog/book_detail.html', context)