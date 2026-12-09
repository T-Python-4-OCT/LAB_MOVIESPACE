from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

from .models import Profile


class SignUpForm(UserCreationForm):
    """Create a new (regular) user: username, optional email, password twice. New users are never staff."""

    email = forms.EmailField(required=False, label="Email (optional)")

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs.update({"autofocus": True, "autocomplete": "username"})
        self.fields["email"].widget.attrs.update({"autocomplete": "email"})
        self.fields["password1"].widget.attrs.update({"autocomplete": "new-password"})
        self.fields["password2"].widget.attrs.update({"autocomplete": "new-password"})


class LoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs.update({"autocomplete": "username"})
        self.fields["password"].widget.attrs.update({"autocomplete": "current-password"})


class AccountForm(forms.ModelForm):
    """The account part of the profile: names and email (stored on Django's User)."""

    class Meta:
        model = User
        fields = ("first_name", "last_name", "email")
        labels = {"first_name": "First name", "last_name": "Last name", "email": "Email"}
        help_texts = {"email": "Only you can see your email."}

    def clean_email(self):
        email = self.cleaned_data["email"].strip()
        if email and User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Another account already uses this email.")
        return email


class ProfileForm(forms.ModelForm):
    MAX_AVATAR_MB = 3
    remove_avatar = forms.BooleanField(required=False, label="Remove my photo")

    class Meta:
        model = Profile
        fields = ("avatar", "bio", "location", "favorite_category")
        widgets = {"bio": forms.Textarea(attrs={"rows": 4, "maxlength": 500,
                                                "placeholder": "A few words about you and the movies you love"}),
                   "location": forms.TextInput(attrs={"placeholder": "e.g. Riyadh"})}
        help_texts = {"bio": "Up to 500 characters. Shown on your public profile."}

    def clean_avatar(self):
        avatar = self.cleaned_data.get("avatar")
        if avatar and hasattr(avatar, "size") and avatar.size > self.MAX_AVATAR_MB * 1024 * 1024:
            raise forms.ValidationError(f"The photo must be smaller than {self.MAX_AVATAR_MB} MB.")
        return avatar
