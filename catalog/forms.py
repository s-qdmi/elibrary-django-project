from django import forms
from .models import Review


class ReviewForm(forms.ModelForm):
    """Form for submitting a book review."""
    
    class Meta:
        model = Review
        fields = ['rating', 'comment']
        widgets = {
            'rating': forms.HiddenInput(),  # Will be set by JavaScript
            'comment': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Share your thoughts about this book (optional)...',
                'maxlength': 1000,
            }),
        }