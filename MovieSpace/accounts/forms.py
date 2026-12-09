
from django import forms
from .models import Profile


class ProfileForm(forms.ModelForm):

    class Meta:
        model = Profile
        fields = [
            'bio',
            'profile_picture',
            'twitter_link',
        ]

        widgets = {
            'bio': forms.Textarea(attrs={
                'placeholder': 'Tell us about yourself...',
                'rows': 4,
            }),

            'twitter_link': forms.URLInput(attrs={
                'placeholder': 'https://twitter.com/username',
            }),
        }
