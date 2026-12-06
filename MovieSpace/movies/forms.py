import re
from datetime import date

from django import forms

from .models import Movie, MovieImage, Review, youtube_id


class MovieForm(forms.ModelForm):
    imdb_id = forms.CharField(label="IMDb ID", max_length=300, required=False,
                              help_text="From the IMDb page address, e.g. tt0111161",
                              widget=forms.TextInput(attrs={"placeholder": "tt0111161 or the IMDb page link"}))

    class Meta:
        model = Movie
        fields = ["title", "description", "release_year", "category", "age_rating", "cast", "featured_image", "trailer_url",
                  "imdb_rating", "imdb_id"]
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "e.g. The Long Night"}),
            "description": forms.Textarea(attrs={"rows": 5, "placeholder": "A short summary of the movie"}),
            "release_year": forms.TextInput(attrs={"placeholder": "e.g. 2024", "inputmode": "numeric",
                                                   "pattern": "[0-9]{4}", "maxlength": "4"}),
            "cast": forms.CheckboxSelectMultiple(),
            "featured_image": forms.ClearableFileInput(attrs={"accept": "image/*"}),
            "trailer_url": forms.URLInput(attrs={"placeholder": "https://www.youtube.com/watch?v=..."}),
            "imdb_rating": forms.TextInput(attrs={"placeholder": "e.g. 8.7", "inputmode": "decimal"}),
            "imdb_id": forms.TextInput(attrs={"placeholder": "tt0111161 or the IMDb page link"}),
        }
        labels = {
            "trailer_url": "Trailer (YouTube link)",
        }
        help_texts = {
            "cast": "Select every actor who appears in this movie.",
        }

    def clean_release_year(self):
        year = self.cleaned_data["release_year"]
        max_year = date.today().year + 5
        if year < 1888 or year > max_year:
            raise forms.ValidationError(f"Enter a year between 1888 and {max_year}.")
        return year

    def clean_trailer_url(self):
        url = self.cleaned_data["trailer_url"]
        if url and not youtube_id(url):
            raise forms.ValidationError("Enter a YouTube link, for example https://www.youtube.com/watch?v=abc123XYZ_0")
        return url


    def clean_imdb_id(self):
        value = self.cleaned_data["imdb_id"].strip()
        match = re.search(r"tt\d{7,9}", value)
        if value and not match:
            raise forms.ValidationError("Enter an IMDb ID like tt0111161 or a link to the movie's IMDb page.")
        return match.group(0) if match else ""


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ["score", "text"]
        widgets = {
            "text": forms.Textarea(attrs={"rows": 4, "placeholder": "What did you think of this movie?"}),
        }
        labels = {
            "text": "Your review",
            "score": "Your score",
        }


class MovieImageForm(forms.ModelForm):
    class Meta:
        model = MovieImage
        fields = ["image"]
        widgets = {
            "image": forms.ClearableFileInput(attrs={"accept": "image/*"}),
        }
        labels = {
            "image": "Add a gallery image",
        }
