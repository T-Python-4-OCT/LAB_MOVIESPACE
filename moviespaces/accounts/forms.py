from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model
from django.db import transaction


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True, label="Email")

    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = ("username", "email", "password1", "password2")

    def clean_email(self):
        email = self.cleaned_data["email"].strip()
        if get_user_model().objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email


from accounts.models import Profile


class ProfileEditForm(forms.ModelForm):
    first_name = forms.CharField(max_length=150, required=True, label="First name")
    last_name = forms.CharField(max_length=150, required=True, label="Last name")

    class Meta:
        model = Profile
        fields = ("first_name", "last_name", "bio", "avatar")
        widgets = {"bio": forms.Textarea(attrs={"rows": 4, "placeholder": "Tell us about yourself (optional)"})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields["first_name"].initial = self.instance.user.first_name
            self.fields["last_name"].initial = self.instance.user.last_name

    def save(self, commit=True):
        """Update User and Profile as one database transaction.

        If Profile.save() fails, the User name update is rolled back too.
        Image file writes live on storage (outside the DB transaction).
        """
        profile = super().save(commit=False)
        user = profile.user
        user.first_name = self.cleaned_data["first_name"].strip()
        user.last_name = self.cleaned_data["last_name"].strip()
        if commit:
            with transaction.atomic():
                user.save(update_fields=["first_name", "last_name"])
                profile.save()
        return profile
