import datetime
from django import forms
from .models import Movie


class MovieForm(forms.ModelForm):
    class Meta:
        model = Movie
        fields = ['title', 'description', 'release_year', 'category',
                  'age_rating', 'cast', 'featured_image']
        widgets = {
            'cast': forms.CheckboxSelectMultiple,
        }

    def clean_release_year(self):
        year = self.cleaned_data['release_year']
        current_year = datetime.date.today().year
        if year < 1888 or year > current_year:
            raise forms.ValidationError(f'Enter a year between 1888 and {current_year}.')
        return year
