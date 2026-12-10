from django import forms
from .models import Profile


class ProfileForm(forms.ModelForm):
    birth_date = forms.DateField(
        label="Date of birth",
        required=False,
        input_formats=["%Y / %B / %d"],
        widget=forms.DateInput(
            format="%Y / %B / %d",
            attrs={
                "type": "text",
                "readonly": "readonly",
                "dir": "ltr",
                "placeholder": "Year / Month / Day",
                "class": "date-picker-input",
                "autocomplete": "bday",
                "data-date-picker": "true",
            },
        ),
    )

    class Meta:
        model = Profile
        fields = ["avatar", "birth_date", "city", "bio"]
        labels = {
            "avatar": "Profile picture",
            "birth_date": "Date of birth",
            "city": "City",
            "bio": "About me",
        }
        help_texts = {
            "avatar": "Choose an image to use as your profile avatar.",
            "bio": "Write a short introduction about yourself.",
        }
        widgets = {
            "bio": forms.Textarea(attrs={"rows": 4}),
        }
