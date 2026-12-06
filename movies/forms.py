from django import forms

from actors.models import Actor

from .models import Movie


class MovieForm(forms.ModelForm):
    """Add / Edit Movie form (gallery images are managed separately, after the movie exists)."""

    class Meta:
        model = Movie
        fields = ["title", "description", "release_year", "category", "age_rating", "director", "cast", "featured_image"]
        labels = {
            "release_year": "Release year",
            "age_rating": "Age rating",
            "featured_image": "Featured poster",
        }
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "e.g. Inception", "autocomplete": "off"}),
            "description": forms.Textarea(attrs={"rows": 5, "placeholder": "What is the movie about?"}),
            "release_year": forms.NumberInput(attrs={"placeholder": "2025"}),
            "cast": forms.CheckboxSelectMultiple(),
            "featured_image": forms.ClearableFileInput(attrs={"accept": "image/*", "data-preview": "poster"}),
        }
        error_messages = {
            "title": {"required": "Enter the movie title."},
            "description": {"required": "Write a short description."},
            "release_year": {
                "required": "Enter the release year.",
                "invalid": "The release year must be a number.",
            },
            "category": {"required": "Choose a category."},
            "age_rating": {"required": "Choose an age rating."},
            "featured_image": {"required": "Upload a poster image for the movie."},
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["cast"].queryset = Actor.objects.order_by("name")
        self.fields["cast"].help_text = "Tick every actor who appears in the movie."
        self.fields["director"].empty_label = "No director selected"
        self.fields["category"].choices = [("", "Choose a category")] + list(Movie.Category.choices)
        self.fields["age_rating"].choices = [("", "Choose an age rating")] + list(Movie.AgeRating.choices)

    def clean_title(self):
        return " ".join(self.cleaned_data["title"].split())


class MultipleImageInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleImageField(forms.ImageField):
    """An image field that accepts several files at once (Django's documented pattern)."""

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleImageInput(attrs={"accept": "image/*", "multiple": True}))
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        single = super().clean
        if isinstance(data, (list, tuple)):
            return [single(d, initial) for d in data]
        return [single(data, initial)] if data else []


class GalleryUploadForm(forms.Form):
    """Edit Movie page: upload one or more gallery images."""
    images = MultipleImageField(
        label="Add gallery images",
        error_messages={"required": "Choose at least one image to upload."},
    )
