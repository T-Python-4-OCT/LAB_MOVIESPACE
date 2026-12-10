from django import forms
from .models import Movie, Review , MovieImage
from actors.models import Actor

class MovieForm(forms.ModelForm):

    class Meta:
        model = Movie

        fields = [
            'title',
            'description',
            'release_year',
            'category',
            'age_rating',
            'cast',
            'featured_image',
        ]
        
        
class ReviewForm(forms.ModelForm):

    class Meta:
        model = Review
        fields = ['text', 'score']
        
        
class MovieImageForm(forms.ModelForm):

    class Meta:
        model = MovieImage
        fields = ['image']
        
class MovieForm(forms.ModelForm):

    cast = forms.ModelMultipleChoiceField(
        queryset=Actor.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        required=False
    )

    class Meta:
        model = Movie
        fields = '__all__'