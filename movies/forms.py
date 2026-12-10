from django import forms
from actors.models import Actor
from .models import Movie, Review


class MovieForm(forms.ModelForm):
    cast = forms.ModelMultipleChoiceField(
        queryset=Actor.objects.order_by("name"),
        widget=forms.CheckboxSelectMultiple,
        required=False,
    )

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
            "title": forms.TextInput(attrs={"placeholder": "Night Watch"}),
            "description": forms.Textarea(attrs={"rows": 4, "placeholder": "A short summary of the movie"}),
            "release_year": forms.NumberInput(attrs={"placeholder": "2024"}),
        }
        labels = {
            "release_year": "Release year",
            "age_rating": "Age rating",
            "featured_image": "Featured image",
        }


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ["score", "text"]
        widgets = {
            "text": forms.Textarea(attrs={"rows": 4, "placeholder": "What did you think of this movie?"}),
        }
        labels = {
            "score": "Your score",
            "text": "Your review",
        }


class MultipleImageInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleImageField(forms.ImageField):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleImageInput(attrs={"accept": "image/*"}))
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        if not data:
            raise forms.ValidationError(self.error_messages["required"], code="required")
        check_one = super().clean
        if isinstance(data, (list, tuple)):
            return [check_one(item, initial) for item in data]
        return [check_one(data, initial)]


class GalleryUploadForm(forms.Form):
    images = MultipleImageField(
        label="Add gallery images",
        help_text="You can pick several images at once.",
    )