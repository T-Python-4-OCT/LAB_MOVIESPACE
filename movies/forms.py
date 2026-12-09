from datetime import date

from django import forms

from actors.models import Actor

from .models import Movie, MovieImage, Review


class MovieForm(forms.ModelForm):
    class Meta:
        model = Movie
        fields = ["title", "description", "release_year", "category", "age_rating", "cast", "featured_image"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control", "placeholder": "Movie title"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 4, "placeholder": "A short summary of the movie"}),
            "release_year": forms.NumberInput(attrs={"class": "form-control", "placeholder": "e.g. 2010"}),
            "category": forms.Select(attrs={"class": "form-select"}),
            "age_rating": forms.Select(attrs={"class": "form-select"}),
            "cast": forms.CheckboxSelectMultiple(),
            "featured_image": forms.FileInput(attrs={"class": "form-control", "accept": "image/*"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["cast"].queryset = Actor.objects.all().order_by("name")

    def clean_release_year(self):
        year = self.cleaned_data["release_year"]
        this_year = date.today().year
        if year < 1888 or year > this_year + 5:
            raise forms.ValidationError(f"Enter a year between 1888 and {this_year + 5}.")
        return year


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ["score", "text"]
        widgets = {
            "score": forms.Select(attrs={"class": "form-select"}),
            "text": forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "What did you think of this movie?"}),
        }


class MovieImageForm(forms.ModelForm):
    class Meta:
        model = MovieImage
        fields = ["image"]

