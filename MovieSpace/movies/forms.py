from django import forms
from django.core.exceptions import ValidationError
from django.forms.widgets import ClearableFileInput

from .models import Movie, MovieCategory, Review


class MultipleImageInput(ClearableFileInput):
    allow_multiple_selected = True


class MultipleImageField(forms.FileField):
    widget = MultipleImageInput

    def clean(self, data, initial=None):
        if not data:
            return []
        files = data if isinstance(data, (list, tuple)) else [data]
        image_field = forms.ImageField()
        cleaned_files = []
        for image in files:
            try:
                cleaned_files.append(image_field.clean(image, initial))
            except ValidationError as error:
                raise ValidationError(error.messages)
        return cleaned_files


class MovieForm(forms.ModelForm):
    categories = forms.MultipleChoiceField(
        choices=Movie.Category.choices,
        label="Categories",
        help_text="Hold Ctrl (or Command) to select multiple categories.",
        widget=forms.SelectMultiple(attrs={"size": 6}),
    )

    class Meta:
        model = Movie
        fields = [
            "title",
            "description",
            "release_year",
            "rating",
            "age_rating",
            "cast",
            "featured_image",
        ]
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "Movie title"}),
            "description": forms.Textarea(
                attrs={"rows": 5, "placeholder": "A short, spoiler-free synopsis..."}
            ),
            "cast": forms.CheckboxSelectMultiple,
            "rating": forms.NumberInput(
                attrs={
                    "min": "0",
                    "max": "10",
                    "step": "0.1",
                    "placeholder": "e.g. 8.5",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields["categories"].initial = list(
                MovieCategory.objects.filter(movie=self.instance).values_list(
                    "category", flat=True
                )
            )
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"
        self.order_fields(
            [
                "title",
                "description",
                "release_year",
                "categories",
                "rating",
                "age_rating",
                "cast",
                "featured_image",
            ]
        )
        self.fields["featured_image"].required = False
        self.fields["cast"].help_text = "Select the actors who appear in this movie."
        self.fields["rating"].required = False

    @property
    def cast_actors(self):
        return self.fields["cast"].queryset

    @property
    def selected_cast_ids(self):
        return {str(actor_id) for actor_id in self["cast"].value() or []}

    def _save_m2m(self):
        super()._save_m2m()
        MovieCategory.objects.filter(movie=self.instance).delete()
        MovieCategory.objects.bulk_create(
            [
                MovieCategory(movie=self.instance, category=category)
                for category in self.cleaned_data["categories"]
            ]
        )


class EditMovieForm(MovieForm):
    gallery_images = MultipleImageField(
        required=False,
        label="Add gallery images",
        help_text="Select one or more images to add to this movie's gallery.",
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["gallery_images"].widget.attrs["class"] = "form-control"


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ["text", "score"]
        widgets = {
            "text": forms.Textarea(
                attrs={"rows": 4, "placeholder": "What did you think of the movie?"}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"
