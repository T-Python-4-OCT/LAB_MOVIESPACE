"""The movies forms: Django builds the fields, checks the input, and shows a message under any field that needs fixing."""

from datetime import date

from django import forms

from main.validators import check_image_size
from movies.models import FIRST_FILM_YEAR, GALLERY_MAX_IMAGES, Movie, Review


class MovieFilterForm(forms.Form):
    """The search and filters on All Movies (sent with GET, so they stay in the URL and in the boxes)."""

    q = forms.CharField(required=False, max_length=150, label="Title",
                        widget=forms.TextInput(attrs={"placeholder": "Search by title, e.g. night"}))
    # MultipleChoiceField validates every selected category; checkboxes submit
    # ?category=action&category=horror (OR matching, not AND).
    category = forms.MultipleChoiceField(
        required=False, label="Categories", choices=Movie.Category.choices,
        widget=forms.CheckboxSelectMultiple,
    )
    age_rating = forms.ChoiceField(required=False, label="Age rating",
                                   choices=[("", "All age ratings")] + Movie.AgeRating.choices)


class MovieForm(forms.ModelForm):
    class Meta:
        model = Movie
        fields = ["title", "description", "release_year", "category", "age_rating", "cast", "featured_image"]
        labels = {
            "title": "Title",
            "description": "Description",
            "release_year": "Release Year",
            "category": "Category",
            "age_rating": "Age Rating",
            "cast": "Cast",
            "featured_image": "Featured Image",
        }
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "e.g. Inception"}),
            "description": forms.Textarea(attrs={"rows": 5, "placeholder": "A short summary of the movie"}),
            "release_year": forms.NumberInput(attrs={"placeholder": "e.g. 2010"}),
            # ManyToMany: a checkbox for every actor, the visitor can tick many
            "cast": forms.CheckboxSelectMultiple,
            # FileInput (not ClearableFileInput): on Edit, no new file keeps the old image
            "featured_image": forms.FileInput(attrs={"accept": "image/*"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["category"].choices = [("", "Choose a category")] + Movie.Category.choices
        self.fields["age_rating"].choices = [("", "Choose an age rating")] + Movie.AgeRating.choices

    def clean_title(self) -> str:
        title = self.cleaned_data["title"].strip()
        if len(title) < 2:
            raise forms.ValidationError("The title must be at least 2 characters.")
        same = Movie.objects.filter(title__iexact=title)
        if self.instance.pk:
            same = same.exclude(pk=self.instance.pk)
        if same.exists():
            raise forms.ValidationError("A movie with this title is already on the site.")
        return title

    def clean_description(self) -> str:
        description = self.cleaned_data["description"].strip()
        if len(description.split()) < 5:
            raise forms.ValidationError("Write at least 5 words about the movie.")
        return description

    def clean_release_year(self) -> int:
        year = self.cleaned_data["release_year"]
        latest = date.today().year + 2
        if not FIRST_FILM_YEAR <= year <= latest:
            raise forms.ValidationError(f"Enter a year between {FIRST_FILM_YEAR} and {latest}.")
        return year

    def clean_featured_image(self):
        return check_image_size(self.cleaned_data.get("featured_image"))


class MultipleImageInput(forms.ClearableFileInput):
    """A file box that lets the visitor choose many images at once."""
    allow_multiple_selected = True


class MultipleImageField(forms.ImageField):
    """Checks every chosen file with ImageField's checks (it must be a real image)."""

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleImageInput(attrs={"accept": "image/*"}))
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        one = super().clean
        if not data:
            raise forms.ValidationError("Choose at least one image.", code="required")
        if isinstance(data, (list, tuple)):
            return [one(item, initial) for item in data]
        return [one(data, initial)]


class GalleryForm(forms.Form):
    """Add images to a movie's gallery (on Edit Movie). A gallery holds up to GALLERY_MAX_IMAGES images."""

    images = MultipleImageField(label="Add gallery images")

    def __init__(self, *args, movie=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.movie = movie

    def clean_images(self):
        images = self.cleaned_data["images"]
        for image in images:
            check_image_size(image)
        free = GALLERY_MAX_IMAGES - self.movie.gallery.count()
        if len(images) > free:
            if free <= 0:
                raise forms.ValidationError(f"The gallery is full ({GALLERY_MAX_IMAGES} images). Remove an image first.")
            raise forms.ValidationError(
                f"A gallery holds up to {GALLERY_MAX_IMAGES} images. You can add {free} more.")
        return images


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ["score", "text"]       # the movie is set in the view
        labels = {"score": "Your Score", "text": "Your Review"}
        widgets = {
            "score": forms.RadioSelect,
            "text": forms.Textarea(attrs={"rows": 4, "placeholder": "What did you think of the movie?"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Without the empty "---------" choice: the visitor must pick a score
        self.fields["score"].choices = Review.Score.choices

    def clean_text(self) -> str:
        text = self.cleaned_data["text"].strip()
        if len(text) < 10:
            raise forms.ValidationError("The review must be at least 10 characters.")
        return text
