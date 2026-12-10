from .models import Profile
from PIL import Image, ImageOps
from django.core.files.base import ContentFile
from io import BytesIO

from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import (
    UserCreationForm,
    AuthenticationForm
)


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = [
            'username',
            'email',
            'password1',
            'password2'
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['username'].widget.attrs.update({
            'placeholder': 'Enter your username'
        })

        self.fields['email'].widget.attrs.update({
            'placeholder': 'Enter your email'
        })

        self.fields['password1'].widget.attrs.update({
            'placeholder': 'Create a password'
        })

        self.fields['password2'].widget.attrs.update({
            'placeholder': 'Confirm your password'
        })

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                'This email is already registered.'
            )

        return email


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter your username'
        })
    )

    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Enter your password'
        })
    )



class UserProfileForm(forms.ModelForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email']

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.exclude(pk=self.instance.pk).filter(email__iexact=email).exists():
            raise forms.ValidationError('This email is already registered.')
        return email


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['avatar', 'bio']
        widgets = {
            'avatar': forms.ClearableFileInput(attrs={'accept': 'image/*'}),
            'bio': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Tell us about yourself...'
            }),
        }

    def clean_avatar(self):
        avatar = self.cleaned_data.get('avatar')
        if not avatar or avatar == self.instance.avatar:
            return avatar
        if avatar.size > 10 * 1024 * 1024:
            raise forms.ValidationError('Choose an image smaller than 10 MB.')
        try:
            avatar.seek(0)
            with Image.open(avatar) as image:
                if image.width * image.height > 40_000_000:
                    raise ValueError('Image too large')
                image = ImageOps.exif_transpose(image)
                image.thumbnail((800, 800))
                output = BytesIO()
                image.convert('RGBA').save(output, format='PNG')
            return ContentFile(output.getvalue(), name='avatar.png')
        except (OSError, ValueError, Image.DecompressionBombError):
            raise forms.ValidationError('Choose a valid supported image.')


class RegisterProfileForm(ProfileForm):
    class Meta(ProfileForm.Meta):
        fields = ['avatar']
