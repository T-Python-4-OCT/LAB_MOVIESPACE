from datetime import date
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Profile


class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=False, label="Email (optional)")

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ["username", "email"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "input"
        self.fields["username"].widget.attrs["placeholder"] = "sami"
        self.fields["email"].widget.attrs["placeholder"] = "sami@email.com"


class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "email"]
        widgets = {
            "first_name": forms.TextInput(attrs={"class": "input", "placeholder": "Sami"}),
            "last_name": forms.TextInput(attrs={"class": "input", "placeholder": "Alharbi"}),
            "email": forms.EmailInput(attrs={"class": "input", "placeholder": "sami@email.com"}),
        }


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["avatar", "birth_date", "city", "bio"]
        widgets = {
            "birth_date": forms.DateInput(attrs={"type": "date", "class": "input"}, format="%Y-%m-%d"),
            "city": forms.TextInput(attrs={"class": "input", "placeholder": "Riyadh"}),
            "bio": forms.Textarea(attrs={"rows": 4, "placeholder": "A few words about the movies you love"}),
        }
        labels = {
            "avatar": "Profile photo",
            "birth_date": "Date of birth",
        }

    def clean_birth_date(self):
        birth_date = self.cleaned_data.get("birth_date")
        if birth_date and birth_date > date.today():
            raise forms.ValidationError("Date of birth can't be in the future.")
        return birth_date