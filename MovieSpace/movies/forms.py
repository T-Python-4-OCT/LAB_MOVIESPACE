from django import forms
from .models import Movie

class MovieForm(forms.ModelForm):
    class Meta:
        model = Movie

        fields = [
            'title',
            'description',
            'release_year',
            'category',
            'age_rating',
            'cast',
            'featured_image',
        ]

        widgets = {
            'title': forms.TextInput(),
            'description': forms.Textarea(attrs={'rows': 5}),
            'release_year': forms.NumberInput(),
            'category': forms.Select(),
            'age_rating': forms.Select(),
            'cast': forms.SelectMultiple(),
            'featured_image': forms.ClearableFileInput(),
        }