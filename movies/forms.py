from datetime import date

from django import forms
from django.utils.translation import gettext_lazy as _

from .models import Movie, MovieImage, Review


class MovieForm(forms.ModelForm):
    class Meta:
        model = Movie
        fields = ["title", "description", "release_year", "category", "age_rating", "director", "runtime",
                  "trailer_url", "cast", "featured_image"]
        labels = {
            "title": _("Title"),
            "description": _("Description"),
            "release_year": _("Release year"),
            "category": _("Category"),
            "age_rating": _("Age rating"),
            "director": _("Director"),
            "runtime": _("Runtime (minutes)"),
            "trailer_url": _("Trailer URL"),
            "cast": _("Cast"),
            "featured_image": _("Featured image"),
        }
        help_texts = {"trailer_url": _("A YouTube link to the trailer"), "runtime": ""}
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "e.g. Inception"}),
            "description": forms.Textarea(attrs={"rows": 4, "placeholder": _("A short summary of the movie")}),
            "release_year": forms.NumberInput(attrs={"placeholder": "e.g. 2010"}),
            "director": forms.TextInput(attrs={"placeholder": "e.g. Christopher Nolan"}),
            "runtime": forms.NumberInput(attrs={"placeholder": "e.g. 148"}),
            "trailer_url": forms.URLInput(attrs={"placeholder": "https://www.youtube.com/watch?v=..."}),
            "cast": forms.CheckboxSelectMultiple(),
            "featured_image": forms.FileInput(attrs={"accept": "image/*"}),
        }

    def clean_release_year(self):
        year = self.cleaned_data["release_year"]
        if year < 1888 or year > date.today().year + 5:
            raise forms.ValidationError(_("Enter a year between 1888 and %(max)s.") % {"max": date.today().year + 5})
        return year

    def clean_trailer_url(self):
        url = self.cleaned_data["trailer_url"]
        if url and not Movie(trailer_url=url).youtube_id:
            raise forms.ValidationError(_("Please enter a valid YouTube link."))
        return url


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ["score", "name", "title", "text"]
        labels = {"score": _("Your rating"), "name": _("Your name"), "title": _("Headline"), "text": _("Your review")}
        widgets = {
            "score": forms.RadioSelect(),
            "name": forms.TextInput(attrs={"placeholder": _("Optional — shown as Anonymous if empty")}),
            "title": forms.TextInput(attrs={"placeholder": _("Sum up your review in a few words")}),
            "text": forms.Textarea(attrs={"rows": 4, "maxlength": 1500, "placeholder": _("What did you think of this movie?")}),
        }

    def clean_text(self):
        text = self.cleaned_data["text"].strip()
        if len(text) > 1500:
            raise forms.ValidationError(_("Keep your review under 1500 characters."))
        return text


class MovieImageForm(forms.ModelForm):
    class Meta:
        model = MovieImage
        fields = ["image"]
        labels = {"image": _("Add a gallery image")}
        widgets = {"image": forms.FileInput(attrs={"accept": "image/*"})}
