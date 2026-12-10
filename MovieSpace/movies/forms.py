from django import forms
from .models import Movie, Review, MovieImage


class MovieForm(forms.ModelForm):

    class Meta:
        model = Movie
        exclude = ['liked_by']
        widgets = {
            'cast': forms.CheckboxSelectMultiple(),
            'description': forms.Textarea(
                attrs={'rows': 5}
            )
        }


class ReviewForm(forms.ModelForm):

    class Meta:
        model = Review
        fields = [
            'text',
            'score'
        ]
        widgets = {
            'text': forms.Textarea(
                attrs={
                    'rows': 4,
                    'placeholder': 'Share your thoughts...'
                }
            ),
            'score': forms.RadioSelect()
        }


class GalleryForm(forms.ModelForm):

    class Meta:
        model = MovieImage
        fields = ['image']
