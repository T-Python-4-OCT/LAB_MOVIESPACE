from django import forms
from django.contrib.auth.forms import UserCreationForm


class RegistrationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        fields = ('first_name', 'last_name', 'email', 'username')
        widgets = {
            'first_name': forms.TextInput(attrs={'autocomplete': 'given-name'}),
            'last_name': forms.TextInput(attrs={'autocomplete': 'family-name'}),
            'email': forms.EmailInput(attrs={'autocomplete': 'email'}),
        }
        help_texts = {'last_name': 'Your first and last name appear on your reviews.'}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ('first_name', 'last_name', 'email'):
            self.fields[name].required = True


def validate_image(value):
    if value.size > 10 * 1024 * 1024:
        raise forms.ValidationError('This image is too large. Choose one that’s 10 MB or smaller.')
    return value


class ImageValidationMixin:
    def clean(self):
        data = super().clean()
        for field in ('featured_image', 'avatar', 'image'):
            value = data.get(field)
            if value and hasattr(value, 'size'):
                try:
                    validate_image(value)
                except forms.ValidationError as error:
                    self.add_error(field, error)
        return data
