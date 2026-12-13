from django import forms
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Fieldset, Row, Column, Submit
from .models import Order


class CheckoutForm(forms.ModelForm):
    """Form for collecting shipping address during checkout."""
    
    class Meta:
        model = Order
        fields = [
            'full_name', 'phone',
            'address_line1', 'address_line2',
            'city', 'state', 'postal_code', 'country',
        ]
        widgets = {
            'full_name': forms.TextInput(attrs={'placeholder': 'John Doe'}),
            'phone': forms.TextInput(attrs={'placeholder': '+1 (555) 123-4567'}),
            'address_line1': forms.TextInput(attrs={'placeholder': '123 Main Street'}),
            'address_line2': forms.TextInput(attrs={'placeholder': 'Apt 4B (optional)'}),
            'city': forms.TextInput(attrs={'placeholder': 'New York'}),
            'state': forms.TextInput(attrs={'placeholder': 'NY'}),
            'postal_code': forms.TextInput(attrs={'placeholder': '10001'}),
            'country': forms.TextInput(attrs={'placeholder': 'United States'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Fieldset(
                'Contact Information',
                Row(
                    Column('full_name', css_class='col-md-8'),
                    Column('phone', css_class='col-md-4'),
                ),
            ),
            Fieldset(
                'Shipping Address',
                'address_line1',
                'address_line2',
                Row(
                    Column('city', css_class='col-md-5'),
                    Column('state', css_class='col-md-3'),
                    Column('postal_code', css_class='col-md-4'),
                ),
                'country',
            ),
            Submit('submit', 'Place Order', css_class='btn-primary btn-lg w-100'),
        )