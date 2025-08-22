from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Review
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit

class CustomUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        fields = ('username', 'email')

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'comment']
        labels = {
            'rating': 'Your Rating (1-5 stars)',
            'comment': 'Your Review',
        }
        error_messages = {
            'rating': {'required': "Please select a star rating."},
            'comment': {'required': "Please write a review comment."},
        }