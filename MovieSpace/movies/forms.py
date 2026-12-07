
from django import forms
from .models import Movie, Review, MovieImage


class MovieForm(forms.ModelForm):

    class Meta:
        model = Movie

        fields = [
            "title",
            "description",
            "release_year",
            "category",
            "age_rating",
            "cast",
            "featured_image",
             "trailer_url",
        ]

        widgets = {
            "trailer_url": forms.URLInput(attrs={
    "placeholder": "https://www.youtube.com/watch?v=..."
        }),
            "description": forms.Textarea(attrs={"rows": 5}),
            "cast": forms.SelectMultiple(attrs={
                "class": "cast-select"
            }),
        }


class ReviewForm(forms.ModelForm):

    class Meta:
        model = Review

        fields = [
            "text",
            "score",
        ]

        labels = {
            "text": "Your Review",
            "score": "Rating",
        }

        widgets = {
            "text": forms.Textarea(attrs={
                "rows": 4,
                "placeholder": "Write your review..."
            }),
        }


class MovieImageForm(forms.ModelForm):

    class Meta:
        model = MovieImage

        fields = ["image"]

        labels = {
            "image": "Gallery Image",
        }
