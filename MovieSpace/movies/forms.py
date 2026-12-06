from datetime import date
from django import forms
from .models import Movie, Review

YEAR_CHOICES = [("", "Select a year")] + [(year, year) for year in range(date.today().year, 1899, -1)]


class MovieForm(forms.ModelForm):

    release_year = forms.TypedChoiceField(choices=YEAR_CHOICES, coerce=int)

    class Meta:
        model = Movie
        fields = ["title", "description", "release_year", "category", "age_rating", "cast", "featured_image", "trailer_url"]
        widgets = {
            "cast": forms.CheckboxSelectMultiple,
        }

    def clean_trailer_url(self):
        trailer_url = self.cleaned_data["trailer_url"]
        if trailer_url and "youtube.com" not in trailer_url and "youtu.be" not in trailer_url:
            raise forms.ValidationError("Enter a YouTube link.")
        return trailer_url


class ReviewForm(forms.ModelForm):

    class Meta:
        model = Review
        fields = ["score", "text"]
        widgets = {
            "score": forms.RadioSelect,
        }


class MultipleImageInput(forms.ClearableFileInput):

    allow_multiple_selected = True


class MultipleImageField(forms.ImageField):

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleImageInput())
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        if isinstance(data, (list, tuple)) and data:
            return [super(MultipleImageField, self).clean(item, initial) for item in data]
        return [super().clean(data, initial)]


class GalleryForm(forms.Form):

    images = MultipleImageField()