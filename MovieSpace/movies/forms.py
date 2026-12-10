import re
from datetime import date

from django import forms
from django.utils.translation import gettext_lazy as _

from .models import Movie, MovieImage, Review, youtube_id


def set_blank_choice(field, label):
    field.choices = [("", label)] + [choice for choice in field.choices if choice[0] != ""]


class MovieForm(forms.ModelForm):
    imdb_id = forms.CharField(label=_("IMDb ID"), max_length=300, required=False,
                              help_text=_("From the IMDb page address, e.g. tt0111161"),
                              widget=forms.TextInput(attrs={"placeholder": _("tt0111161 or the IMDb page link")}))

    class Meta:
        model = Movie
        fields = ["title", "description", "release_year", "category", "age_rating", "cast", "featured_image", "trailer_url",
                  "imdb_rating", "imdb_id"]
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": _("e.g. The Long Night")}),
            "description": forms.Textarea(attrs={"rows": 5, "placeholder": _("A short summary of the movie")}),
            "release_year": forms.TextInput(attrs={"placeholder": _("e.g. 2024"), "inputmode": "numeric",
                                                   "pattern": "[0-9]{4}", "maxlength": "4"}),
            "cast": forms.CheckboxSelectMultiple(),
            "featured_image": forms.ClearableFileInput(attrs={"accept": "image/*"}),
            "trailer_url": forms.URLInput(attrs={"placeholder": "https://www.youtube.com/watch?v=..."}),
            "imdb_rating": forms.TextInput(attrs={"placeholder": _("e.g. 8.7"), "inputmode": "decimal"}),
        }
        labels = {
            "title": _("Title"),
            "description": _("Description"),
            "release_year": _("Release year"),
            "category": _("Category"),
            "age_rating": _("Age rating"),
            "cast": _("Cast"),
            "featured_image": _("Featured image"),
            "trailer_url": _("Trailer (YouTube link)"),
            "imdb_rating": _("IMDb rating"),
        }
        help_texts = {
            "cast": _("Select every actor who appears in this movie."),
            "trailer_url": _("A YouTube link to the trailer, e.g. https://www.youtube.com/watch?v=..."),
            "imdb_rating": _("The score out of 10 shown on IMDb, e.g. 9.3"),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        set_blank_choice(self.fields["category"], _("Choose a category"))
        set_blank_choice(self.fields["age_rating"], _("Choose an age rating"))

    def clean_release_year(self):
        year = self.cleaned_data["release_year"]
        max_year = date.today().year + 5
        if year < 1888 or year > max_year:
            raise forms.ValidationError(_("Enter a year between 1888 and %(max_year)s.") % {"max_year": max_year})
        return year

    def clean_trailer_url(self):
        url = self.cleaned_data["trailer_url"]
        if url and not youtube_id(url):
            raise forms.ValidationError(_("Enter a YouTube link, for example https://www.youtube.com/watch?v=abc123XYZ_0"))
        return url

    def clean_imdb_id(self):
        value = self.cleaned_data["imdb_id"].strip()
        match = re.search(r"tt\d{7,9}", value)
        if value and not match:
            raise forms.ValidationError(_("Enter an IMDb ID like tt0111161 or a link to the movie's IMDb page."))
        return match.group(0) if match else ""


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ["score", "text"]
        widgets = {
            "text": forms.Textarea(attrs={"rows": 4, "placeholder": _("What did you think of this movie?")}),
        }
        labels = {
            "text": _("Your review"),
            "score": _("Your score"),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        set_blank_choice(self.fields["score"], _("Choose a score"))


class MovieImageForm(forms.ModelForm):
    class Meta:
        model = MovieImage
        fields = ["image"]
        widgets = {
            "image": forms.ClearableFileInput(attrs={"accept": "image/*"}),
        }
        labels = {
            "image": _("Add a gallery image"),
        }
