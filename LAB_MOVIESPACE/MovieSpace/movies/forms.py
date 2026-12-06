from django import forms

from .models import Movie, Review

from MovieSpace.actors.models import Actor


class MovieForm(forms.ModelForm):

    cast = forms.ModelMultipleChoiceField(
        queryset=Actor.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        required=False
    )

    class Meta:
        model = Movie

        fields = [
            'title',
            'description',
            'release_year',
            'category',
            'age_rating',
            'cast',
            'featured_image'
        ]

        widgets = {
            'title': forms.TextInput(
                attrs={'class': 'form-control'}
            ),

            'description': forms.Textarea(
                attrs={'class': 'form-control', 'rows': 4}
            ),

            'release_year': forms.NumberInput(
                attrs={'class': 'form-control'}
            ),

            'category': forms.Select(
                attrs={'class': 'form-select'}
            ),

            'age_rating': forms.Select(
                attrs={'class': 'form-select'}
            ),

            'featured_image': forms.ClearableFileInput(
                attrs={'class': 'form-control'}
            )
        }

    def clean_release_year(self):

        year = self.cleaned_data['release_year']

        if year < 1888:
            raise forms.ValidationError(
                "Please enter a valid release year."
            )

        return year

# Review Form
class ReviewForm(forms.ModelForm):

    class Meta:
        model = Review

        fields = [
            'score',
            'text'
        ]

        widgets = {
            'text': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 3,
                    'placeholder': 'Write your review (optional)'
                }
            )
        }

    def clean_text(self):
        text = self.cleaned_data.get('text', '')
        return text.strip()