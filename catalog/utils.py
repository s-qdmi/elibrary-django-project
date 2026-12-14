# catalog/utils.py
from django.db.models import Count, Avg
from catalog.models import Book, Category
from tracking.models import BookView


def get_recommendations(user, limit=4):
    """
    Recommends books based on the user's viewing history.
    Finds the categories the user views most, and suggests 
    highly-rated books in those categories they haven't seen yet.
    """
    # Fallback for anonymous users: Global most viewed books
    if not user.is_authenticated:
        return list(Book.objects.filter(is_available=True).annotate(
            view_count=Count('views')
        ).order_by('-view_count')[:limit])
    
    # 1. Find the top 2 categories the user has viewed most often
    top_categories = Category.objects.filter(
        books__views__user=user
    ).annotate(
        view_count=Count('books__views__user')
    ).order_by('-view_count')[:2]
    
    # 2. Get IDs of books to exclude (already viewed, reviewed, or purchased)
    viewed = BookView.objects.filter(user=user).values_list('book_id', flat=True)
    reviewed = user.reviews.values_list('book_id', flat=True)
    purchased = user.orders.values_list('items__book_id', flat=True)
    
    excluded_ids = set(list(viewed) + list(reviewed) + list(purchased))
    
    # 3. Get recommendations from those top categories
    if top_categories:
        category_ids = [cat.id for cat in top_categories]
        recs = Book.objects.filter(
            is_available=True,
            category_id__in=category_ids
        ).exclude(id__in=excluded_ids).annotate(
            avg_rating=Avg('reviews__rating'),
            view_count=Count('views')
        ).order_by('-avg_rating', '-view_count')[:limit]
        
        rec_list = list(recs)
    else:
        rec_list = []
        
    # 4. Fallback: If not enough recommendations, pad with globally popular books
    if len(rec_list) < limit:
        extra_needed = limit - len(rec_list)
        current_excluded = excluded_ids.union(set([b.id for b in rec_list]))
        
        extra_recs = Book.objects.filter(
            is_available=True
        ).exclude(id__in=current_excluded).annotate(
            view_count=Count('views')
        ).order_by('-view_count')[:extra_needed]
        
        rec_list.extend(list(extra_recs))
        
    return rec_list