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
        ]
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "e.g. Inception"}),
            "description": forms.Textarea(attrs={"rows": 4, "placeholder": "A short summary of the movie..."}),
            "release_year": forms.NumberInput(attrs={"placeholder": "e.g. 2010"}),
            "cast": forms.CheckboxSelectMultiple,
        }

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ["score", "text"]
        widgets = {
            "score": forms.RadioSelect,
            "text": forms.Textarea(attrs={"rows": 4, "placeholder": "What did you think of this movie?"}),
        }
        labels = {
            "score": "Your score",
            "text": "Your review",
        }

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ["score", "text"]
        widgets = {
            "score": forms.RadioSelect,
            "text": forms.Textarea(attrs={"rows": 4, "placeholder": "What did you think of this movie?"}),
        }
        labels = {
            "score": "Your score",
            "text": "Your review",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["score"].choices = Review.Score.choices

class MovieImageForm(forms.ModelForm):
    class Meta:
        model = MovieImage
        fields = ["image"]
        labels = {"image": "Add a gallery image"}