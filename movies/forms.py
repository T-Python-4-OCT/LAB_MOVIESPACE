import datetime
from django import forms
from .models import Movie, Review, MovieImage, MovieImage


class MovieForm(forms.ModelForm):
    class Meta:
        model = Movie
        fields = ['title', 'description', 'release_year', 'category',
                  'age_rating', 'cast', 'featured_image']
        widgets = {
            'cast': forms.CheckboxSelectMultiple,
        }

    def clean_release_year(self):
        year = self.cleaned_data['release_year']
        current_year = datetime.date.today().year
        if year < 1888 or year > current_year:
            raise forms.ValidationError(f'Enter a year between 1888 and {current_year}.')
        return year


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['score', 'text']
        labels = {
            'score': 'Score (1-5)',
            'text': 'Your review',
        }


class MovieImageForm(forms.ModelForm):
    class Meta:
        model = MovieImage
        fields = ['image']
        labels = {
            'image': 'Add a gallery image',
        }


class MovieImageForm(forms.ModelForm):
    class Meta:
        model = MovieImage
        fields = ['image']
        labels = {
            'image': 'Add a gallery image',
        }
