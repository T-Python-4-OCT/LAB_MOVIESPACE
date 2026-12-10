from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django import forms
from django.contrib.auth import get_user_model

from movies.localization import localize_form
from movies.localization import text
from django.utils import timezone
from .models import Profile


class RegistrationForm(UserCreationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        localize_form(self)
        self.fields["username"].widget.attrs["autocomplete"] = "username"


class LoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        localize_form(self)


class ProfileForm(forms.ModelForm):
    class Meta:
        model = get_user_model()
        fields = ["username", "first_name", "last_name", "email"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        localize_form(self)


class ProfileDetailsForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["avatar", "bio", "birth_date", "city"]
        labels = {"avatar": "Profile photo", "bio": "About you", "birth_date": "Date of birth", "city": "City"}
        widgets = {
            "birth_date": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
            "bio": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        localize_form(self)

    def clean_birth_date(self):
        value = self.cleaned_data["birth_date"]
        if value and value > timezone.localdate():
            raise forms.ValidationError(text("Date of birth cannot be in the future."))
        return value

    def clean_avatar(self):
        value = self.cleaned_data["avatar"]
        if value and value.size > 5 * 1024 * 1024:
            raise forms.ValidationError(text("Choose a profile photo smaller than 5 MB."))
        return value
