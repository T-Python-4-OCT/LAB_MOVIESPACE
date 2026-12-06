from django import forms
from .models import Movie, Review, MovieImage


class MovieForm(forms.ModelForm):
    class Meta:
        model = Movie
        fields = ['title', 'description', 'release_year', 'category',
                  'age_rating', 'cast', 'featured_image']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 5}),
            'cast': forms.CheckboxSelectMultiple,
        }


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['text', 'score']
        labels = {
            'text': 'Your review',
            'score': 'Score (1 to 5)',
        }
        widgets = {
            'text': forms.Textarea(attrs={'rows': 4}),
        }


class GalleryImageForm(forms.ModelForm):
    class Meta:
        model = MovieImage
        fields = ['image']
        labels = {'image': 'Add a gallery image'}