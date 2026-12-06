from django import forms

from .models import Actor


class ActorForm(forms.ModelForm):
    """Add / Edit Actor form."""

    class Meta:
        model = Actor
        fields = ["name", "bio", "avatar"]
        labels = {"name": "Full name", "bio": "Biography", "avatar": "Avatar"}
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "e.g. Tom Hanks", "autocomplete": "off"}),
            "bio": forms.Textarea(attrs={"rows": 6, "placeholder": "A short biography of the actor…"}),
            "avatar": forms.ClearableFileInput(attrs={"accept": "image/*", "data-preview": "avatar"}),
        }
        error_messages = {
            "name": {"required": "Enter the actor's name."},
            "bio": {"required": "Write a short biography."},
        }

    def clean_name(self):
        name = " ".join(self.cleaned_data["name"].split())
        if len(name) < 2:
            raise forms.ValidationError("The name must be at least 2 characters.")
        return name
