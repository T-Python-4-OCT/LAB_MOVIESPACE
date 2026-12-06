from django import forms
from .models import Movie, MovieImage


class MovieForm(forms.ModelForm):
    class Meta:
        model = Movie
        fields = [
            "title", "description", "release_year", "category", "age_rating",
            "cast", "poster_url", "featured_image",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 5}),
            "cast": forms.SelectMultiple(attrs={"size": 8}),
        }


class MovieImageForm(forms.ModelForm):
    class Meta:
        model = MovieImage
        fields = ["image", "caption"]
