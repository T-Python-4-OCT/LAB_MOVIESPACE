from django import forms
from .models import Actor


class ActorForm(forms.ModelForm):
    class Meta:
        model = Actor
        fields = ["name", "bio", "avatar"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Denzel Washington"}),
            "bio": forms.Textarea(attrs={"rows": 5, "placeholder": "A short biography"}),
        }
        labels = {
            "avatar": "Avatar image",
        }