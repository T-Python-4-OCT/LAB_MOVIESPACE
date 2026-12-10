from django import forms
from .models import Profile


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        # "user" is not in the list: a user can only edit their own profile, never change its owner
        fields = ['avatar', 'bio', 'favorite_movie']
        labels = {
            'avatar': 'Profile picture',
            'bio': 'About you',
            'favorite_movie': 'Favorite movie',
        }
        widgets = {
            'bio': forms.Textarea(attrs={'placeholder': 'A few words about you and the movies you love'}),
        }
        help_texts = {
            'bio': 'Up to 300 characters.',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['favorite_movie'].empty_label = 'No favorite movie'
