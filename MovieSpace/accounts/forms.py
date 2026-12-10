from urllib.parse import urlsplit

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.utils.translation import gettext_lazy as _

from .models import Profile


class RegistrationForm(forms.Form):
    first_name = forms.CharField(
        label="First name",
        max_length=150,
        widget=forms.TextInput(attrs={"autocomplete": "given-name"}),
    )
    last_name = forms.CharField(
        label="Last name",
        max_length=150,
        widget=forms.TextInput(attrs={"autocomplete": "family-name"}),
    )
    email = forms.EmailField(
        label="Email",
        max_length=150,
        widget=forms.EmailInput(attrs={"autocomplete": "email"}),
    )
    password = forms.CharField(
        label="Password",
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
    )
    confirm_password = forms.CharField(
        label="Confirm password",
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
    )
    about = forms.CharField(
        label="About you",
        required=False,
        widget=forms.Textarea(
            attrs={"rows": 4, "placeholder": "Tell the community about yourself."}
        ),
    )
    imdb_url = forms.URLField(
        label="IMDb profile link",
        required=False,
        widget=forms.URLInput(
            attrs={"placeholder": "https://www.imdb.com/user/...", "autocomplete": "url"}
        ),
    )
    avatar = forms.ImageField(label="Profile photo", required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        user_model = get_user_model()
        if user_model.objects.filter(
            Q(email__iexact=email) | Q(username__iexact=email)
        ).exists():
            raise ValidationError("An account with this email already exists.")
        return email

    def clean_imdb_url(self):
        return validate_imdb_url(self.cleaned_data["imdb_url"])

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")
        if password and confirm_password and password != confirm_password:
            self.add_error("confirm_password", "The passwords do not match.")
        if password and cleaned_data.get("email"):
            user_model = get_user_model()
            candidate = user_model(
                username=cleaned_data["email"],
                email=cleaned_data["email"],
                first_name=cleaned_data.get("first_name", ""),
                last_name=cleaned_data.get("last_name", ""),
            )
            try:
                validate_password(password, user=candidate)
            except ValidationError as error:
                self.add_error("password", error)
        return cleaned_data

    def save(self, *, files=None):
        user_model = get_user_model()
        email = self.cleaned_data["email"]
        user = user_model.objects.create_user(
            username=email,
            email=email,
            first_name=self.cleaned_data["first_name"].strip(),
            last_name=self.cleaned_data["last_name"].strip(),
            password=self.cleaned_data["password"],
        )
        profile = user.profile
        profile.about = self.cleaned_data["about"].strip()
        profile.imdb_url = self.cleaned_data["imdb_url"].strip()
        avatar = (files or {}).get("avatar")
        if avatar:
            profile.avatar = avatar
        profile.save()
        return user


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["about", "imdb_url", "avatar"]
        widgets = {
            "about": forms.Textarea(
                attrs={"rows": 5, "placeholder": "Tell the community about yourself."}
            ),
            "imdb_url": forms.URLInput(
                attrs={
                    "placeholder": "https://www.imdb.com/user/...",
                    "autocomplete": "url",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"
        self.fields["avatar"].required = False

    def clean_imdb_url(self):
        return validate_imdb_url(self.cleaned_data["imdb_url"])


def validate_imdb_url(url):
    if not url:
        return url
    host = urlsplit(url).hostname
    if not host or not (host == "imdb.com" or host.endswith(".imdb.com")):
        raise ValidationError("Enter a valid IMDb profile URL.")
    return url


class EmailAuthenticationForm(AuthenticationForm):
    error_messages = {
        **AuthenticationForm.error_messages,
        "invalid_login": _("Please enter a correct email and password."),
    }
    username = forms.EmailField(
        label="Email",
        max_length=150,
        widget=forms.EmailInput(attrs={"autofocus": True, "autocomplete": "email"}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"

    def clean_username(self):
        return self.cleaned_data["username"].strip().lower()
