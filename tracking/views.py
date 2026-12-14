from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required
from django.http import JsonResponse
from django.db.models import Count, Sum, Avg, Q
from django.db.models.functions import TruncDate, TruncMonth
from django.utils import timezone
from datetime import timedelta

from orders.models import Order, OrderItem
from catalog.models import Book, Category
from .models import BookView, SearchTerm


@staff_member_required
def analytics_dashboard(request):
    """Main analytics dashboard page."""
    context = {
        'categories': Category.objects.all(),
    }
    return render(request, 'tracking/analytics_dashboard.html', context)


@staff_member_required
def analytics_revenue_json(request):
    """JSON endpoint: Revenue and orders over time."""
    days = int(request.GET.get('days', 30))
    category_id = request.GET.get('category')
    
    start_date = timezone.now() - timedelta(days=days)
    
    # Base queryset
    orders = Order.objects.filter(
        created_at__gte=start_date,
        status='delivered'
    )
    
    if category_id:
        orders = orders.filter(items__book__category_id=category_id).distinct()
    
    # Aggregate by date
    revenue_data = orders.annotate(
        date=TruncDate('created_at')
    ).values('date').annotate(
        total_revenue=Sum('total_price'),
        order_count=Count('id')
    ).order_by('date')
    
    return JsonResponse({
        'dates': [item['date'].strftime('%Y-%m-%d') for item in revenue_data],
        'revenue': [float(item['total_revenue'] or 0) for item in revenue_data],
        'orders': [item['order_count'] for item in revenue_data],
    })


@staff_member_required
def analytics_top_books_json(request):
    """JSON endpoint: Top 5 best-selling books."""
    days = int(request.GET.get('days', 30))
    category_id = request.GET.get('category')
    
    start_date = timezone.now() - timedelta(days=days)
    
    # Base queryset
    order_items = OrderItem.objects.filter(
        order__created_at__gte=start_date,
        order__status='delivered'
    )
    
    if category_id:
        order_items = order_items.filter(book__category_id=category_id)
    
    # Aggregate by book
    top_books = order_items.values(
        'book__id', 'book__title'
    ).annotate(
        total_sold=Sum('quantity'),
        total_revenue=Sum('price')
    ).order_by('-total_sold')[:5]
    
    return JsonResponse({
        'books': [item['book__title'] for item in top_books],
        'sold': [item['total_sold'] or 0 for item in top_books],
        'revenue': [float(item['total_revenue'] or 0) for item in top_books],
    })


@staff_member_required
def analytics_top_rated_json(request):
    """JSON endpoint: Top 5 highest-rated books (by view count as proxy)."""
    days = int(request.GET.get('days', 30))
    category_id = request.GET.get('category')
    
    start_date = timezone.now() - timedelta(days=days)
    
    # Base queryset
    books = Book.objects.all()
    
    if category_id:
        books = books.filter(category_id=category_id)
    
    # Aggregate by view count (proxy for rating since we don't have ratings yet)
    top_books = books.annotate(
        view_count=Count('views', filter=Q(views__viewed_at__gte=start_date))
    ).order_by('-view_count')[:5]
    
    return JsonResponse({
        'books': [book.title for book in top_books],
        'views': [book.view_count for book in top_books],
    })


@staff_member_required
def analytics_category_views_json(request):
    """JSON endpoint: Most viewed categories."""
    days = int(request.GET.get('days', 30))
    
    start_date = timezone.now() - timedelta(days=days)
    
    # Aggregate by category
    category_views = Category.objects.annotate(
        view_count=Count(
            'books__views',
            filter=Q(books__views__viewed_at__gte=start_date)
        )
    ).order_by('-view_count')[:10]
    
    return JsonResponse({
        'categories': [cat.name for cat in category_views],
        'views': [cat.view_count for cat in category_views],
    })


@staff_member_required
def analytics_search_terms_json(request):
    """JSON endpoint: Most searched terms."""
    days = int(request.GET.get('days', 30))
    
    start_date = timezone.now() - timedelta(days=days)
    
    # Aggregate by term
    top_searches = SearchTerm.objects.filter(
        searched_at__gte=start_date
    ).values('term').annotate(
        search_count=Count('id')
    ).order_by('-search_count')[:10]
    
    return JsonResponse({
        'terms': [item['term'] for item in top_searches],
        'count': [item['search_count'] for item in top_searches],
    })


@staff_member_required
def analytics_unviewed_books_json(request):
    """JSON endpoint: Books with no views or no sales."""
    days = int(request.GET.get('days', 30))
    category_id = request.GET.get('category')
    
    start_date = timezone.now() - timedelta(days=days)
    
    # Base queryset
    books = Book.objects.filter(is_available=True)
    
    if category_id:
        books = books.filter(category_id=category_id)
    
    # Books with no views in the period
    unviewed = books.annotate(
        view_count=Count('views', filter=Q(views__viewed_at__gte=start_date))
    ).filter(view_count=0)[:10]
    
    # Books with no sales in the period
    unsold = books.annotate(
        sold_count=Count(
            'order_items',
            filter=Q(order_items__order__created_at__gte=start_date)
        )
    ).filter(sold_count=0)[:10]
    
    return JsonResponse({
        'unviewed': [{'id': b.id, 'title': b.title} for b in unviewed],
        'unsold': [{'id': b.id, 'title': b.title} for b in unsold],
    })


@staff_member_required
def analytics_summary_json(request):
    """JSON endpoint: Summary statistics."""
    days = int(request.GET.get('days', 30))
    category_id = request.GET.get('category')
    
    start_date = timezone.now() - timedelta(days=days)
    
    # Base querysets
    orders = Order.objects.filter(created_at__gte=start_date)
    order_items = OrderItem.objects.filter(order__created_at__gte=start_date)
    
    if category_id:
        orders = orders.filter(items__book__category_id=category_id).distinct()
        order_items = order_items.filter(book__category_id=category_id)
    
    # Calculate summary stats
    total_revenue = orders.filter(status='delivered').aggregate(
        total=Sum('total_price')
    )['total'] or 0
    
    total_orders = orders.count()
    total_items_sold = order_items.aggregate(total=Sum('quantity'))['total'] or 0
    avg_order_value = orders.filter(status='delivered').aggregate(
        avg=Avg('total_price')
    )['avg'] or 0
    
    return JsonResponse({
        'total_revenue': float(total_revenue),
        'total_orders': total_orders,
        'total_items_sold': total_items_sold,
        'avg_order_value': float(avg_order_value),
    })