from datetime import date

from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from django.utils.translation import gettext_lazy as _

from movies.models import Movie

from .models import Profile


class SignUpForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ["username", "email"]
        labels = {"email": _("Email (optional)")}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs.update({"placeholder": _("e.g. movie_fan"), "autofocus": True})
        self.fields["email"].widget.attrs["placeholder"] = "name@example.com"


class LoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs["placeholder"] = _("Your username")


class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "email"]
        labels = {"first_name": _("First name"), "last_name": _("Last name"), "email": _("Email")}


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["avatar", "bio", "city", "birth_date", "favorite_category"]
        widgets = {
            "avatar": forms.ClearableFileInput(attrs={"accept": "image/*"}),
            "bio": forms.Textarea(attrs={"rows": 4, "placeholder": _("A few words about you and the movies you love")}),
            "city": forms.TextInput(attrs={"placeholder": _("e.g. Riyadh")}),
            "birth_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["favorite_category"].choices = [("", _("Choose a genre"))] + list(Movie.Category.choices)

    def clean_birth_date(self):
        birth_date = self.cleaned_data["birth_date"]
        if birth_date and not date(1900, 1, 1) <= birth_date <= date.today():
            raise forms.ValidationError(_("Enter a real birth date."))
        return birth_date
