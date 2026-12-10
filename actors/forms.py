
from django import forms

from .models import Actor


class ActorForm(forms.ModelForm):
    class Meta:
        model = Actor
        fields = ["name", "bio", "avatar"]
        widgets = {
            "name": forms.TextInput(
                attrs={"placeholder": "Enter actor name"}
            ),
            "bio": forms.Textarea(
                attrs={
                    "placeholder": "Write a short biography...",
                    "rows": 5,
                }
            ),
            "avatar": forms.FileInput(
                attrs={"accept": "image/*"}
            ),
        }

    def clean_name(self):
        name = self.cleaned_data["name"].strip()

        if len(name) < 2:
            raise forms.ValidationError(
                "Actor name must contain at least 2 characters."
            )

        return name
