from django import forms
from core.forms import ImageValidationMixin
from .models import Movie, Review, MovieImage


class MovieForm(ImageValidationMixin, forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["age_rating"].required = True
        if not self.instance.pk:
            self.fields["title"].widget.attrs["placeholder"] = "Movie title"
            self.fields["description"].widget.attrs["placeholder"] = "Write a short synopsis..."
            self.fields["release_year"].widget.attrs["placeholder"] = "YYYY"
            self.fields["featured_image"].help_text = "Upload a poster or photograph (up to 10 MB)."

    class Meta:
        model = Movie
        fields = ['title', 'description', 'release_year', 'category', 'age_rating', 'cast', 'featured_image']
        labels = {'featured_image': 'Movie poster', 'age_rating': 'Saudi age rating'}
        widgets = {'description': forms.Textarea(attrs={'rows': 5}), 'cast': forms.CheckboxSelectMultiple()}
        help_texts = {'cast': 'Select the actors who appear in this movie.', 'featured_image': 'Choose a new poster or photograph (up to 10 MB), or keep the current image.'}


class ReviewForm(forms.ModelForm):
    score = forms.TypedChoiceField(choices=[(n, str(n)) for n in range(1, 6)], coerce=int, widget=forms.RadioSelect, label="Your score (1–5)")

    class Meta:
        model = Review
        fields = ['score', 'text']
        widgets = {'text': forms.Textarea(attrs={'rows': 4, 'placeholder': 'What stayed with you after the credits?'}), 'score': forms.RadioSelect()}
        labels = {'text': 'Your review'}


class GalleryForm(ImageValidationMixin, forms.ModelForm):
    class Meta:
        model = MovieImage
        fields = ['image']
