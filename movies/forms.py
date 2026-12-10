from django import forms

from .models import Movie, MovieImage, Review
from .localization import localize_form


class LocalizedModelForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        localize_form(self)


class MovieForm(LocalizedModelForm):
    class Meta:
        model = Movie
        fields = [
            "title",
            "description",
            "release_year",
            "runtime_minutes",
            "category",
            "age_rating",
            "cast",
            "featured_image",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            "cast": forms.CheckboxSelectMultiple(),
        }


class ReviewForm(LocalizedModelForm):
    class Meta:
        model = Review
        fields = ["score", "text"]
        labels = {"score": "Your score (1–5)", "text": "Your review"}
        widgets = {
            "text": forms.Textarea(
                attrs={
                    "rows": 4,
                    "placeholder": "What stayed with you after the credits?",
                }
            )
        }


class GalleryForm(LocalizedModelForm):
    class Meta:
        model = MovieImage
        fields = ["image"]
