from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum

from .forms import UserRegistrationForm, LoginForm, UserForm, ProfileForm
from tracking.models import BookView
from orders.models import Order
from .models import Profile


def register(request):
    """User registration view."""
    if request.user.is_authenticated:
        return redirect('catalog:catalog')
    
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Welcome! Your account has been created.')
            return redirect('catalog:catalog')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'accounts/register.html', {'form': form})


def user_login(request):
    """User login view."""
    if request.user.is_authenticated:
        return redirect('catalog:catalog')
    
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            next_url = request.GET.get('next', 'catalog:catalog')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()
    
    return render(request, 'accounts/login.html', {'form': form})


@login_required
def user_logout(request):
    """User logout view."""
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('catalog:catalog')


@login_required
def profile(request):
    """View user profile."""
    profile, created = Profile.objects.get_or_create(user=request.user)

    return render(request, 'accounts/profile.html', {
        'profile': request.user.profile,
    })


@login_required
def edit_profile(request):
    """Edit user profile."""
    profile, created = Profile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        user_form = UserForm(request.POST, instance=request.user)
        profile_form = ProfileForm(request.POST, request.FILES, instance=request.user.profile)
        
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Your profile has been updated successfully!')
            return redirect('accounts:profile')
    else:
        user_form = UserForm(instance=request.user)
        profile_form = ProfileForm(instance=request.user.profile)
    
    return render(request, 'accounts/edit_profile.html', {
        'user_form': user_form,
        'profile_form': profile_form,
    })


@login_required
def dashboard(request):
    """User dashboard showing recent activity."""
    user = request.user
    
    # Recently viewed books (last 10)
    recent_views = BookView.objects.filter(user=user).select_related('book').order_by('-viewed_at')[:10]
    
    # Recent orders (last 5)
    recent_orders = Order.objects.filter(user=user).order_by('-created_at')[:5]
    
    # Stats
    total_orders = Order.objects.filter(user=user).count()
    total_spent = Order.objects.filter(user=user, status='delivered').aggregate(
        total=Sum('total_price')
    )['total'] or 0
    
    context = {
        'recent_views': recent_views,
        'recent_orders': recent_orders,
        'total_orders': total_orders,
        'total_spent': total_spent,
    }
    
    return render(request, 'accounts/dashboard.html', context)