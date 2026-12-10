
from django import forms

from .models import Movie , Review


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
            "title": forms.TextInput(
                attrs={"placeholder": "Enter movie title"}
            ),
            "description": forms.Textarea(
                attrs={
                    "placeholder": "Write a short movie summary...",
                    "rows": 5,
                }
            ),
            "release_year": forms.NumberInput(
                attrs={"placeholder": "e.g. 2024"}
            ),
            "cast": forms.CheckboxSelectMultiple(),
            "featured_image": forms.FileInput(
                attrs={"accept": "image/*"}
            ),
        }

    def clean_title(self):
        title = self.cleaned_data["title"].strip()

        if len(title) < 2:
            raise forms.ValidationError(
                "Movie title must contain at least 2 characters."
            )

        return title


from .models import MovieImage


class MovieImageForm(forms.ModelForm):
    class Meta:
        model = MovieImage
        fields = ["image"]
        widgets = {
            "image": forms.FileInput(
                attrs={"accept": "image/*"}
            ),
        }


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ["text", "score"]
        widgets = {
            "text": forms.Textarea(
                attrs={
                    "placeholder": "Share your thoughts about this movie...",
                    "rows": 4,
                }
            ),
            "score": forms.RadioSelect(
                    choices=[(i, str(i)) for i in range(1, 6)]
                        ),
        }